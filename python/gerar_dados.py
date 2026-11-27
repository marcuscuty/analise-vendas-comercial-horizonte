"""
Gera a base fictícia da Comercial Horizonte (2022 a 2025).

Saídas:
  dados/*.csv                  tabelas prontas para importar
  sql/02_carga_dados.sql       INSERTs equivalentes aos CSVs

Uso: python python/gerar_dados.py
A semente fixa garante que todo mundo que rodar obtém os mesmos dados.
"""
import csv
import math
import random
from datetime import date, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
random.seed(2024)

INICIO = date(2022, 1, 1)
FIM = date(2025, 12, 31)

# --------------------------------------------------------------------------
# Cadastros básicos
# --------------------------------------------------------------------------
CATEGORIAS = [
    (1, "Informática"),
    (2, "Periféricos"),
    (3, "Escritório"),
    (4, "Papelaria"),
    (5, "Redes e Cabos"),
    (6, "Armazenamento"),
]

# (nome, categoria_id, custo, preco_tabela_2022, ano_lancamento, peso_popularidade)
PRODUTOS_BASE = [
    ("Notebook 15,6 pol i5 8GB 256GB SSD", 1, 2380, 3290, 2022, 3),
    ("Notebook 14 pol Ryzen 5 16GB 512GB SSD", 1, 3050, 4190, 2023, 2),
    ("Notebook 15,6 pol Celeron 4GB 128GB", 1, 1290, 1790, 2022, 4),
    ("Desktop Compacto i3 8GB 240GB SSD", 1, 1650, 2290, 2022, 3),
    ("All in One 21,5 pol i5 8GB 256GB", 1, 2790, 3790, 2023, 1),
    ("Monitor LED 19 pol HDMI", 1, 340, 529, 2022, 6),
    ("Monitor LED 24 pol Full HD IPS", 1, 540, 799, 2022, 7),
    ("Monitor Curvo 27 pol 75Hz", 1, 890, 1289, 2023, 3),
    ("Tablet 10 pol 64GB Wi-Fi", 1, 560, 849, 2022, 4),
    ("Estabilizador 1000VA", 1, 190, 289, 2022, 4),
    ("Nobreak 1200VA Senoidal", 1, 740, 1090, 2022, 3),

    ("Mouse sem fio 1600 DPI", 2, 17, 39.9, 2022, 22),
    ("Mouse Gamer RGB 7200 DPI", 2, 46, 89.9, 2022, 9),
    ("Teclado ABNT2 USB", 2, 24, 49.9, 2022, 16),
    ("Teclado Mecânico Compacto", 2, 120, 219, 2023, 5),
    ("Kit Teclado e Mouse sem fio", 2, 52, 99.9, 2022, 14),
    ("Headset com Microfone USB", 2, 58, 119, 2022, 11),
    ("Webcam Full HD 1080p", 2, 74, 149, 2022, 8),
    ("Caixa de Som Bluetooth 20W", 2, 62, 129, 2023, 6),
    ("Mousepad Grande 70x30", 2, 12, 29.9, 2022, 10),
    ("Suporte para Notebook Dobrável", 2, 28, 64.9, 2022, 7),

    ("Cadeira de Escritório Giratória", 3, 215, 399, 2022, 6),
    ("Cadeira Ergonômica com Apoio Lombar", 3, 520, 899, 2023, 3),
    ("Mesa para Computador 120cm", 3, 190, 349, 2022, 4),
    ("Gaveteiro 3 Gavetas com Chave", 3, 140, 259, 2022, 3),
    ("Luminária de Mesa LED", 3, 26, 59.9, 2022, 8),
    ("Fragmentadora de Papel 10 Folhas", 3, 210, 379, 2022, 2),
    ("Calculadora de Mesa 12 Dígitos", 3, 15, 34.9, 2022, 9),
    ("Quadro Branco 90x60", 3, 68, 129, 2022, 4),

    ("Papel Sulfite A4 500 fls (resma)", 4, 17.5, 28.9, 2022, 40),
    ("Caixa de Papel A4 com 10 resmas", 4, 168, 259, 2022, 8),
    ("Caneta Esferográfica Azul (cx 50)", 4, 22, 44.9, 2022, 12),
    ("Caderno Universitário 200 fls", 4, 9.5, 19.9, 2022, 18),
    ("Pasta Suspensa (pct 25)", 4, 24, 49.9, 2022, 8),
    ("Grampeador de Mesa 26/6", 4, 11, 24.9, 2022, 9),
    ("Post-it 76x76 (bloco)", 4, 4.8, 11.9, 2022, 20),
    ("Toner Compatível Preto", 4, 62, 129, 2022, 10),
    ("Cartucho de Tinta Preto", 4, 54, 109, 2022, 9),

    ("Roteador Wi-Fi N 300Mbps", 5, 42, 89.9, 2022, 10),
    ("Roteador Wi-Fi 6 AX1800", 5, 190, 349, 2023, 4),
    ("Switch 8 Portas Gigabit", 5, 72, 149, 2022, 6),
    ("Cabo de Rede Cat6 (caixa 305m)", 5, 330, 549, 2022, 3),
    ("Cabo HDMI 2m", 5, 11, 29.9, 2022, 20),
    ("Cabo USB-C 1m", 5, 8.5, 24.9, 2022, 24),
    ("Hub USB 4 Portas", 5, 19, 44.9, 2022, 10),
    ("Adaptador Wi-Fi USB", 5, 14, 34.9, 2022, 8),
    ("Filtro de Linha 6 Tomadas", 5, 17, 39.9, 2022, 15),

    ("Pen Drive 32GB", 6, 14, 34.9, 2022, 18),
    ("Pen Drive 128GB", 6, 32, 69.9, 2022, 10),
    ("SSD 240GB SATA", 6, 108, 189, 2022, 8),
    ("SSD 480GB SATA", 6, 175, 299, 2022, 6),
    ("SSD NVMe 1TB", 6, 330, 529, 2023, 4),
    ("HD Externo 1TB USB 3.0", 6, 215, 359, 2022, 6),
    ("Cartão de Memória 64GB", 6, 24, 54.9, 2022, 9),
]

CIDADES = [
    # cidade, UF, peso
    ("Belo Horizonte", "MG", 22),
    ("Contagem", "MG", 7),
    ("Betim", "MG", 4),
    ("Uberlândia", "MG", 6),
    ("Juiz de Fora", "MG", 5),
    ("São Paulo", "SP", 18),
    ("Campinas", "SP", 7),
    ("Rio de Janeiro", "RJ", 9),
    ("Vitória", "ES", 4),
    ("Goiânia", "GO", 5),
    ("Brasília", "DF", 6),
    ("Salvador", "BA", 3),
]

NOMES = ["Ana", "Carlos", "Mariana", "João", "Fernanda", "Rafael", "Juliana", "Lucas",
         "Patrícia", "Bruno", "Camila", "Felipe", "Aline", "Rodrigo", "Letícia", "Thiago",
         "Renata", "Diego", "Beatriz", "Gustavo", "Larissa", "Marcelo", "Vanessa", "André",
         "Cristina", "Eduardo", "Luciana", "Paulo", "Sônia", "Henrique", "Débora", "Márcio",
         "Tatiane", "Leandro", "Priscila", "Vinícius", "Carolina", "Sérgio", "Elaine", "Fábio",
         "Natália", "Ricardo", "Simone", "Alexandre", "Bianca", "Walter", "Isabela", "Otávio"]
SOBRENOMES = ["Silva", "Souza", "Oliveira", "Santos", "Pereira", "Lima", "Costa", "Ferreira",
              "Rodrigues", "Almeida", "Nascimento", "Carvalho", "Araújo", "Ribeiro", "Gomes",
              "Martins", "Barbosa", "Rocha", "Dias", "Moreira", "Cardoso", "Teixeira", "Moura",
              "Freitas", "Monteiro", "Mendes", "Nunes", "Pinto", "Campos", "Vieira", "Batista",
              "Fonseca", "Resende", "Machado", "Azevedo", "Coelho"]
RAMOS_PJ = ["Contabilidade", "Advocacia", "Clínica", "Escola", "Construtora", "Mercado",
            "Auto Peças", "Farmácia", "Transportes", "Consultoria", "Engenharia", "Odontologia",
            "Studio", "Imobiliária", "Distribuidora", "Restaurante", "Academia", "Papelaria",
            "Assessoria", "Representações", "Logística", "Agência"]

VENDEDORES = [
    (1, "Cláudia Menezes", "2021-03-08"),
    (2, "Ronaldo Teixeira", "2020-09-14"),
    (3, "Patrícia Lacerda", "2022-02-21"),
    (4, "Marcos Vilela", "2021-11-01"),
    (5, "Juliana Prado", "2023-01-16"),
    (6, "Eduardo Bastos", "2022-07-04"),
    (7, "Tânia Figueiredo", "2023-08-07"),
]

FORMAS_PAGTO = [("Cartão de Crédito", 44), ("PIX", 27), ("Boleto", 17), ("Cartão de Débito", 8), ("Faturado 30 dias", 4)]
CANAIS = [("Loja Online", 38), ("Loja Física", 31), ("Televendas", 17), ("Marketplace", 14)]

# --------------------------------------------------------------------------
# Utilidades
# --------------------------------------------------------------------------
def escolha(opcoes):
    """opcoes = [(valor, peso), ...] (ou com mais campos; peso sempre o último)."""
    total = sum(o[-1] for o in opcoes)
    r = random.uniform(0, total)
    acum = 0
    for o in opcoes:
        acum += o[-1]
        if r <= acum:
            return o
    return opcoes[-1]


def preco_no_ano(preco_2022, data):
    """Reajuste anual ~ 4 a 7% com pequenas oscilações, para refletir inflação."""
    anos = (data - date(2022, 1, 1)).days / 365.25
    fator = (1 + 0.052) ** anos
    return preco_2022 * fator


def arredonda_preco(valor):
    """Preços de varejo: termina em ,90 (abaixo de 100) ou em 9 (acima)."""
    if valor < 100:
        return round(math.floor(valor) + 0.90, 2)
    return float(int(valor / 10) * 10 + 9)


def peso_mes(mes):
    """Sazonalidade do comércio de informática/papelaria."""
    base = {1: 0.92, 2: 1.05, 3: 1.00, 4: 0.88, 5: 1.00, 6: 0.90,
            7: 0.95, 8: 0.97, 9: 0.96, 10: 1.03, 11: 1.45, 12: 1.30}
    return base[mes]


def dias_do_periodo():
    d = INICIO
    while d <= FIM:
        yield d
        d += timedelta(days=1)


# --------------------------------------------------------------------------
# Clientes
# --------------------------------------------------------------------------
def gerar_clientes(qtd=1450):
    clientes = []
    usados = set()
    for cid in range(1, qtd + 1):
        cidade, uf, _ = escolha(CIDADES)
        if random.random() < 0.22:
            tipo = "PJ"
            nome = f"{random.choice(SOBRENOMES)} {random.choice(RAMOS_PJ)}"
            if random.random() < 0.5:
                nome += random.choice([" Ltda", " ME", " & Filhos", " EPP"])
        else:
            tipo = "PF"
            nome = f"{random.choice(NOMES)} {random.choice(SOBRENOMES)} {random.choice(SOBRENOMES)}"
        while nome in usados:
            nome = nome + f" {random.choice(SOBRENOMES)}"
        usados.add(nome)

        # cadastros crescem ao longo do tempo (empresa em expansão)
        dias_total = (FIM - INICIO).days
        pos = random.random() ** 0.8  # leve concentração em datas mais recentes
        cadastro = INICIO + timedelta(days=int(pos * dias_total * 0.97))
        # ~ 12% já eram clientes antes de 2022
        if random.random() < 0.12:
            cadastro = date(2021, random.randint(1, 12), random.randint(1, 28))
        clientes.append({
            "cliente_id": cid, "nome": nome, "tipo": tipo, "cidade": cidade,
            "estado": uf, "data_cadastro": cadastro.isoformat(),
        })
    return clientes


# --------------------------------------------------------------------------
# Produtos
# --------------------------------------------------------------------------
def gerar_produtos():
    produtos = []
    for i, (nome, cat, custo, preco, ano, peso) in enumerate(PRODUTOS_BASE, start=1):
        produtos.append({
            "produto_id": i, "nome": nome, "categoria_id": cat,
            "custo_2022": custo, "preco_2022": preco, "ano_lancamento": ano, "peso": peso,
        })
    return produtos


# --------------------------------------------------------------------------
# Pedidos e itens
# --------------------------------------------------------------------------
def gerar_pedidos(clientes, produtos):
    # peso de atividade por cliente: poucos compram muito (Pareto)
    for c in clientes:
        c["atividade"] = random.paretovariate(1.6)
        if c["tipo"] == "PJ":
            c["atividade"] *= 2.2

    pedidos, itens = [], []
    pedido_id = 0
    item_id = 0

    # meta de pedidos por ano: empresa cresce ~ 14%, 11%, 9%
    base_ano = {2022: 2300, 2023: 2520, 2024: 2740, 2025: 2950}

    # quais produtos existem em cada data
    def disponiveis(d):
        return [p for p in produtos if p["ano_lancamento"] <= d.year]

    vend_ativos = lambda d: [v for v in VENDEDORES if date.fromisoformat(v[2]) <= d]

    # dias úteis têm mais pedidos; domingo quase zero
    def peso_dia(d):
        w = {0: 1.15, 1: 1.1, 2: 1.05, 3: 1.05, 4: 1.15, 5: 0.7, 6: 0.25}[d.weekday()]
        # Black Friday (última sexta de novembro) vira um pico forte
        if d.month == 11 and d.weekday() == 4 and d.day >= 23:
            w *= 3.4
        return w

    for ano in (2022, 2023, 2024, 2025):
        dias = [d for d in dias_do_periodo() if d.year == ano]
        pesos = [peso_mes(d.month) * peso_dia(d) for d in dias]
        soma = sum(pesos)
        qtd = int(base_ano[ano] * random.uniform(0.97, 1.03))
        escolhidos = random.choices(dias, weights=pesos, k=qtd)
        escolhidos.sort()

        for d in escolhidos:
            # cliente precisa estar cadastrado até a data do pedido
            candidatos = [c for c in clientes if c["data_cadastro"] <= d.isoformat()]
            if not candidatos:
                continue
            cliente = random.choices(candidatos, weights=[c["atividade"] for c in candidatos])[0]

            pedido_id += 1
            forma = escolha(FORMAS_PAGTO)[0]
            canal = escolha(CANAIS)[0]
            vend = random.choice(vend_ativos(d))[0]
            if canal in ("Loja Online", "Marketplace") and random.random() < 0.55:
                vend = None  # venda sem vendedor associado (e-commerce direto)

            r = random.random()
            if r < 0.035:
                status = "Cancelado"
            elif r < 0.05:
                status = "Devolvido"
            else:
                status = "Concluído"

            # quantidade de itens no pedido
            n_itens = random.choices([1, 2, 3, 4, 5, 6], weights=[44, 28, 15, 7, 4, 2])[0]
            if cliente["tipo"] == "PJ":
                n_itens = min(7, n_itens + random.choice([0, 0, 1, 2]))

            pool = disponiveis(d)
            escolhidos_prod = random.choices(pool, weights=[p["peso"] for p in pool], k=n_itens)
            vistos = set()
            for p in escolhidos_prod:
                if p["produto_id"] in vistos:
                    continue
                vistos.add(p["produto_id"])

                preco = arredonda_preco(preco_no_ano(p["preco_2022"], d))
                # promoções pontuais: Black Friday e fim de ano têm descontos maiores
                if d.month == 11:
                    desc_opcoes = [(0, 35), (5, 20), (10, 25), (15, 15), (20, 5)]
                elif d.month == 12:
                    desc_opcoes = [(0, 45), (5, 25), (10, 20), (15, 10)]
                else:
                    desc_opcoes = [(0, 68), (5, 17), (10, 12), (15, 3)]
                desconto = escolha(desc_opcoes)[0]
                if cliente["tipo"] == "PJ" and desconto < 10 and random.random() < 0.3:
                    desconto += 5

                # itens caros vendem 1 unidade quase sempre, baratos vendem mais
                if preco > 1500:
                    qtd_item = random.choices([1, 2, 3], weights=[90, 8, 2])[0]
                elif preco > 300:
                    qtd_item = random.choices([1, 2, 3, 4], weights=[75, 17, 6, 2])[0]
                elif preco > 60:
                    qtd_item = random.choices([1, 2, 3, 5, 10], weights=[55, 22, 12, 8, 3])[0]
                else:
                    qtd_item = random.choices([1, 2, 3, 5, 10, 20], weights=[38, 24, 14, 12, 8, 4])[0]
                if cliente["tipo"] == "PJ" and preco < 300:
                    qtd_item *= random.choice([1, 1, 2, 3])

                custo = round(p["custo_2022"] * (1.045 ** ((d - date(2022, 1, 1)).days / 365.25)), 2)
                item_id += 1
                itens.append({
                    "item_id": item_id, "pedido_id": pedido_id, "produto_id": p["produto_id"],
                    "quantidade": qtd_item, "preco_unitario": preco,
                    "custo_unitario": custo, "desconto_pct": desconto,
                })

            # estimativa de entrega
            prazo = random.choices([1, 2, 3, 4, 5, 7, 9], weights=[10, 20, 25, 20, 12, 8, 5])[0]
            if canal == "Loja Física":
                prazo = 0
            pedidos.append({
                "pedido_id": pedido_id, "cliente_id": cliente["cliente_id"],
                "vendedor_id": vend if vend else "",
                "data_pedido": d.isoformat(),
                "data_entrega": (d + timedelta(days=prazo)).isoformat() if status != "Cancelado" else "",
                "status": status, "forma_pagamento": forma, "canal_venda": canal,
            })
    return pedidos, itens


# --------------------------------------------------------------------------
# Saída
# --------------------------------------------------------------------------
def salvar_csv(nome, linhas, colunas):
    caminho = RAIZ / "dados" / f"{nome}.csv"
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=colunas)
        w.writeheader()
        for l in linhas:
            w.writerow({c: l[c] for c in colunas})


def sql_valor(v):
    if v == "" or v is None:
        return "NULL"
    if isinstance(v, (int, float)):
        return repr(v)
    return "'" + str(v).replace("'", "''") + "'"


def escrever_inserts(f, tabela, linhas, colunas, lote=500):
    for i in range(0, len(linhas), lote):
        bloco = linhas[i:i + lote]
        f.write(f"INSERT INTO {tabela} ({', '.join(colunas)}) VALUES\n")
        vals = [", ".join(sql_valor(l[c]) for c in colunas) for l in bloco]
        f.write(",\n".join(f"  ({v})" for v in vals))
        f.write(";\n\n")


def main():
    clientes = gerar_clientes()
    produtos = gerar_produtos()
    pedidos, itens = gerar_pedidos(clientes, produtos)

    # tabelas dimensionais
    cats = [{"categoria_id": a, "nome": b} for a, b in CATEGORIAS]
    vends = [{"vendedor_id": a, "nome": b, "data_admissao": c} for a, b, c in VENDEDORES]
    prods_out = [{
        "produto_id": p["produto_id"], "nome": p["nome"], "categoria_id": p["categoria_id"],
        "preco_custo": p["custo_2022"], "preco_tabela": p["preco_2022"],
    } for p in produtos]

    cols_cli = ["cliente_id", "nome", "tipo", "cidade", "estado", "data_cadastro"]
    cols_ped = ["pedido_id", "cliente_id", "vendedor_id", "data_pedido", "data_entrega",
                "status", "forma_pagamento", "canal_venda"]
    cols_item = ["item_id", "pedido_id", "produto_id", "quantidade", "preco_unitario",
                 "custo_unitario", "desconto_pct"]

    (RAIZ / "dados").mkdir(exist_ok=True)
    salvar_csv("categorias", cats, ["categoria_id", "nome"])
    salvar_csv("vendedores", vends, ["vendedor_id", "nome", "data_admissao"])
    salvar_csv("produtos", prods_out, ["produto_id", "nome", "categoria_id", "preco_custo", "preco_tabela"])
    salvar_csv("clientes", clientes, cols_cli)
    salvar_csv("pedidos", pedidos, cols_ped)
    salvar_csv("itens_pedido", itens, cols_item)

    with open(RAIZ / "sql" / "02_carga_dados.sql", "w", encoding="utf-8") as f:
        f.write("-- Carga de dados fictícios da Comercial Horizonte (2022-2025)\n")
        f.write("-- Gerado por python/gerar_dados.py (semente fixa)\n\n")
        f.write("USE comercial_horizonte;\n\n")
        f.write("SET FOREIGN_KEY_CHECKS = 0;\n\n")
        escrever_inserts(f, "categorias", cats, ["categoria_id", "nome"])
        escrever_inserts(f, "vendedores", vends, ["vendedor_id", "nome", "data_admissao"])
        escrever_inserts(f, "produtos", prods_out, ["produto_id", "nome", "categoria_id", "preco_custo", "preco_tabela"])
        escrever_inserts(f, "clientes", clientes, cols_cli)
        escrever_inserts(f, "pedidos", pedidos, cols_ped)
        escrever_inserts(f, "itens_pedido", itens, cols_item)
        f.write("SET FOREIGN_KEY_CHECKS = 1;\n")

    print(f"clientes: {len(clientes)}  produtos: {len(produtos)}  "
          f"pedidos: {len(pedidos)}  itens: {len(itens)}")


if __name__ == "__main__":
    main()
