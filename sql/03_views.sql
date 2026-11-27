-- =====================================================================
-- Views usadas pelo Power BI e pelo Python
-- Regra de negócio: só pedidos com status 'Concluído' entram na receita.
-- =====================================================================
USE comercial_horizonte;

-- Uma linha por item vendido, já com valores calculados
CREATE OR REPLACE VIEW vw_vendas AS
SELECT
    i.item_id,
    p.pedido_id,
    p.data_pedido,
    YEAR(p.data_pedido)                                   AS ano,
    MONTH(p.data_pedido)                                  AS mes,
    p.status,
    p.canal_venda,
    p.forma_pagamento,
    c.cliente_id,
    c.nome                                                AS cliente,
    c.tipo                                                AS tipo_cliente,
    c.cidade,
    c.estado,
    v.nome                                                AS vendedor,
    pr.produto_id,
    pr.nome                                               AS produto,
    ca.nome                                               AS categoria,
    i.quantidade,
    i.preco_unitario,
    i.desconto_pct,
    ROUND(i.quantidade * i.preco_unitario * (1 - i.desconto_pct / 100), 2) AS receita,
    ROUND(i.quantidade * i.custo_unitario, 2)             AS custo_total,
    DATEDIFF(p.data_entrega, p.data_pedido)               AS dias_entrega
FROM itens_pedido i
JOIN pedidos    p  ON p.pedido_id    = i.pedido_id
JOIN clientes   c  ON c.cliente_id   = p.cliente_id
JOIN produtos   pr ON pr.produto_id  = i.produto_id
JOIN categorias ca ON ca.categoria_id = pr.categoria_id
LEFT JOIN vendedores v ON v.vendedor_id = p.vendedor_id;

-- Resumo mensal de receita e margem
CREATE OR REPLACE VIEW vw_resumo_mensal AS
SELECT
    ano,
    mes,
    COUNT(DISTINCT pedido_id)                  AS pedidos,
    SUM(quantidade)                            AS unidades,
    SUM(receita)                               AS receita,
    SUM(receita - custo_total)                 AS lucro_bruto,
    ROUND(SUM(receita) / COUNT(DISTINCT pedido_id), 2) AS ticket_medio
FROM vw_vendas
WHERE status = 'Concluído'
GROUP BY ano, mes;
