-- =====================================================================
-- Consultas de análise | Comercial Horizonte (2022-2025)
-- Todas usam a view vw_vendas (ver 03_views.sql) e consideram apenas
-- pedidos com status 'Concluído', salvo quando indicado.
-- =====================================================================
USE comercial_horizonte;


-- 1) Receita, pedidos e ticket médio por ano ---------------------------
SELECT
    ano,
    COUNT(DISTINCT pedido_id)                            AS pedidos,
    SUM(quantidade)                                      AS unidades,
    ROUND(SUM(receita), 2)                               AS receita,
    ROUND(SUM(receita) / COUNT(DISTINCT pedido_id), 2)   AS ticket_medio,
    ROUND(100 * SUM(receita - custo_total) / SUM(receita), 1) AS margem_pct
FROM vw_vendas
WHERE status = 'Concluído'
GROUP BY ano
ORDER BY ano;


-- 2) Crescimento da receita em relação ao ano anterior -----------------
WITH anual AS (
    SELECT ano, SUM(receita) AS receita
    FROM vw_vendas
    WHERE status = 'Concluído'
    GROUP BY ano
)
SELECT
    ano,
    ROUND(receita, 2) AS receita,
    ROUND(100 * (receita - LAG(receita) OVER (ORDER BY ano))
              / LAG(receita) OVER (ORDER BY ano), 1) AS crescimento_pct
FROM anual
ORDER BY ano;


-- 3) Receita por categoria e participação no total ---------------------
SELECT
    categoria,
    ROUND(SUM(receita), 2) AS receita,
    ROUND(100 * SUM(receita) / SUM(SUM(receita)) OVER (), 1) AS participacao_pct,
    ROUND(100 * SUM(receita - custo_total) / SUM(receita), 1) AS margem_pct
FROM vw_vendas
WHERE status = 'Concluído'
GROUP BY categoria
ORDER BY receita DESC;


-- 4) Os 10 produtos que mais faturaram em 2025 -------------------------
SELECT
    produto,
    categoria,
    SUM(quantidade)        AS unidades,
    ROUND(SUM(receita), 2) AS receita
FROM vw_vendas
WHERE status = 'Concluído' AND ano = 2025
GROUP BY produto, categoria
ORDER BY receita DESC
LIMIT 10;


-- 5) Sazonalidade: receita média por mês do ano ------------------------
SELECT
    mes,
    ROUND(AVG(receita_mes), 2) AS receita_media
FROM (
    SELECT ano, mes, SUM(receita) AS receita_mes
    FROM vw_vendas
    WHERE status = 'Concluído'
    GROUP BY ano, mes
) m
GROUP BY mes
ORDER BY mes;


-- 6) Receita por cidade, com ranking dentro de cada estado -------------
SELECT
    estado,
    cidade,
    ROUND(SUM(receita), 2) AS receita,
    RANK() OVER (PARTITION BY estado ORDER BY SUM(receita) DESC) AS posicao_no_estado
FROM vw_vendas
WHERE status = 'Concluído'
GROUP BY estado, cidade
ORDER BY estado, posicao_no_estado;


-- 7) Desempenho dos vendedores (vendas sem vendedor ficam de fora) ----
SELECT
    vendedor,
    COUNT(DISTINCT pedido_id)                          AS pedidos,
    ROUND(SUM(receita), 2)                             AS receita,
    ROUND(SUM(receita) / COUNT(DISTINCT pedido_id), 2) AS ticket_medio
FROM vw_vendas
WHERE status = 'Concluído' AND vendedor IS NOT NULL
GROUP BY vendedor
ORDER BY receita DESC;


-- 8) Canal de venda e forma de pagamento -------------------------------
SELECT
    canal_venda,
    COUNT(DISTINCT pedido_id)                          AS pedidos,
    ROUND(SUM(receita), 2)                             AS receita,
    ROUND(SUM(receita) / COUNT(DISTINCT pedido_id), 2) AS ticket_medio
FROM vw_vendas
WHERE status = 'Concluído'
GROUP BY canal_venda
ORDER BY receita DESC;


-- 9) Taxa de cancelamento e devolução por ano (usa todos os pedidos) ---
SELECT
    YEAR(data_pedido) AS ano,
    COUNT(*)          AS pedidos,
    ROUND(100 * SUM(status = 'Cancelado') / COUNT(*), 1) AS cancelados_pct,
    ROUND(100 * SUM(status = 'Devolvido') / COUNT(*), 1) AS devolvidos_pct
FROM pedidos
GROUP BY YEAR(data_pedido)
ORDER BY ano;


-- 10) Curva ABC de clientes (A = até 80% da receita acumulada) --------
WITH por_cliente AS (
    SELECT cliente_id, cliente, SUM(receita) AS receita
    FROM vw_vendas
    WHERE status = 'Concluído'
    GROUP BY cliente_id, cliente
),
acumulado AS (
    SELECT
        cliente_id,
        cliente,
        receita,
        SUM(receita) OVER (ORDER BY receita DESC) / SUM(receita) OVER () AS pct_acum
    FROM por_cliente
)
SELECT
    CASE WHEN pct_acum <= 0.80 THEN 'A'
         WHEN pct_acum <= 0.95 THEN 'B'
         ELSE 'C' END                 AS classe,
    COUNT(*)                          AS clientes,
    ROUND(SUM(receita), 2)            AS receita
FROM acumulado
GROUP BY classe
ORDER BY classe;


-- 11) Clientes que compraram em 2024 e não voltaram em 2025 -----------
SELECT
    c.cliente_id,
    c.nome,
    c.cidade,
    ROUND(SUM(v.receita), 2) AS receita_2024
FROM vw_vendas v
JOIN clientes c ON c.cliente_id = v.cliente_id
WHERE v.status = 'Concluído' AND v.ano = 2024
  AND NOT EXISTS (
        SELECT 1 FROM pedidos p
        WHERE p.cliente_id = c.cliente_id
          AND YEAR(p.data_pedido) = 2025
          AND p.status = 'Concluído')
GROUP BY c.cliente_id, c.nome, c.cidade
ORDER BY receita_2024 DESC
LIMIT 20;


-- 12) Impacto do desconto: faixa de desconto x margem ------------------
SELECT
    desconto_pct,
    COUNT(*)                                           AS itens,
    ROUND(SUM(receita), 2)                             AS receita,
    ROUND(100 * SUM(receita - custo_total) / SUM(receita), 1) AS margem_pct
FROM vw_vendas
WHERE status = 'Concluído'
GROUP BY desconto_pct
ORDER BY desconto_pct;


-- 13) Evolução do preço de um produto ao longo dos anos ---------------
SELECT
    ano,
    ROUND(AVG(preco_unitario), 2) AS preco_medio,
    SUM(quantidade)               AS unidades
FROM vw_vendas
WHERE produto = 'Monitor LED 24 pol Full HD IPS'
  AND status = 'Concluído'
GROUP BY ano
ORDER BY ano;
