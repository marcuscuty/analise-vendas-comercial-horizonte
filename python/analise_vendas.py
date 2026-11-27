"""
Análise exploratória de vendas | Comercial Horizonte (2022-2025)

Lê os CSVs da pasta dados/, calcula os indicadores principais e salva
os gráficos em imagens/. Também grava tabelas-resumo em dados/resumos/.

Uso (a partir da raiz do projeto):
    python python/analise_vendas.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "dados"
IMAGENS = RAIZ / "imagens"
RESUMOS = DADOS / "resumos"
IMAGENS.mkdir(exist_ok=True)
RESUMOS.mkdir(exist_ok=True)

AZUL = "#2a78d6"
AZUIS_ANOS = {2022: "#a9c9f0", 2023: "#6fa6e6", 2024: "#3d83d8", 2025: "#1b4f94"}
CINZA = "#52514e"
LARANJA = "#eb6834"

plt.rcParams.update({
    "figure.dpi": 110,
    "savefig.dpi": 150,
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#c9c8c2",
    "axes.labelcolor": CINZA,
    "xtick.color": CINZA,
    "ytick.color": CINZA,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.grid": True,
    "grid.color": "#ebeae6",
    "grid.linewidth": 0.8,
    "axes.axisbelow": True,
})

MESES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]


def brl(valor, casas=0):
    """Formata número como moeda brasileira: 1234567.8 -> R$ 1.234.568"""
    texto = f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def milhoes(x, _pos=None):
    return f"R$ {x / 1e6:.1f} mi".replace(".", ",")


def mil(x, _pos=None):
    return f"R$ {x / 1e3:.0f} mil"


# --------------------------------------------------------------------------
# 1. Carga e preparação
# --------------------------------------------------------------------------
def carregar():
    pedidos = pd.read_csv(DADOS / "pedidos.csv", parse_dates=["data_pedido", "data_entrega"])
    itens = pd.read_csv(DADOS / "itens_pedido.csv")
    produtos = pd.read_csv(DADOS / "produtos.csv")
    categorias = pd.read_csv(DADOS / "categorias.csv").rename(columns={"nome": "categoria"})
    clientes = pd.read_csv(DADOS / "clientes.csv", parse_dates=["data_cadastro"])
    vendedores = pd.read_csv(DADOS / "vendedores.csv").rename(columns={"nome": "vendedor"})

    produtos = produtos.rename(columns={"nome": "produto"}).merge(categorias, on="categoria_id")
    clientes = clientes.rename(columns={"nome": "cliente", "tipo": "tipo_cliente"})

    vendas = (
        itens.merge(pedidos, on="pedido_id")
        .merge(produtos[["produto_id", "produto", "categoria"]], on="produto_id")
        .merge(clientes, on="cliente_id")
        .merge(vendedores[["vendedor_id", "vendedor"]], on="vendedor_id", how="left")
    )
    vendas["receita"] = (vendas["quantidade"] * vendas["preco_unitario"]
                         * (1 - vendas["desconto_pct"] / 100)).round(2)
    vendas["custo_total"] = (vendas["quantidade"] * vendas["custo_unitario"]).round(2)
    vendas["lucro"] = vendas["receita"] - vendas["custo_total"]
    vendas["ano"] = vendas["data_pedido"].dt.year
    vendas["mes"] = vendas["data_pedido"].dt.month
    return pedidos, vendas


# --------------------------------------------------------------------------
# 2. Indicadores
# --------------------------------------------------------------------------
def indicadores_anuais(vendas):
    v = vendas[vendas["status"] == "Concluído"]
    anual = v.groupby("ano").agg(
        pedidos=("pedido_id", "nunique"),
        unidades=("quantidade", "sum"),
        receita=("receita", "sum"),
        lucro=("lucro", "sum"),
    )
    anual["ticket_medio"] = anual["receita"] / anual["pedidos"]
    anual["margem_pct"] = 100 * anual["lucro"] / anual["receita"]
    anual["crescimento_pct"] = anual["receita"].pct_change() * 100
    return anual.round(2)


# --------------------------------------------------------------------------
# 3. Gráficos
# --------------------------------------------------------------------------
def grafico_receita_anual(anual):
    fig, ax = plt.subplots(figsize=(7, 4.2))
    barras = ax.bar(anual.index.astype(str), anual["receita"], color=AZUL, width=0.55)
    for barra, (ano, linha) in zip(barras, anual.iterrows()):
        ax.text(barra.get_x() + barra.get_width() / 2, barra.get_height() + 40000,
                milhoes(linha["receita"]), ha="center", color="#0b0b0b", fontsize=10)
        if pd.notna(linha["crescimento_pct"]):
            ax.text(barra.get_x() + barra.get_width() / 2, barra.get_height() / 2,
                    f"+{linha['crescimento_pct']:.1f}%".replace(".", ","),
                    ha="center", color="white", fontsize=10, fontweight="bold")
    ax.set_title("Receita anual e crescimento sobre o ano anterior")
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(milhoes))
    ax.set_ylim(0, anual["receita"].max() * 1.12)
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    fig.savefig(IMAGENS / "01_receita_anual.png")
    plt.close(fig)


def grafico_sazonalidade(vendas):
    v = vendas[vendas["status"] == "Concluído"]
    mensal = v.groupby(["ano", "mes"])["receita"].sum().unstack(0)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for ano in mensal.columns:
        ax.plot(MESES, mensal[ano], color=AZUIS_ANOS[ano], linewidth=2,
                marker="o", markersize=4, label=str(ano))
    ax.set_title("Receita mensal por ano: novembro e dezembro puxam o resultado")
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(mil))
    ax.set_xlim(-0.3, 11.3)
    ax.legend(frameon=False, ncol=4, loc="upper left")
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    fig.savefig(IMAGENS / "02_sazonalidade_mensal.png")
    plt.close(fig)


def grafico_categorias(vendas):
    v = vendas[vendas["status"] == "Concluído"]
    cat = v.groupby("categoria").agg(receita=("receita", "sum"), lucro=("lucro", "sum"))
    cat["margem"] = 100 * cat["lucro"] / cat["receita"]
    cat = cat.sort_values("receita")
    fig, ax = plt.subplots(figsize=(8, 4.2))
    barras = ax.barh(cat.index, cat["receita"], color=AZUL, height=0.6)
    total = cat["receita"].sum()
    for barra, (nome, linha) in zip(barras, cat.iterrows()):
        ax.text(barra.get_width() + 40000, barra.get_y() + barra.get_height() / 2,
                f"{milhoes(linha['receita'])}  ({100 * linha['receita'] / total:.0f}%)  "
                f"margem {linha['margem']:.0f}%".replace(".", ","),
                va="center", fontsize=9, color="#0b0b0b")
    ax.set_title("Receita por categoria (2022-2025)")
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(milhoes))
    ax.set_xlim(0, cat["receita"].max() * 1.6)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(IMAGENS / "03_receita_por_categoria.png")
    plt.close(fig)


def grafico_top_produtos(vendas):
    v = vendas[(vendas["status"] == "Concluído") & (vendas["ano"] == 2025)]
    top = (v.groupby("produto")["receita"].sum().sort_values(ascending=False).head(10)
           .sort_values())
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    barras = ax.barh(top.index, top.values, color=AZUL, height=0.6)
    for barra in barras:
        ax.text(barra.get_width() + 3000, barra.get_y() + barra.get_height() / 2,
                mil(barra.get_width()), va="center", fontsize=9)
    ax.set_title("10 produtos que mais faturaram em 2025")
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(mil))
    ax.set_xlim(0, top.max() * 1.18)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(IMAGENS / "04_top_produtos_2025.png")
    plt.close(fig)


def grafico_cidades(vendas):
    v = vendas[vendas["status"] == "Concluído"]
    cid = v.groupby("cidade")["receita"].sum().sort_values()
    fig, ax = plt.subplots(figsize=(8, 4.6))
    barras = ax.barh(cid.index, cid.values, color=AZUL, height=0.6)
    for barra in barras:
        ax.text(barra.get_width() + 15000, barra.get_y() + barra.get_height() / 2,
                milhoes(barra.get_width()), va="center", fontsize=9)
    ax.set_title("Receita por cidade do cliente (2022-2025)")
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(milhoes))
    ax.set_xlim(0, cid.max() * 1.15)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(IMAGENS / "05_receita_por_cidade.png")
    plt.close(fig)


def grafico_desconto_margem(vendas):
    v = vendas[vendas["status"] == "Concluído"]
    d = v.groupby("desconto_pct").agg(receita=("receita", "sum"), lucro=("lucro", "sum"))
    d["margem"] = 100 * d["lucro"] / d["receita"]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(d.index.astype(int).astype(str) + "%", d["margem"], color=LARANJA,
            linewidth=2.2, marker="o")
    for x, y in zip(d.index.astype(int).astype(str) + "%", d["margem"]):
        ax.annotate(f"{y:.1f}%".replace(".", ","), (x, y), textcoords="offset points",
                    xytext=(0, 9), ha="center", fontsize=9)
    ax.set_title("Quanto maior o desconto, menor a margem")
    ax.set_xlabel("Desconto concedido no item")
    ax.set_ylabel("Margem bruta")
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax.set_ylim(d["margem"].min() - 5, d["margem"].max() + 5)
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    fig.savefig(IMAGENS / "06_desconto_vs_margem.png")
    plt.close(fig)


def grafico_pareto_clientes(vendas):
    v = vendas[vendas["status"] == "Concluído"]
    por_cliente = v.groupby("cliente_id")["receita"].sum().sort_values(ascending=False)
    acum = por_cliente.cumsum() / por_cliente.sum() * 100
    pct_clientes = (pd.Series(range(1, len(acum) + 1)) / len(acum) * 100).values
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.plot(pct_clientes, acum.values, color=AZUL, linewidth=2.2)
    n80 = int((acum <= 80).sum())
    p80 = 100 * n80 / len(acum)
    ax.axhline(80, color="#9a9992", linestyle="--", linewidth=1)
    ax.plot([p80], [80], marker="o", color=LARANJA, markersize=7)
    ax.annotate(f"{p80:.0f}% dos clientes geram 80% da receita".replace(".", ","),
                (p80, 80), textcoords="offset points", xytext=(15, -25), fontsize=9)
    ax.set_title("Concentração de receita nos clientes")
    ax.set_xlabel("% de clientes (do maior para o menor)")
    ax.set_ylabel("% da receita acumulada")
    ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 102)
    fig.tight_layout()
    fig.savefig(IMAGENS / "07_curva_clientes.png")
    plt.close(fig)
    return p80


# --------------------------------------------------------------------------
# 4. Execução
# --------------------------------------------------------------------------
def main():
    pedidos, vendas = carregar()
    concl = vendas[vendas["status"] == "Concluído"]

    anual = indicadores_anuais(vendas)
    anual.to_csv(RESUMOS / "indicadores_anuais.csv")

    print("=" * 60)
    print("INDICADORES ANUAIS (pedidos concluídos)")
    print("=" * 60)
    print(anual.to_string())

    # resumos extras
    por_cat = concl.groupby("categoria")[["receita", "lucro"]].sum().sort_values("receita", ascending=False)
    por_cat["margem_pct"] = (100 * por_cat["lucro"] / por_cat["receita"]).round(1)
    por_cat.round(2).to_csv(RESUMOS / "receita_por_categoria.csv")

    por_vend = (concl.dropna(subset=["vendedor"]).groupby("vendedor")
                .agg(pedidos=("pedido_id", "nunique"), receita=("receita", "sum"))
                .sort_values("receita", ascending=False))
    por_vend["ticket_medio"] = por_vend["receita"] / por_vend["pedidos"]
    por_vend.round(2).to_csv(RESUMOS / "desempenho_vendedores.csv")

    taxas = pedidos.assign(ano=pedidos["data_pedido"].dt.year).groupby("ano")["status"] \
        .value_counts(normalize=True).unstack().mul(100).round(1)
    print("\nStatus dos pedidos (% por ano)")
    print(taxas.to_string())

    mes_pico = concl.groupby("mes")["receita"].sum().idxmax()
    sem_vend = concl.drop_duplicates("pedido_id")["vendedor"].isna().mean() * 100
    prazo = (pedidos.loc[pedidos["canal_venda"] != "Loja Física", "data_entrega"]
             - pedidos.loc[pedidos["canal_venda"] != "Loja Física", "data_pedido"]).dt.days.mean()

    print("\nPontos de atenção")
    print(f"- Mês de maior receita acumulada: {MESES[mes_pico - 1]}")
    print(f"- Pedidos concluídos sem vendedor (venda direta online): {sem_vend:.1f}%")
    print(f"- Prazo médio de entrega fora da loja física: {prazo:.1f} dias")

    grafico_receita_anual(anual)
    grafico_sazonalidade(vendas)
    grafico_categorias(vendas)
    grafico_top_produtos(vendas)
    grafico_cidades(vendas)
    grafico_desconto_margem(vendas)
    p80 = grafico_pareto_clientes(vendas)
    print(f"- Clientes necessários para 80% da receita: {p80:.0f}%")
    print(f"\nGráficos salvos em {IMAGENS}")


if __name__ == "__main__":
    main()
