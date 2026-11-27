# Painel no Power BI

Este roteiro descreve como montar o painel a partir do banco MySQL. Depois de
montar, salve o arquivo como `powerbi/Comercial_Horizonte.pbix` e exporte as
telas em PDF ou PNG para a pasta `imagens/` (o GitHub mostra imagens direto no README).

## 1. Conexão

1. Power BI Desktop > Obter dados > **Banco de dados MySQL**.
   Servidor `localhost`, banco `comercial_horizonte`.
   (É preciso ter o MySQL Connector/NET instalado.)
2. Importe estas tabelas, nesta ordem: `clientes`, `produtos`, `categorias`,
   `vendedores`, `pedidos`, `itens_pedido`.
3. Alternativa sem MySQL (a que usei): Obter dados > Texto/CSV e escolher os arquivos da
   pasta **`dados_powerbi/`**. Esses CSVs usam vírgula decimal e `;` como separador, que é o
   formato que o Power BI em português lê direito. Os CSVs da pasta `dados/` usam ponto decimal
   (`39.9`) e, no Power BI em português, o ponto é lido como separador de milhar: `39.9` vira
   `399` e a receita total sai 10 vezes maior (R$ 86 mi em vez de R$ 8,6 mi).
   Conferência: a Receita Líquida total deve ser R$ 8.625.390,17.

## 2. Power Query (Transformar dados)

- `pedidos`: tipo de `data_pedido` e `data_entrega` = Data.
- `itens_pedido`: `preco_unitario`, `custo_unitario` e `desconto_pct` = Número decimal fixo.
- `clientes`: `data_cadastro` = Data.
- Em `pedidos`, mantenha todos os status. O filtro de "Concluído" é feito nas
  medidas (assim dá para calcular a taxa de cancelamento).

## 3. Modelo de dados

Relacionamentos (todos um-para-muitos, filtro em um sentido, da dimensão para o fato):

| De (1) | Para (N) |
|---|---|
| `clientes[cliente_id]` | `pedidos[cliente_id]` |
| `vendedores[vendedor_id]` | `pedidos[vendedor_id]` |
| `pedidos[pedido_id]` | `itens_pedido[pedido_id]` |
| `produtos[produto_id]` | `itens_pedido[produto_id]` |
| `categorias[categoria_id]` | `produtos[categoria_id]` |
| `Calendario[Data]` | `pedidos[data_pedido]` |

Crie a tabela **Calendario** (Modelagem > Nova tabela):

```dax
Calendario =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2022, 1, 1 ), DATE ( 2025, 12, 31 ) ),
    "Ano", YEAR ( [Date] ),
    "MesNum", MONTH ( [Date] ),
    "Mes", FORMAT ( [Date], "mmm" ),
    "AnoMes", FORMAT ( [Date], "yyyy-mm" ),
    "Trimestre", "T" & QUARTER ( [Date] )
)
```

Renomeie a coluna `[Date]` para `Data`, marque a tabela como tabela de datas e
ordene `Mes` por `MesNum`.

## 4. Medidas DAX

Crie uma tabela vazia chamada `_Medidas` para guardar tudo no mesmo lugar.

```dax
Receita Líquida =
CALCULATE (
    SUMX (
        itens_pedido,
        itens_pedido[quantidade] * itens_pedido[preco_unitario]
            * ( 1 - itens_pedido[desconto_pct] / 100 )
    ),
    pedidos[status] = "Concluído"
)

Custo Total =
CALCULATE (
    SUMX ( itens_pedido, itens_pedido[quantidade] * itens_pedido[custo_unitario] ),
    pedidos[status] = "Concluído"
)

Lucro Bruto = [Receita Líquida] - [Custo Total]

Margem % = DIVIDE ( [Lucro Bruto], [Receita Líquida] )

Pedidos =
CALCULATE ( DISTINCTCOUNT ( pedidos[pedido_id] ), pedidos[status] = "Concluído" )

Unidades Vendidas =
CALCULATE ( SUM ( itens_pedido[quantidade] ), pedidos[status] = "Concluído" )

Ticket Médio = DIVIDE ( [Receita Líquida], [Pedidos] )

Receita Ano Anterior =
CALCULATE ( [Receita Líquida], SAMEPERIODLASTYEAR ( Calendario[Data] ) )

Variação vs Ano Anterior % =
DIVIDE ( [Receita Líquida] - [Receita Ano Anterior], [Receita Ano Anterior] )

Receita Acumulada no Ano =
CALCULATE ( [Receita Líquida], DATESYTD ( Calendario[Data] ) )

Taxa de Cancelamento =
DIVIDE (
    CALCULATE ( COUNTROWS ( pedidos ), pedidos[status] = "Cancelado" ),
    COUNTROWS ( pedidos )
)

Clientes Ativos =
CALCULATE ( DISTINCTCOUNT ( pedidos[cliente_id] ), pedidos[status] = "Concluído" )

% da Receita Total =
DIVIDE ( [Receita Líquida], CALCULATE ( [Receita Líquida], ALL ( produtos ) ) )
```

Formatos: receita, custo e lucro em moeda (R$ #.##0); margem, variação e taxa em
porcentagem com 1 casa decimal.

## 5. Páginas do relatório

O painel final tem as 3 primeiras páginas abaixo. A página 4 (Operação) é opcional.

**Página 1: Visão geral**
- Cartões no topo: Receita Líquida, Lucro Bruto, Margem %, Pedidos, Ticket Médio.
  Em cada um, use o campo "Variação vs Ano Anterior %" como valor de referência.
- Gráfico de colunas: receita por ano (rótulos de dados ligados).
- Gráfico de linhas: receita por mês, com `Ano` na legenda (linha reta, sem suavizar).
  É esse gráfico que mostra a sazonalidade de novembro e dezembro.
- Segmentadores: Ano, Estado, Canal de venda.

**Página 2: Produtos**
- Barras horizontais: receita por categoria, com rótulo e `% da Receita Total`.
- Top 10 produtos por receita (filtro "N superior" no visual).
- Matriz: categoria x ano com `Receita Líquida` e `Margem %`.
- Dispersão: `Margem %` (eixo Y) x `Unidades Vendidas` (eixo X), um ponto por produto.

**Página 3: Clientes e vendedores**
- Barras: receita por cidade.
- Tabela de vendedores: pedidos, receita, ticket médio, ordenada por receita.
- Rosca com PF x PJ.
- Colunas empilhadas por canal de venda.

**Página 4: Operação**
- Taxa de cancelamento por ano (linha).
- Pedidos por forma de pagamento.
- Prazo médio de entrega por canal (crie a medida
  `Prazo Médio = AVERAGEX ( pedidos, DATEDIFF ( pedidos[data_pedido], pedidos[data_entrega], DAY ) )`).

## 6. Acabamento

- Alinhe tudo em grade e deixe os visuais do mesmo tamanho nas linhas.
- Títulos que dizem a conclusão: "Novembro e dezembro concentram 22% da receita"
  em vez de "Receita por mês".
- Ordene as categorias do maior para o menor em todos os gráficos de barras.
- Eixos com valores legíveis (R$ mil / R$ mi) e rótulos de dados nos gráficos de barras.
- Teste os segmentadores: nenhum visual pode ficar em branco ou com número estranho.
