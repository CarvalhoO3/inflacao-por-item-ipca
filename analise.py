"""
Inflação por item do IPCA: o que mais subiu e o que mais pesou no bolso.

O que faz:
1. Baixa da API do SIDRA/IBGE (tabela 7060) a variação mensal e o peso de
   cada categoria do IPCA, de jan/2020 ao último mês publicado, para o Brasil
   e para a Região Metropolitana de São Paulo (se os arquivos ainda não
   estiverem em dados/).
2. Confere os dados e grava tudo num banco SQLite (dados/ipca.sqlite,
   recriado a cada execução).
3. Roda as consultas da pasta sql/ e salva cada resultado em resultados/.
4. Gera os gráficos em graficos/, resultados/numeros.json,
   resultados/conclusoes.md, resultados/painel_dados.json e painel.html.

Como rodar:  python -I analise.py
"""
import html
import json
import re
import sqlite3
import sys
import urllib.request
from pathlib import Path
from string import Template

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

PASTA = Path(__file__).resolve().parent
DADOS = PASTA / "dados"
SQL = PASTA / "sql"
GRAFICOS = PASTA / "graficos"
RESULTADOS = PASTA / "resultados"
BANCO = DADOS / "ipca.sqlite"

# tabela 7060: v63 = variação mensal (%), v66 = peso mensal (%),
# c315 = índice geral, grupos, subgrupos, itens e subitens; p/all = todos os meses
API = "https://apisidra.ibge.gov.br/values/t/7060/{nivel}/v/63,66/p/all/c315/all/d/v63%202,v66%204"
REGIOES = {
    "Brasil": ("n1/all", "ipca_brasil.json"),
    "RM São Paulo": ("n7/3501", "ipca_rm_sao_paulo.json"),
}
# o código da categoria diz o nível: 1 dígito = grupo, 2 = subgrupo,
# 4 = item, 7 = subitem (ex.: 1101002 = arroz)
NIVEIS = {1: "grupo", 2: "subgrupo", 4: "item", 7: "subitem"}
PESO_MINIMO = 0.2  # % do orçamento para um subitem contar como "do dia a dia"
CONFERENCIA = {}  # números da conferência que o README cita

AZUL = "#1F6F6B"     # petróleo: Brasil, barras neutras
LARANJA = "#C43D24"  # tomate: RM São Paulo, destaque
AQUA = "#00b894"
AMARELO = "#f2a600"
MAGENTA = "#ee7fac"
CINZA = "#9aa5b1"
TEXTO = "#14261F"
MESES = "jan fev mar abr mai jun jul ago set out nov dez".split()

# identidade deste projeto (painel e imagem do LinkedIn): papel de cupom fiscal,
# tinta verde-escura e tomate para o destaque
PAPEL = "#F6F1E7"
TINTA = "#14261F"
GRAFITE = "#5E584C"
COBALTO = "#C43D24"

plt.rcParams.update({
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#b0b8c1",
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.titlepad": 12,
    "text.color": TEXTO,
    "axes.labelcolor": "#444444",
    "xtick.color": "#444444",
    "ytick.color": "#444444",
})


# ---------- formatação no padrão brasileiro ----------

def br(valor, casas=1):
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "_").replace(".", ",").replace("_", ".")


def minuscula(nome):
    """'Plano de saúde' -> 'plano de saúde', para o nome caber no meio da frase."""
    return nome[0].lower() + nome[1:]


def rotulo_mes(mes):
    ano, numero = mes.split("-")
    return f"{MESES[int(numero) - 1]}/{ano}"


def rotulo_curto(mes):
    ano, numero = mes.split("-")
    return f"{MESES[int(numero) - 1]}/{ano[2:]}"


# ---------- 1. dados ----------

def baixar():
    DADOS.mkdir(exist_ok=True)
    for regiao, (nivel, arquivo) in REGIOES.items():
        destino = DADOS / arquivo
        if destino.exists():
            continue
        print(f"Baixando {regiao} da API do SIDRA...")
        with urllib.request.urlopen(API.format(nivel=nivel), timeout=300) as resp:
            destino.write_bytes(resp.read())


def ler_regiao(regiao, arquivo):
    linhas = json.loads((DADOS / arquivo).read_text(encoding="utf-8"))[1:]  # 1ª linha = cabeçalho
    df = pd.DataFrame(linhas)[["D2C", "D3C", "D4C", "D4N", "V"]]
    df.columns = ["variavel", "mes", "categoria_id", "rotulo", "valor"]
    # "-" = categoria fora da cesta local naquele mês; vira vazio
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    df = (df.set_index(["mes", "categoria_id", "rotulo", "variavel"])["valor"]
            .unstack("variavel").reset_index())
    df = df.rename(columns={"63": "var_mensal", "66": "peso"})
    # "1101002.Arroz" -> código 1101002, nome Arroz; "Índice geral" não tem código
    partes = df["rotulo"].str.split(".", n=1)
    tem_codigo = df["rotulo"].str[0].str.isdigit()
    df["codigo"] = partes.str[0].where(tem_codigo, "0")
    df["nome"] = partes.str[1].where(tem_codigo, df["rotulo"]).str.strip()
    df["nivel"] = df["codigo"].str.len().map(NIVEIS).where(tem_codigo, "geral")
    df["mes"] = df["mes"].str[:4] + "-" + df["mes"].str[4:]
    df["regiao"] = regiao
    return df[["regiao", "categoria_id", "codigo", "nome", "nivel", "mes", "var_mensal", "peso"]]


def carregar_banco():
    baixar()
    df = pd.concat([ler_regiao(r, a) for r, (_, a) in REGIOES.items()], ignore_index=True)
    grupos = df[df["nivel"] == "grupo"].drop_duplicates("codigo").set_index("codigo")["nome"]
    df["grupo"] = df["codigo"].str[0].map(grupos).where(df["nivel"] != "geral")

    print("Conferência dos dados")
    meses = sorted(df["mes"].unique())
    esperado = pd.period_range(meses[0], meses[-1], freq="M").strftime("%Y-%m").tolist()
    print(f"  Meses: {meses[0]} a {meses[-1]} ({len(meses)}); falta algum mês? "
          f"{'não' if meses == esperado else 'SIM'}")
    repetidas = df.duplicated(["regiao", "codigo", "mes"]).sum()
    print(f"  Linhas: {len(df)}; repetidas (região, código, mês): {repetidas}")
    for regiao, parte in df.groupby("regiao"):
        sub = parte[parte["nivel"] == "subitem"]
        sem_dado = sub.groupby("codigo")["var_mensal"].apply(lambda s: s.isna().sum())
        fora = int((sem_dado == len(meses)).sum())
        parcial = int(((sem_dado > 0) & (sem_dado < len(meses))).sum())
        soma = sub.groupby("mes")["peso"].sum()
        # o peso de um mês multiplica a variação do mesmo mês ou do mês seguinte?
        geral = parte[parte["nivel"] == "geral"].set_index("mes")["var_mensal"]
        peso = sub.pivot(index="mes", columns="codigo", values="peso")
        var = sub.pivot(index="mes", columns="codigo", values="var_mensal")
        erro_mesmo = ((peso * var).sum(axis=1) / 100 - geral).abs().mean()
        erro_anterior = ((peso.shift(1) * var).sum(axis=1) / 100 - geral).abs().iloc[1:].mean()
        chave = "br" if regiao == "Brasil" else "sp"
        CONFERENCIA[f"fora_cesta_{chave}"] = str(fora)
        CONFERENCIA[f"erro_peso_mesmo_mes_{chave}"] = br(erro_mesmo, 3)
        CONFERENCIA[f"erro_peso_mes_anterior_{chave}"] = br(erro_anterior, 3)
        print(f"  {regiao}: erro médio ao recompor o índice geral com o peso do mesmo mês: "
              f"{erro_mesmo:.4f} ponto; com o peso do mês anterior: {erro_anterior:.4f}")
        print(f"  {regiao}: {sub['codigo'].nunique()} subitens na tabela, {fora} fora da cesta local "
              f"o período todo, {parcial} com meses faltando; soma dos pesos dos subitens por mês "
              f"entre {soma.min():.3f} e {soma.max():.3f}; variação mensal de "
              f"{parte['var_mensal'].min()} a {parte['var_mensal'].max()}%")
    niveis = df[df["regiao"] == "Brasil"].drop_duplicates("codigo")["nivel"].value_counts()
    CONFERENCIA.update({f"n_{nivel}": str(int(n)) for nivel, n in niveis.items()})
    CONFERENCIA["n_categorias"] = str(int(niveis.sum()))
    CONFERENCIA["n_meses"] = str(len(meses))
    CONFERENCIA["mb_dados"] = br(sum((DADOS / a).stat().st_size for _, a in REGIOES.values()) / 1e6, 0)
    negativos = int((df["peso"] < 0).sum())
    print(f"  Pesos negativos: {negativos}")

    BANCO.unlink(missing_ok=True)
    con = sqlite3.connect(BANCO)
    # as consultas usam MATERIALIZED (SQLite 3.35 ou mais novo) e LN/EXP, que
    # algumas compilações do SQLite deixam de fora
    try:
        con.execute("SELECT LN(1), EXP(0)")
        tem_ln = True
    except sqlite3.OperationalError:
        tem_ln = False
    versao = tuple(int(v) for v in sqlite3.sqlite_version.split("."))
    print(f"  SQLite {sqlite3.sqlite_version}; LN e EXP disponíveis? {'sim' if tem_ln else 'NÃO'}")
    if versao < (3, 35, 0) or not tem_ln:
        sys.exit("As consultas de sql/ precisam do SQLite 3.35 ou mais novo, com LN e EXP. "
                 "Rode com um Python cujo módulo sqlite3 atenda a isso.")
    df.to_sql("ipca", con, index=False)
    con.execute("CREATE INDEX idx_ipca ON ipca (regiao, codigo, mes)")
    con.commit()
    return con, len(meses)


def rodar_consultas(con):
    RESULTADOS.mkdir(exist_ok=True)
    resultados = {}
    for arquivo in sorted(SQL.glob("*.sql")):
        texto = arquivo.read_text(encoding="utf-8")
        if arquivo.stem.startswith("00_"):
            con.executescript(texto)  # cria a tabela "acumulado"
            continue
        df = pd.read_sql_query(texto, con)
        df.to_csv(RESULTADOS / f"{arquivo.stem}.csv", index=False, encoding="utf-8-sig")
        resultados[arquivo.stem] = df
        if arquivo.stem not in ("06_indice_mensal", "08_subitens_completo",
                                "10_variacao_anual_subitens", "12_concentracao_janelas_moveis",
                                "13_altas_x_pesos"):
            print(f"\n{arquivo.name}\n{df.to_string(index=False)}")
    return resultados




# ---------- 2. estatística: quem subiu muito continua subindo? ----------

def spearman(x, y):
    """Correlação de postos: correlação de Pearson entre as posições (ranks).
    Feita à mão para não depender do scipy."""
    return x.rank().corr(y.rank())


def incerteza_spearman(x, y, n=10_000, semente=42):
    """p-valor bilateral por permutação (embaralha a alta do ano seguinte entre os itens)
    e intervalo de 95% por bootstrap (sorteia itens com reposição). Semente fixa."""
    rx, ry = x.rank().to_numpy(), y.rank().to_numpy()
    rho = np.corrcoef(rx, ry)[0, 1]
    rng = np.random.default_rng(semente)
    extremos = sum(abs(np.corrcoef(rx, rng.permutation(ry))[0, 1]) >= abs(rho) - 1e-12 for _ in range(n))
    xs, ys = x.to_numpy(), y.to_numpy()
    boot = []
    for _ in range(n):
        i = rng.integers(0, len(xs), len(xs))
        boot.append(pd.Series(xs[i]).rank().corr(pd.Series(ys[i]).rank()))
    ic = np.nanpercentile(boot, [2.5, 97.5])
    return (extremos + 1) / (n + 1), ic[0], ic[1]


def persistencia(r):
    """Correlação de postos (Spearman) entre a alta de um ano e a do ano seguinte,
    para os subitens com peso de 0,2% ou mais. Feita no par mais recente de
    12 meses (consulta 09) e em cada par de anos-calendário (consulta 10)."""
    recente = r["09_persistencia"]
    rho_recente = spearman(recente["ano_anterior_pct"], recente["ano_recente_pct"])
    p, ic_min, ic_max = incerteza_spearman(recente["ano_anterior_pct"], recente["ano_recente_pct"])
    CONFERENCIA.update({"sorteios_incerteza": br(10_000, 0), "rho_recente_p": br(p, 3), "rho_recente_ic_min": br(ic_min, 2),
                        "rho_recente_ic_max": br(ic_max, 2)})

    anual = r["10_variacao_anual_subitens"]
    var = anual.pivot(index="codigo", columns="ano", values="variacao_ano_pct")
    peso = anual.pivot(index="codigo", columns="ano", values="peso_janeiro_pct")
    pares = []
    anos = list(var.columns)
    for a, b in zip(anos, anos[1:]):
        x = var.loc[peso[a] >= PESO_MINIMO, [a, b]].dropna()
        # quartil de maior alta no ano a: quantos ficaram acima da mediana no ano b?
        topo = x[a] >= x[a].quantile(0.75)
        pares.append({
            "par": f"{a}->{b}",
            "subitens": len(x),
            "spearman": round(spearman(x[a], x[b]), 2),
            **dict(zip(["p_valor_permutacao", "ic95_min", "ic95_max"],
                       [round(v, 3) for v in incerteza_spearman(x[a], x[b])])),
            "topo_quartil": int(topo.sum()),
            "topo_acima_mediana_no_ano_seguinte_pct": round(100 * (x.loc[topo, b] > x[b].median()).mean(), 1),
        })
    pares = pd.DataFrame(pares)
    CONFERENCIA.update({"pares_p_min": br(pares["p_valor_permutacao"].min(), 3),
                        "pares_p_max": br(pares["p_valor_permutacao"].max(), 3),
                        "pares_ic_min": br(pares["ic95_min"].min(), 2),
                        "pares_ic_max": br(pares["ic95_max"].max(), 2),
                        "pares_signif_5pct": str(int((pares["p_valor_permutacao"] < 0.05).sum())),
                        "topo_n_min": str(int(pares["topo_quartil"].min())),
                        "topo_n_max": str(int(pares["topo_quartil"].max()))})
    pares.to_csv(RESULTADOS / "11_persistencia_pares_de_anos.csv", index=False, encoding="utf-8-sig")
    print(f"\nPersistência (Spearman)\n  últimos 24 meses: {rho_recente:.2f} ({len(recente)} subitens)\n"
          f"{pares.to_string(index=False)}")
    return rho_recente, pares


def comparar_sp_brasil(r, n=10_000, semente=42):
    """São Paulo subiu mais que o Brasil nos mesmos itens? Comparação pareada:
    mesmo subitem, mesma janela de 36 meses, peso de 0,2% ou mais nas duas cestas.
    Estatística: diferença média (SP menos Brasil) em pontos percentuais.
    Intervalo de 95% por bootstrap (sorteia itens) e p-valor bilateral por
    troca de sinal (sob a hipótese de nenhuma diferença, SP e Brasil são
    intercambiáveis dentro de cada item). Semente fixa."""
    c = r["08_subitens_completo"]
    c = c[c["janela_meses"] == 36].pivot(index="codigo", columns="regiao",
                                         values=["acumulado_pct", "peso_inicio_pct"]).dropna()
    c = c[(c["peso_inicio_pct"]["Brasil"] >= PESO_MINIMO) & (c["peso_inicio_pct"]["RM São Paulo"] >= PESO_MINIMO)]
    d = (c["acumulado_pct"]["RM São Paulo"] - c["acumulado_pct"]["Brasil"]).to_numpy()
    media = d.mean()
    rng = np.random.default_rng(semente)
    boot = np.array([rng.choice(d, len(d)).mean() for _ in range(n)])
    sinais = rng.choice([-1, 1], size=(n, len(d)))
    extremos = (np.abs((sinais * d).mean(axis=1)) >= abs(media) - 1e-12).sum()
    p = (extremos + 1) / (n + 1)
    ic_min, ic_max = np.percentile(boot, [2.5, 97.5])
    resultado = pd.DataFrame([{
        "janela_meses": 36, "subitens": len(d), "sp_maior": int((d > 0).sum()),
        "sp_menor": int((d < 0).sum()), "diferenca_media_pp": round(media, 2),
        "diferenca_mediana_pp": round(float(np.median(d)), 2),
        "ic95_min": round(ic_min, 2), "ic95_max": round(ic_max, 2), "p_valor_troca_de_sinal": round(p, 4),
    }])
    resultado.to_csv(RESULTADOS / "14_sp_x_brasil_teste.csv", index=False, encoding="utf-8-sig")
    CONFERENCIA.update({
        "sp_teste_n": str(len(d)), "sp_teste_maior": str(int((d > 0).sum())),
        "sp_teste_media": br(media, 1), "sp_teste_mediana": br(float(np.median(d)), 1),
        "sp_teste_ic_min": br(ic_min, 1), "sp_teste_ic_max": br(ic_max, 1),
        "sp_teste_p": br(p, 3) if p >= 0.001 else "< 0,001",
    })
    print(f"\nSP x Brasil, mesmos itens em 36 meses\n{resultado.to_string(index=False)}")


# ---------- 3. gráficos ----------

def salvar(fig, nome):
    fig.tight_layout()
    fig.savefig(GRAFICOS / nome, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def barras(ax, nomes, valores, rotulos, cor=AZUL, limite_x=None):
    ax.barh(range(len(valores)), valores, color=cor, height=0.66)
    ax.set_yticks(range(len(valores)))
    ax.set_yticklabels(nomes)
    ax.invert_yaxis()
    for y, (valor, rotulo) in enumerate(zip(valores, rotulos)):
        ax.text(max(valor, 0), y, "  " + rotulo, va="center", fontsize=9.5,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.5))
    ax.set_xlim(min(0, min(valores) * 1.2), limite_x or max(valores) * 1.45)
    ax.xaxis.set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="y", length=0)


def linha_geral(ax, valor, n_barras, texto):
    ax.axvline(valor, color=TEXTO, linewidth=1, linestyle=(0, (3, 3)), zorder=0)
    ax.text(valor, n_barras - 0.35, f" {texto}", fontsize=9.5, va="top")


def grafico_altas(altas, janela, nome, n=15):
    df = altas[altas["janela_meses"] == janela].head(n)
    geral = df["ipca_geral_pct"].iloc[0]
    periodo = f"{rotulo_curto(df['inicio'].iloc[0])} a {rotulo_curto(df['fim'].iloc[0])}"
    fig, ax = plt.subplots(figsize=(10, 0.42 * n + 1.6))
    rotulos = [f"+{br(v)}%   ({br(x)}x o IPCA)" for v, x in zip(df["acumulado_pct"], df["vezes_o_geral"])]
    barras(ax, df["subitem"], df["acumulado_pct"], rotulos)
    linha_geral(ax, geral, len(df), f"IPCA geral +{br(geral)}%")
    ax.set_title(f"Itens do dia a dia que mais subiram em {janela} meses ({periodo})\n"
                 f"Brasil, subitens com peso de {br(PESO_MINIMO)}% ou mais no orçamento")
    salvar(fig, nome)


def grafico_contribuicoes(contrib, janela=36, n=10):
    df = contrib[contrib["janela_meses"] == janela].head(n)
    periodo = f"{rotulo_curto(df['inicio'].iloc[0])} a {rotulo_curto(df['fim'].iloc[0])}"
    fig, ax = plt.subplots(figsize=(10, 5.6))
    rotulos = [f"{br(c, 2)} p.p.  (peso {br(p)}%, alta {br(a)}%)" for c, p, a in
               zip(df["contribuicao_pp"], df["peso_inicio_pct"], df["acumulado_pct"])]
    barras(ax, df["subitem"], df["contribuicao_pp"], rotulos, limite_x=df["contribuicao_pp"].max() * 1.9)
    ax.set_title(f"Itens que mais pesaram na inflação de {janela} meses ({periodo})\n"
                 f"Contribuição em pontos percentuais para o IPCA de "
                 f"{br(df['ipca_geral_pct'].iloc[0])}% (contribuição = peso x alta)")
    salvar(fig, "contribuicoes_36m.png")


def grafico_grupos(grupos, janela=36):
    df = grupos[(grupos["janela_meses"] == janela) & (grupos["codigo"] != "12")]
    br_ = df[df["regiao"] == "Brasil"].set_index("codigo")
    sp = df[df["regiao"] == "RM São Paulo"].set_index("codigo")
    ordem = br_.sort_values("acumulado_pct", ascending=False).index
    nomes = [br_.loc[c, "categoria"] for c in ordem]
    fig, ax = plt.subplots(figsize=(10, 6.4))
    y = range(len(ordem))
    ax.barh([i - 0.2 for i in y], br_.loc[ordem, "acumulado_pct"], height=0.38, color=AZUL,
            label=f"Brasil (IPCA geral +{br(br_['ipca_geral_pct'].iloc[0])}%)")
    ax.barh([i + 0.2 for i in y], sp.loc[ordem, "acumulado_pct"], height=0.38, color=LARANJA,
            label=f"RM São Paulo (IPCA geral +{br(sp['ipca_geral_pct'].iloc[0])}%)")
    for i, c in enumerate(ordem):
        ax.text(br_.loc[c, "acumulado_pct"], i - 0.2, f" {br(br_.loc[c, 'acumulado_pct'])}%",
                va="center", fontsize=8.5)
        ax.text(sp.loc[c, "acumulado_pct"], i + 0.2, f" {br(sp.loc[c, 'acumulado_pct'])}%",
                va="center", fontsize=8.5)
    ax.set_yticks(list(y))
    ax.set_yticklabels(nomes)
    ax.invert_yaxis()
    ax.xaxis.set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, max(br_["acumulado_pct"].max(), sp["acumulado_pct"].max()) * 1.18)
    ax.legend(loc="lower right", frameon=False)
    inicio, fim = br_["inicio"].iloc[0], br_["fim"].iloc[0]
    ax.set_title(f"Alta acumulada por grupo do IPCA em {janela} meses "
                 f"({rotulo_curto(inicio)} a {rotulo_curto(fim)})")
    salvar(fig, "grupos_36m_brasil_sp.png")


def grafico_indice(indice):
    series = [("0", "IPCA geral", TEXTO), ("11", "Alimentação no domicílio", AZUL),
              ("2", "Habitação", LARANJA), ("5", "Transportes", AQUA),
              ("6", "Saúde e cuidados pessoais", AMARELO)]
    fig, ax = plt.subplots(figsize=(10, 5))
    meses = sorted(indice["mes"].unique())
    x = range(len(meses))
    finais = []
    for codigo, nome, cor in series:
        s = indice[indice["codigo"] == codigo].sort_values("mes")
        estilo = (0, (4, 3)) if codigo == "0" else "-"
        ax.plot(x, s["indice_dez2019_100"], color=cor, linewidth=2, linestyle=estilo, label=nome)
        finais.append((s["indice_dez2019_100"].iloc[-1], nome, cor))
    # rótulos diretos na ponta, afastados para não encostar
    finais.sort()
    ultimo_y = -1e9
    for valor, nome, cor in finais:
        y = max(valor, ultimo_y + 2.6)
        ax.text(len(meses) - 0.5, y, f" {nome}: {br(valor, 1)}", va="center", fontsize=9, color=TEXTO)
        ultimo_y = y
    ax.legend(loc="upper left", frameon=False, fontsize=9.5)
    marcas = [i for i, m in enumerate(meses) if m.endswith("-01")]
    ax.set_xticks(marcas)
    ax.set_xticklabels([meses[i][:4] for i in marcas])
    ax.set_xlim(0, len(meses) + 14)
    ax.axhline(100, color="#b0b8c1", linewidth=0.8)
    ax.grid(axis="y", color="#e6e9ed")
    ax.set_axisbelow(True)
    ax.set_ylabel("Índice (dez/2019 = 100)")
    ax.set_title(f"Preços por grupo desde jan/2020, Brasil (dez/2019 = 100, até {rotulo_curto(meses[-1])})")
    salvar(fig, "indice_grupos.png")


def grafico_persistencia(recente, rho):
    fig, ax = plt.subplots(figsize=(8.5, 6))
    ax.scatter(recente["ano_anterior_pct"], recente["ano_recente_pct"], s=36, color=AZUL,
               edgecolor="white", linewidth=1, zorder=3)
    ax.axhline(0, color="#b0b8c1", linewidth=0.8)
    ax.axvline(0, color="#b0b8c1", linewidth=0.8)
    destaque = pd.concat([recente.nlargest(3, "ano_anterior_pct"), recente.nlargest(2, "ano_recente_pct"),
                          recente.nsmallest(2, "ano_anterior_pct")]).drop_duplicates("codigo")
    for _, l in destaque.iterrows():
        ax.annotate(l["subitem"], (l["ano_anterior_pct"], l["ano_recente_pct"]), fontsize=8.5,
                    xytext=(6, 4), textcoords="offset points")
    folga = (recente["ano_anterior_pct"].max() - recente["ano_anterior_pct"].min()) * 0.25
    ax.set_xlim(recente["ano_anterior_pct"].min() - 3, recente["ano_anterior_pct"].max() + folga)
    ax.grid(color="#eef0f3")
    ax.set_axisbelow(True)
    ax.set_xlabel("Alta no ano anterior (%)")
    ax.set_ylabel("Alta no ano seguinte, os últimos 12 meses (%)")
    ax.set_title(f"Quem subiu muito num ano continua subindo no seguinte?\n"
                 f"{len(recente)} itens do dia a dia, Brasil; correlação de postos = {br(rho, 2)}")
    salvar(fig, "persistencia.png")


def grafico_concentracao(conc):
    fig, ax = plt.subplots(figsize=(10, 4.6))
    x = range(len(conc))
    ax.plot(x, conc["top4_parte_do_ipca_pct"], color=LARANJA, linewidth=2.2)
    ax.scatter([len(conc) - 1], [conc["top4_parte_do_ipca_pct"].iloc[-1]], color=LARANJA, zorder=3, s=30)
    ax.text(len(conc) - 1, conc["top4_parte_do_ipca_pct"].iloc[-1] - 1.6,
            f"{br(conc['top4_parte_do_ipca_pct'].iloc[-1])}%", ha="center", va="top", fontsize=9.5)
    marcas = [i for i, f in enumerate(conc["fim"]) if f.endswith("-12") or i == len(conc) - 1]
    ax.set_xticks(marcas)
    ax.set_xticklabels([rotulo_curto(conc["fim"].iloc[i]) for i in marcas])
    ax.set_ylim(0, conc["top4_parte_do_ipca_pct"].max() * 1.25)
    ax.grid(axis="y", color="#e6e1d6")
    ax.set_axisbelow(True)
    ax.set_ylabel("% da alta do IPCA")
    ax.set_xlabel("Mês final da janela de 36 meses")
    ax.set_title("Parte da inflação de 36 meses explicada pelos 4 itens que mais pesaram\n"
                 f"Brasil, {len(conc)} janelas móveis desde jan/2020 (os 4 itens mudam de janela para janela)")
    salvar(fig, "concentracao_janelas.png")


def grafico_sp(comp, n=8):
    df = pd.concat([comp.head(n), comp.tail(n)])
    fig, ax = plt.subplots(figsize=(10, 6.6))
    valores = df["diferenca_sp_menos_brasil_pp"]
    cores = [LARANJA if v > 0 else AZUL for v in valores]
    ax.barh(range(len(df)), valores, color=cores, height=0.66)
    for y, (v, b, s) in enumerate(zip(valores, df["brasil_36m_pct"], df["sp_36m_pct"])):
        texto = f"{'+' if v > 0 else ''}{br(v)} p.p.  (SP {br(s)}%, Brasil {br(b)}%)"
        ax.text(v, y, ("  " + texto) if v > 0 else (texto + "  "), va="center",
                ha="left" if v > 0 else "right", fontsize=9)
    ax.set_yticks(range(len(df)))
    ax.set_yticklabels(df["subitem"])
    ax.invert_yaxis()
    ax.axvline(0, color=TEXTO, linewidth=0.8)
    limite = valores.abs().max() * 2.4
    ax.set_xlim(-limite, limite)
    ax.xaxis.set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_title("RM de São Paulo x Brasil: diferença na alta de 36 meses\n"
                 "laranja = subiu mais em SP; azul = subiu menos em SP (itens com peso de 0,2% ou mais)")
    salvar(fig, "sao_paulo_vs_brasil.png")


# ---------- 4. números e conclusões ----------

def calcular_numeros(r, rho_recente, pares):
    geral = r["01_visao_geral"]
    altas = r["02_maiores_altas"]
    quedas = r["03_maiores_quedas"]
    contrib = r["04_maiores_contribuicoes"]
    grupos = r["05_grupos"]
    comp = r["07_brasil_vs_sao_paulo"]

    def g(regiao, janela, coluna):
        return geral[(geral["regiao"] == regiao) & (geral["janela_meses"] == janela)][coluna].iloc[0]

    def grupo(regiao, janela, codigo, coluna="acumulado_pct"):
        return grupos[(grupos["regiao"] == regiao) & (grupos["janela_meses"] == janela)
                      & (grupos["codigo"] == codigo)][coluna].iloc[0]

    janela_total = int(geral["janela_meses"].max())
    fim = geral["fim"].iloc[0]
    a36 = altas[altas["janela_meses"] == 36]
    a12 = altas[altas["janela_meses"] == 12]
    a24 = altas[altas["janela_meses"] == 24]
    c36 = contrib[contrib["janela_meses"] == 36]
    ctot = contrib[contrib["janela_meses"] == janela_total]
    q36 = quedas[quedas["janela_meses"] == 36]
    atot = altas[altas["janela_meses"] == janela_total]
    top4 = c36.head(4)

    t = {
        **CONFERENCIA,
        "ultimo_mes": rotulo_mes(fim),
        "ultimo_mes_codigo": fim,
        "inicio_serie": rotulo_mes(geral["inicio"].min()),
        "meses_serie": str(janela_total),
        "periodo_12m": f"{rotulo_mes(g('Brasil', 12, 'inicio'))} a {rotulo_mes(fim)}",
        "periodo_24m": f"{rotulo_mes(g('Brasil', 24, 'inicio'))} a {rotulo_mes(fim)}",
        "periodo_36m": f"{rotulo_mes(g('Brasil', 36, 'inicio'))} a {rotulo_mes(fim)}",
        "peso_minimo": br(PESO_MINIMO),
        "subitens_brasil": str(int(g("Brasil", 36, "subitens"))),
        "subitens_sp": str(int(g("RM São Paulo", 36, "subitens"))),
    }
    for janela, rotulo in ((12, "12m"), (24, "24m"), (36, "36m"), (janela_total, "total")):
        t[f"ipca_br_{rotulo}"] = br(g("Brasil", janela, "ipca_acumulado_pct"))
        t[f"ipca_sp_{rotulo}"] = br(g("RM São Paulo", janela, "ipca_acumulado_pct"))
        t[f"soma_contrib_br_{rotulo}"] = br(g("Brasil", janela, "soma_contribuicoes_pp"), 2)
        t[f"acima_geral_br_{rotulo}"] = str(int(g("Brasil", janela, "subitens_acima_geral")))
        t[f"peso_acima_geral_br_{rotulo}"] = br(g("Brasil", janela, "peso_acima_geral_pct"))
        t[f"em_queda_br_{rotulo}"] = str(int(g("Brasil", janela, "subitens_em_queda")))
    for i in range(3):
        for df, rotulo in ((a12, "12m"), (a24, "24m"), (a36, "36m"), (atot, "total")):
            linha = df.iloc[i]
            t[f"alta_{rotulo}_{i + 1}"] = minuscula(linha["subitem"])
            t[f"alta_{rotulo}_{i + 1}_pct"] = br(linha["acumulado_pct"])
            t[f"alta_{rotulo}_{i + 1}_vezes"] = br(linha["vezes_o_geral"])
            t[f"alta_{rotulo}_{i + 1}_peso"] = br(linha["peso_inicio_pct"], 2)
    for i in range(4):
        linha = c36.iloc[i]
        t[f"contrib_36m_{i + 1}"] = minuscula(linha["subitem"])
        t[f"contrib_36m_{i + 1}_pp"] = br(linha["contribuicao_pp"], 2)
        t[f"contrib_36m_{i + 1}_alta"] = br(linha["acumulado_pct"])
        t[f"contrib_36m_{i + 1}_peso"] = br(linha["peso_inicio_pct"])
        t[f"contrib_36m_{i + 1}_nome"] = linha["subitem"]
    # o resto da conta: soma das contribuições de todos os subitens menos os 4 maiores
    soma_36m = g("Brasil", 36, "soma_contribuicoes_pp")
    t["contrib_36m_resto_pp"] = br(soma_36m - top4["contribuicao_pp"].sum(), 2)
    t["contrib_36m_resto_n"] = str(int(g("Brasil", 36, "subitens")) - 4)
    t["contrib_36m_top4_pp"] = br(top4["contribuicao_pp"].sum(), 2)
    t["contrib_36m_top4_parte"] = br(top4["parte_acumulada_pct"].iloc[-1])
    t["contrib_36m_top10_parte"] = br(c36["parte_acumulada_pct"].iloc[9])
    t["contrib_total_1"] = minuscula(ctot.iloc[0]["subitem"])
    t["contrib_total_1_pp"] = br(ctot.iloc[0]["contribuicao_pp"], 2)
    t["contrib_total_2"] = minuscula(ctot.iloc[1]["subitem"])
    t["contrib_total_2_pp"] = br(ctot.iloc[1]["contribuicao_pp"], 2)
    for i in range(3):
        t[f"queda_36m_{i + 1}"] = minuscula(q36.iloc[i]["subitem"])
        t[f"queda_36m_{i + 1}_pct"] = br(q36.iloc[i]["acumulado_pct"])
    for codigo, chave in (("11", "alim_dom"), ("12", "alim_fora"), ("2", "habitacao"),
                          ("5", "transportes"), ("6", "saude"), ("8", "educacao"),
                          ("9", "comunicacao"), ("3", "art_residencia")):
        for janela, rotulo in ((12, "12m"), (36, "36m"), (janela_total, "total")):
            t[f"{chave}_br_{rotulo}"] = br(grupo("Brasil", janela, codigo))
            t[f"{chave}_sp_{rotulo}"] = br(grupo("RM São Paulo", janela, codigo))
        t[f"{chave}_br_36m_contrib"] = br(grupo("Brasil", 36, codigo, "contribuicao_pp"), 2)
    # algum dos 4 que mais pesaram está entre as 15 maiores altas de 36 meses?
    t["top4_contrib_entre_maiores_altas"] = str(int(top4["codigo"].isin(a36["codigo"]).sum()))
    # item com a maior virada: subiu muito no ano anterior e caiu no recente
    # concentração em todas as janelas móveis de 36 meses (consulta 12)
    conc = r["12_concentracao_janelas_moveis"]
    parte = conc["top4_parte_do_ipca_pct"]
    t["janelas_n"] = str(len(conc))
    t["janelas_min"] = br(parte.min())
    t["janelas_max"] = br(parte.max())
    t["janelas_mediana"] = br(parte.median())
    t["janelas_min_periodo"] = (f"{rotulo_mes(conc.loc[parte.idxmin(), 'inicio'])} a "
                                f"{rotulo_mes(conc.loc[parte.idxmin(), 'fim'])}")
    t["janelas_max_periodo"] = (f"{rotulo_mes(conc.loc[parte.idxmax(), 'inicio'])} a "
                                f"{rotulo_mes(conc.loc[parte.idxmax(), 'fim'])}")
    t["janelas_com_item1"] = str(int(conc["top4_itens"].str.split("; ")
                                     .apply(lambda nomes: t["contrib_36m_1_nome"] in nomes).sum()))
    # listas de 15 itens montadas antes do período, medidas nos 12 meses seguintes (consulta 13)
    lx = r["13_altas_x_pesos"]
    parte = lx.pivot(index="mes_escolha", columns="lista", values="parte_do_ipca_pct")
    vezes = lx.pivot(index="mes_escolha", columns="lista", values="alta_vezes_o_ipca")
    ultimo = lx[lx["mes_escolha"] == lx["mes_escolha"].max()]
    t["listas_n"] = str(len(parte))
    t["listas_primeiro"] = (f"{rotulo_mes(lx['inicio_seguinte'].min())} a "
                            f"{rotulo_mes(lx.loc[lx['inicio_seguinte'].idxmin(), 'fim_seguinte'])}")
    t["listas_ultimo"] = (f"{rotulo_mes(ultimo['inicio_seguinte'].iloc[0])} a "
                          f"{rotulo_mes(ultimo['fim_seguinte'].iloc[0])}")
    t["listas_ultimo_escolha"] = rotulo_mes(ultimo["mes_escolha"].iloc[0])
    t["listas_peso_vence"] = str(int((parte["maior peso"] > parte["maior alta anterior"]).sum()))
    for lista, chave in (("maior peso", "lpeso"), ("maior alta anterior", "laltas"),
                         ("maior contribuição (escolhida depois)", "lteto")):
        linha = ultimo[ultimo["lista"] == lista].iloc[0]
        t[f"{chave}_peso_ultimo"] = br(linha["peso_somado_pct"])
        t[f"{chave}_parte_ultimo"] = br(linha["parte_do_ipca_pct"])
        t[f"{chave}_parte_mediana"] = br(parte[lista].median())
        t[f"{chave}_parte_min"] = br(parte[lista].min())
        t[f"{chave}_parte_max"] = br(parte[lista].max())
        t[f"{chave}_peso_mediana"] = br(lx.loc[lx["lista"] == lista, "peso_somado_pct"].median())
        t[f"{chave}_vezes_mediana"] = br(vezes[lista].median(), 2)
    pers = r["09_persistencia"]
    virada = pers.loc[(pers["ano_anterior_pct"] - pers["ano_recente_pct"]).idxmax()]
    t["virada_item"] = minuscula(virada["subitem"])
    t["ano_anterior_periodo"] = (f"{rotulo_mes(g('Brasil', 24, 'inicio'))} a "
                                 f"{rotulo_mes(str(pd.Period(g('Brasil', 12, 'inicio'), 'M') - 1))}")
    t["virada_antes"] = br(virada["ano_anterior_pct"])
    t["virada_depois"] = br(abs(virada["ano_recente_pct"]))
    t["virada_verbo"] = "caiu" if virada["ano_recente_pct"] < 0 else "subiu só"
    sp_mais = comp.iloc[0]
    sp_menos = comp.iloc[-1]
    t.update({
        "sp_mais": minuscula(sp_mais["subitem"]), "sp_mais_sp": br(sp_mais["sp_36m_pct"]),
        "sp_mais_br": br(sp_mais["brasil_36m_pct"]),
        "sp_menos": minuscula(sp_menos["subitem"]), "sp_menos_sp": br(sp_menos["sp_36m_pct"]),
        "sp_menos_br": br(sp_menos["brasil_36m_pct"]),
        "rho_recente": br(rho_recente, 2),
        "rho_min": br(pares["spearman"].min(), 2), "rho_max": br(pares["spearman"].max(), 2),
        "pares_anos": f"{pares['par'].iloc[0].split('->')[0]} a {pares['par'].iloc[-1].split('->')[1]}",
        "n_pares": str(len(pares)),
        "topo_fica_min": br(pares["topo_acima_mediana_no_ano_seguinte_pct"].min()),
        "topo_fica_max": br(pares["topo_acima_mediana_no_ano_seguinte_pct"].max()),
        "subitens_persistencia": str(len(r["09_persistencia"])),
        "pares_subitens_min": str(int(pares["subitens"].min())),
        "pares_subitens_max": str(int(pares["subitens"].max())),
    })

    conclusoes = [
        f"Índice geral: até {t['ultimo_mes']} (último mês publicado), o IPCA acumulou {t['ipca_br_12m']}% "
        f"em 12 meses, {t['ipca_br_24m']}% em 24 meses e {t['ipca_br_36m']}% em 36 meses no Brasil. "
        f"Desde jan/2020 foram {t['ipca_br_total']}%. Na Região Metropolitana de São Paulo: "
        f"{t['ipca_sp_12m']}%, {t['ipca_sp_24m']}%, {t['ipca_sp_36m']}% e {t['ipca_sp_total']}%.",
        f"Itens que mais subiram (com peso de {t['peso_minimo']}% ou mais no orçamento): em 12 meses, "
        f"{t['alta_12m_1']} (+{t['alta_12m_1_pct']}%, {t['alta_12m_1_vezes']} vezes o IPCA); em 36 meses, "
        f"{t['alta_36m_1']} (+{t['alta_36m_1_pct']}%), {t['alta_36m_2']} (+{t['alta_36m_2_pct']}%) e "
        f"{t['alta_36m_3']} (+{t['alta_36m_3_pct']}%), cerca de {t['alta_36m_3_vezes']} a "
        f"{t['alta_36m_1_vezes']} vezes o índice. Desde jan/2020, {t['alta_total_1']} lidera com "
        f"+{t['alta_total_1_pct']}%.",
        f"O que mais pesou: em 36 meses, {t['contrib_36m_1']} ({t['contrib_36m_1_pp']} ponto), "
        f"{t['contrib_36m_2']} ({t['contrib_36m_2_pp']}), {t['contrib_36m_3']} ({t['contrib_36m_3_pp']}) e "
        f"{t['contrib_36m_4']} ({t['contrib_36m_4_pp']}) somam {t['contrib_36m_top4_pp']} dos "
        f"{t['ipca_br_36m']} pontos do IPCA, ou {t['contrib_36m_top4_parte']}% da inflação do período. "
        + ("Nenhum deles está entre as 15 maiores altas: pesam porque ocupam uma parte grande do orçamento."
           if t["top4_contrib_entre_maiores_altas"] == "0" else
           f"{t['top4_contrib_entre_maiores_altas']} deles também estão entre as 15 maiores altas."),
        f"Listas montadas antes do período: em {t['listas_n']} períodos de 12 meses ({t['listas_primeiro']} até "
        f"{t['listas_ultimo']}), os 15 itens de maior peso no mês anterior explicaram mais da inflação seguinte "
        f"que os 15 que mais tinham subido nos 12 meses anteriores (peso de {t['peso_minimo']}% ou mais) em "
        f"{t['listas_peso_vence']} deles; medianas de {t['lpeso_parte_mediana']}% e {t['laltas_parte_mediana']}%. "
        f"A lista de peso ocupa cerca de {t['lpeso_peso_mediana']}% do orçamento e a de altas, "
        f"{t['laltas_peso_mediana']}%. Na mediana, os itens da lista de altas subiram {t['laltas_vezes_mediana']} "
        f"vez o IPCA do período seguinte. A lista das 15 maiores contribuições, escolhida depois de saber o "
        f"resultado, explicou {t['lteto_parte_mediana']}% na mediana e serve só de teto. Nas "
        f"{t['janelas_n']} janelas móveis de 36 meses desde jan/2020, os 4 itens que mais pesaram em cada uma "
        f"explicaram entre {t['janelas_min']}% e {t['janelas_max']}% da alta (mediana de {t['janelas_mediana']}%); "
        f"{t['contrib_36m_1']} esteve entre os 4 em {t['janelas_com_item1']} delas.",
        f"Grupos em 36 meses (Brasil): alimentação no domicílio +{t['alim_dom_br_36m']}%, saúde e cuidados "
        f"pessoais +{t['saude_br_36m']}%, habitação +{t['habitacao_br_36m']}% e transportes "
        f"+{t['transportes_br_36m']}%, contra {t['ipca_br_36m']}% do índice geral. Educação subiu "
        f"{t['educacao_br_36m']}% e comunicação só {t['comunicacao_br_36m']}%. Desde jan/2020, a "
        f"alimentação no domicílio subiu {t['alim_dom_br_total']}%, bem acima dos {t['ipca_br_total']}% do índice.",
        f"São Paulo: em 36 meses a alimentação no domicílio subiu {t['alim_dom_sp_36m']}% na RM de São "
        f"Paulo, contra {t['alim_dom_br_36m']}% no Brasil. Comparando os mesmos {t['sp_teste_n']} itens do dia a dia "
        f"nas duas cestas, a alta em SP ficou em média {t['sp_teste_media']} ponto acima (intervalo de 95% por "
        f"bootstrap de {t['sp_teste_ic_min']} a {t['sp_teste_ic_max']}; p = {t['sp_teste_p']} por troca de sinal), "
        f"e SP subiu mais em {t['sp_teste_maior']} deles. Entre os itens com peso de {t['peso_minimo']}% "
        f"ou mais nas duas cestas, {t['sp_mais']} foi o que mais se descolou para cima "
        f"({t['sp_mais_sp']}% em SP contra {t['sp_mais_br']}% no Brasil), e {t['sp_menos']} para baixo "
        f"({t['sp_menos_sp']}% contra {t['sp_menos_br']}%).",
        f"Quedas e persistência: em 36 meses, {t['queda_36m_1']} ({t['queda_36m_1_pct']}%), "
        f"{t['queda_36m_2']} ({t['queda_36m_2_pct']}%) e {t['queda_36m_3']} ({t['queda_36m_3_pct']}%) "
        f"ficaram mais baratos. A alta de um ano diz pouco sobre a do ano seguinte: a correlação de postos "
        f"entre os dois últimos períodos de 12 meses foi {t['rho_recente']} ({t['subitens_persistencia']} "
        f"itens; intervalo de 95% por bootstrap de {t['rho_recente_ic_min']} a {t['rho_recente_ic_max']}, "
        f"p = {t['rho_recente_p']} por permutação), e nos {t['n_pares']} pares de anos de {t['pares_anos']} "
        f"ficou entre {t['rho_min']} e {t['rho_max']} (correlação fraca; só {t['pares_signif_5pct']} dos "
        f"{t['n_pares']} pares com p abaixo de 0,05). Dos itens no quarto de maior alta de um ano "
        f"({t['topo_n_min']} a {t['topo_n_max']} itens por par, grupos pequenos e com muito ruído), entre "
        f"{t['topo_fica_min']}% e {t['topo_fica_max']}% ficaram na metade de cima no ano seguinte "
        f"(50% seria o esperado por acaso). Exemplo de virada: {t['virada_item']} subiu "
        f"{t['virada_antes']}% de {t['ano_anterior_periodo']} e {t['virada_verbo']} {t['virada_depois']}% "
        f"de {t['periodo_12m']}.",
    ]
    return t, conclusoes


# ---------- 5. painel ----------

def gerar_painel(t, conclusoes, r, pares):
    completo = r["08_subitens_completo"]
    conc = r["12_concentracao_janelas_moveis"]
    # pares de anos (consulta 10 + persistencia) e o par mais recente de 12 meses, em destaque
    pares = [{"rotulo": p["par"].replace("->", " para "), "rho": p["spearman"], "ic_min": p["ic95_min"],
              "ic_max": p["ic95_max"]} for p in pares.to_dict("records")]
    pares.append({"rotulo": "últimos 2 períodos de 12 meses", "destaque": True,
                  "rho": float(t["rho_recente"].replace(",", ".")),
                  "ic_min": float(t["rho_recente_ic_min"].replace(",", ".")),
                  "ic_max": float(t["rho_recente_ic_max"].replace(",", "."))})
    dados = {
        "ultimo_mes": t["ultimo_mes"],
        "geral": r["01_visao_geral"].to_dict("records"),
        "grupos": r["05_grupos"].to_dict("records"),
        "indice_mensal": r["06_indice_mensal"][["mes", "codigo", "categoria", "indice_dez2019_100"]]
            .to_dict("records"),
        "subitens": completo.to_dict("records"),
        "brasil_vs_sp_36m": r["07_brasil_vs_sao_paulo"].to_dict("records"),
        "persistencia_recente": r["09_persistencia"].to_dict("records"),
        "janelas": [{"fim": f, "parte": v} for f, v in
                    zip(conc["fim"], conc["top4_parte_do_ipca_pct"])],
        "pares": pares,
        "conclusoes": conclusoes,
    }
    (RESULTADOS / "painel_dados.json").write_text(
        json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    texto = (PASTA / "painel_modelo.html").read_text(encoding="utf-8")
    achados = "\n".join(f"<li>{html.escape(c)}</li>" for c in conclusoes)
    texto = (texto.replace("__ULTIMO_MES__", html.escape(t["ultimo_mes"]))
                  .replace("__IPCA_36M__", t["ipca_br_36m"])
                  .replace("__ACHADOS__", achados)
                  .replace("__DADOS__", json.dumps(
                      {"subitens": dados["subitens"], "geral": dados["geral"],
                       "janelas": dados["janelas"], "pares": dados["pares"]},
                      ensure_ascii=False).replace("</", "<\\/")))
    # __T_chave__ no modelo recebe o número de mesmo nome de numeros.json
    texto = re.sub(r"__T_(\w+?)__", lambda m: html.escape(t[m.group(1)]), texto)
    # __C_chave__ = o mesmo número com ponto decimal, para largura de barra no CSS
    texto = re.sub(r"__C_(\w+?)__", lambda m: t[m.group(1)].replace(".", "").replace(",", "."), texto)
    (PASTA / "painel.html").write_text(texto, encoding="utf-8")


def imagem_linkedin(contrib, t, janela=36, n=8):
    """Imagem 1080x1350 para o post: o número principal e o gráfico que prova."""
    df = contrib[contrib["janela_meses"] == janela].head(n).iloc[::-1]
    fig = plt.figure(figsize=(7.2, 9), dpi=150, facecolor=PAPEL)
    fig.text(0.07, 0.935, f"IPCA POR ITEM · IBGE (SIDRA 7060) · {t['periodo_36m'].upper()}",
             fontsize=10.5, color=GRAFITE, fontweight="bold")
    fig.text(0.07, 0.80, f"{t['contrib_36m_top4_parte']}%", fontsize=62, fontweight="bold", color=TINTA)
    fig.text(0.07, 0.700, f"da alta de {t['ipca_br_36m']}% do IPCA em 36 meses veio\n"
             f"de só 4 itens, nenhum entre os que mais subiram:\n"
             f"pesam porque ocupam muito do orçamento",
             fontsize=14.5, color=TINTA, linespacing=1.35)
    fig.text(0.07, 0.645, "Itens que mais pesaram na inflação (pontos percentuais)",
             fontsize=11.5, color=TINTA, fontweight="bold")
    ax = fig.add_axes([0.40, 0.19, 0.52, 0.43], facecolor=PAPEL)
    cores = [COBALTO if i >= len(df) - 4 else "#9AA3B5" for i in range(len(df))]
    ax.barh(df["subitem"], df["contribuicao_pp"], color=cores, height=0.65)
    for y, v in enumerate(df["contribuicao_pp"]):
        ax.text(v + 0.015, y, br(v, 2), va="center", fontsize=10.5, color=TINTA)
    ax.set_xlim(0, df["contribuicao_pp"].max() * 1.25)
    ax.tick_params(length=0, labelsize=10.5)
    ax.set_xticks([])
    for lado in ("top", "right", "bottom"):
        ax.spines[lado].set_visible(False)
    ax.spines["left"].set_color("#B9C0B4")
    fig.text(0.07, 0.135, f"Contribuição = peso no orçamento x alta do período. Brasil, {t['periodo_36m']}.",
             fontsize=9.5, color=GRAFITE)
    fig.text(0.07, 0.075, "Luan Carvalho · github.com/CarvalhoO3/inflacao-por-item-ipca",
             fontsize=11, color=TINTA, fontweight="bold")
    fig.text(0.07, 0.05, "SQL com CTE e funções de janela (SQLite) · Python · dados abertos do IBGE",
             fontsize=9.5, color=GRAFITE)
    fig.savefig(PASTA / "linkedin-imagem.png", dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def main():
    GRAFICOS.mkdir(exist_ok=True)
    con, _ = carregar_banco()
    r = rodar_consultas(con)
    con.close()
    rho_recente, pares = persistencia(r)
    comparar_sp_brasil(r)

    grafico_altas(r["02_maiores_altas"], 36, "altas_36m.png")
    grafico_altas(r["02_maiores_altas"], 12, "altas_12m.png", n=10)
    grafico_altas(r["02_maiores_altas"], 24, "altas_24m.png", n=10)
    grafico_contribuicoes(r["04_maiores_contribuicoes"])
    grafico_grupos(r["05_grupos"])
    grafico_indice(r["06_indice_mensal"])
    grafico_persistencia(r["09_persistencia"], rho_recente)
    grafico_sp(r["07_brasil_vs_sao_paulo"])
    grafico_concentracao(r["12_concentracao_janelas_moveis"])

    t, conclusoes = calcular_numeros(r, rho_recente, pares)
    (RESULTADOS / "numeros.json").write_text(
        json.dumps({"texto": t, "conclusoes": conclusoes}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    (RESULTADOS / "conclusoes.md").write_text(
        "\n".join(f"{i}. {c}" for i, c in enumerate(conclusoes, start=1)) + "\n", encoding="utf-8")
    gerar_painel(t, conclusoes, r, pares)
    imagem_linkedin(r["04_maiores_contribuicoes"], t)

    print("\nConclusões")
    for i, c in enumerate(conclusoes, start=1):
        print(f"  {i}. {c}")
    print("\nPronto: graficos/, resultados/ e painel.html atualizados.")


if __name__ == "__main__":
    main()
