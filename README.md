# Comercial Horizonte: análise de vendas 2022-2025

Projeto de portfólio em que modelei um banco de dados de uma distribuidora
fictícia de informática, escritório e papelaria, consultei com SQL, analisei com
Python e montei um painel no Power BI.

> Os dados são **fictícios**. Foram gerados por um script (`python/gerar_dados.py`)
> com sazonalidade, reajuste de preços ao longo dos anos, descontos, cancelamentos
> e clientes novos entrando ao longo do tempo, para parecer com uma operação real.
> A empresa e as pessoas não existem.

## O que tem na base

| Tabela | Linhas | Conteúdo |
|---|---|---|
| `clientes` | 1.450 | pessoas físicas e jurídicas de 12 cidades (MG, SP, RJ, ES, GO, DF, BA) |
| `produtos` | 54 | 6 categorias, de cabo USB (R$ 24,90) a notebook (R$ 4.000+) |
| `vendedores` | 7 | admitidos em datas diferentes |
| `pedidos` | 10.444 | janeiro de 2022 a dezembro de 2025, com status, canal e forma de pagamento |
| `itens_pedido` | 23.122 | preço e custo do dia da venda, quantidade e desconto |

Pontos que tentei deixar parecidos com a realidade:
- Preço de tabela reajustado todo ano (cerca de 5%), e o preço do item fica gravado na venda.
- Produtos lançados em 2023 só aparecem a partir daquele ano.
- Clientes só compram depois da data de cadastro.
- Novembro (Black Friday) e dezembro vendem mais; domingo vende pouco.
- Pedidos do e-commerce podem não ter vendedor; pedidos cancelados não têm data de entrega.

## Estrutura do repositório

```
sql/            schema, carga dos dados, views e 13 consultas de análise (MySQL 8)
dados/          CSVs das tabelas (formato internacional) e resumos gerados pelo Python
dados_powerbi/  os mesmos CSVs em formato brasileiro (vírgula decimal, separador ;)
python/         gerar_dados.py e analise_vendas.py
powerbi/        painel (.pbix e PDF), medidas DAX e roteiro de montagem
imagens/        gráficos do Python e imagens do painel (imagens/powerbi)
```

## Como reproduzir

**Banco de dados (MySQL 8)**
```sql
SOURCE sql/01_schema.sql;
SOURCE sql/02_carga_dados.sql;
SOURCE sql/03_views.sql;
SOURCE sql/04_consultas_analise.sql;
```

**Python**
```bash
pip install -r requirements.txt
python python/gerar_dados.py      # opcional: recria os CSVs e o SQL de carga
python python/analise_vendas.py   # indicadores e gráficos
```

**Power BI**: abra o `powerbi/Comercial_Horizonte.pbix`. Para refazer o painel do zero,
siga o `powerbi/ROTEIRO_POWER_BI.md` e importe os CSVs da pasta `dados_powerbi/`
(eles já estão no formato que o Power BI em português lê sem conversão).

## O que os dados mostram

Considerando só pedidos concluídos:

| Ano | Pedidos | Receita | Ticket médio | Margem bruta |
|---|---|---|---|---|
| 2022 | 2.232 | R$ 1,54 mi | R$ 692 | 42,2% |
| 2023 | 2.367 | R$ 2,07 mi | R$ 876 | 40,1% |
| 2024 | 2.603 | R$ 2,38 mi | R$ 913 | 40,7% |
| 2025 | 2.738 | R$ 2,63 mi | R$ 961 | 40,6% |

1. **A receita cresceu todos os anos**, mas o salto de 2023 (+34%) veio mais do
   ticket médio (linha nova de notebooks e monitores) do que do número de pedidos
   (+6%). Em 2024 e 2025 o crescimento desacelerou para 14,5% e 10,8%.
2. **Informática é 40% da receita, mas tem a menor margem** (29%). Periféricos e
   Redes e Cabos vendem menos, porém com margem acima de 50%.
3. **Novembro e dezembro somam 22% da receita do ano.** O pico de novembro de 2025
   foi o maior da série.
4. **Desconto reduz a margem de forma clara**: itens sem desconto têm cerca de 43%
   de margem; com 20% de desconto cai para perto de 26%.
5. **A receita é concentrada**: cerca de 29% dos clientes respondem por 80% do faturamento.
6. Cancelamentos ficam entre 3% e 4% dos pedidos e devoluções entre 1% e 2% em todos os anos.

![Receita anual](imagens/01_receita_anual.png)
![Sazonalidade](imagens/02_sazonalidade_mensal.png)
![Categorias](imagens/03_receita_por_categoria.png)

## Painel no Power BI

O painel tem três páginas, ligadas ao mesmo modelo de dados (tabelas de fatos e
dimensões, tabela de calendário e medidas em DAX). O filtro de ano é sincronizado
entre as páginas. Versão em PDF: [`powerbi/Comercial_Horizonte.pdf`](powerbi/Comercial_Horizonte.pdf).

**Visão geral**: indicadores principais, receita por ano e sazonalidade mensal.
![Visão geral](imagens/powerbi/01_visao_geral.png)

**Produtos**: receita por categoria, os 10 produtos que mais faturam e margem por categoria e ano.
![Produtos](imagens/powerbi/02_produtos.png)

**Clientes e vendedores**: receita por cidade, canal de venda, tipo de cliente e desempenho dos vendedores
(a tabela de vendedores exclui as vendas diretas do e-commerce, que não têm vendedor).
![Clientes e vendedores](imagens/powerbi/03_clientes_vendedores.png)

Medidas principais: Receita Líquida, Custo Total, Lucro Bruto, Margem %, Pedidos,
Ticket Médio, Receita Ano Anterior e Variação vs Ano Anterior (código em `powerbi/ROTEIRO_POWER_BI.md`).

## Ferramentas

MySQL 8 · Python 3 (pandas, matplotlib) · Power BI Desktop (DAX, Power Query)

## Limitações e próximos passos

- Como os dados são simulados, as conclusões não valem para nenhuma empresa real.
  O objetivo é mostrar o processo: modelagem, SQL, análise e visualização.
- Ideias para evoluir: previsão de vendas por mês, segmentação de clientes (RFM)
  e análise de recompra.
