-- =====================================================================
-- Comercial Horizonte | Banco de dados (MySQL 8)
-- Empresa fictícia: distribuidora de informática, escritório e papelaria
-- Ordem de execução: 01_schema.sql -> 02_carga_dados.sql -> 03_views.sql
-- =====================================================================

DROP DATABASE IF EXISTS comercial_horizonte;
CREATE DATABASE comercial_horizonte
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_0900_ai_ci;

USE comercial_horizonte;

CREATE TABLE categorias (
    categoria_id  INT          NOT NULL AUTO_INCREMENT,
    nome          VARCHAR(40)  NOT NULL,
    PRIMARY KEY (categoria_id),
    UNIQUE KEY uq_categoria_nome (nome)
);

CREATE TABLE produtos (
    produto_id    INT           NOT NULL AUTO_INCREMENT,
    nome          VARCHAR(80)   NOT NULL,
    categoria_id  INT           NOT NULL,
    preco_custo   DECIMAL(10,2) NOT NULL,
    preco_tabela  DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (produto_id),
    CONSTRAINT fk_produto_categoria FOREIGN KEY (categoria_id) REFERENCES categorias (categoria_id),
    CONSTRAINT ck_produto_preco CHECK (preco_tabela > 0 AND preco_custo > 0)
);

CREATE TABLE vendedores (
    vendedor_id    INT         NOT NULL AUTO_INCREMENT,
    nome           VARCHAR(60) NOT NULL,
    data_admissao  DATE        NOT NULL,
    PRIMARY KEY (vendedor_id)
);

CREATE TABLE clientes (
    cliente_id     INT         NOT NULL AUTO_INCREMENT,
    nome           VARCHAR(100) NOT NULL,
    tipo           ENUM('PF','PJ') NOT NULL,
    cidade         VARCHAR(50) NOT NULL,
    estado         CHAR(2)     NOT NULL,
    data_cadastro  DATE        NOT NULL,
    PRIMARY KEY (cliente_id),
    KEY idx_cliente_cidade (cidade)
);

CREATE TABLE pedidos (
    pedido_id        INT         NOT NULL AUTO_INCREMENT,
    cliente_id       INT         NOT NULL,
    vendedor_id      INT         NULL,   -- vendas diretas do e-commerce não têm vendedor
    data_pedido      DATE        NOT NULL,
    data_entrega     DATE        NULL,   -- pedido cancelado não tem entrega
    status           ENUM('Concluído','Cancelado','Devolvido') NOT NULL,
    forma_pagamento  VARCHAR(30) NOT NULL,
    canal_venda      VARCHAR(30) NOT NULL,
    PRIMARY KEY (pedido_id),
    KEY idx_pedido_data (data_pedido),
    KEY idx_pedido_cliente (cliente_id),
    CONSTRAINT fk_pedido_cliente  FOREIGN KEY (cliente_id)  REFERENCES clientes (cliente_id),
    CONSTRAINT fk_pedido_vendedor FOREIGN KEY (vendedor_id) REFERENCES vendedores (vendedor_id)
);

CREATE TABLE itens_pedido (
    item_id         INT           NOT NULL AUTO_INCREMENT,
    pedido_id       INT           NOT NULL,
    produto_id      INT           NOT NULL,
    quantidade      INT           NOT NULL,
    preco_unitario  DECIMAL(10,2) NOT NULL,  -- preço praticado na data da venda
    custo_unitario  DECIMAL(10,2) NOT NULL,  -- custo na data da venda
    desconto_pct    DECIMAL(5,2)  NOT NULL DEFAULT 0,
    PRIMARY KEY (item_id),
    KEY idx_item_pedido (pedido_id),
    KEY idx_item_produto (produto_id),
    CONSTRAINT fk_item_pedido  FOREIGN KEY (pedido_id)  REFERENCES pedidos (pedido_id),
    CONSTRAINT fk_item_produto FOREIGN KEY (produto_id) REFERENCES produtos (produto_id),
    CONSTRAINT ck_item_qtd CHECK (quantidade > 0)
);
