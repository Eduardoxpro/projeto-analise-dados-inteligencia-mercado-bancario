-- =============================================================================
-- Projeto 1: Inteligência de Mercado no Setor Bancário Brasileiro
-- Arquivo: sql/01_create_tables.sql
-- Banco: PostgreSQL (Supabase) — Modelagem Dimensional (Star Schema)
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1. Tabela Dimensão: Municípios (IBGE)
--    Contém os 5.571 municípios brasileiros com população e PIB per capita.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.dim_municipios (
    id_municipio    BIGINT PRIMARY KEY,
    nome_municipio  TEXT NOT NULL,
    sigla_uf        TEXT NOT NULL,
    regiao          TEXT NOT NULL,
    populacao       INTEGER,
    pib_per_capita  NUMERIC(12, 2)
);

-- -----------------------------------------------------------------------------
-- 2. Tabela Fato: Estabelecimentos Bancários e Afins (Receita Federal — CNPJ)
--    86.123 registros filtrados pelos 7 CNAEs bancários:
--      • Agências tradicionais: 6421200 (Bancos comerciais), 6422100 (Bancos múltiplos)
--      • Cooperativas de crédito: 6424701, 6424702, 6424703, 6424704
--      • Correspondentes bancários: 6619302
--    Códigos de situacao_cadastral (Receita Federal): 2 = Ativa | 8 = Baixada
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.fato_empresas_cnae (
    cnpj_basico              BIGINT NOT NULL,
    id_municipio             BIGINT NOT NULL REFERENCES public.dim_municipios (id_municipio),
    cnae_fiscal_principal    BIGINT NOT NULL,
    situacao_cadastral       BIGINT NOT NULL,
    data_inicio_atividade    DATE,
    data_situacao_cadastral  DATE
);

CREATE INDEX IF NOT EXISTS idx_fato_empresas_municipio
    ON public.fato_empresas_cnae (id_municipio);

CREATE INDEX IF NOT EXISTS idx_fato_empresas_cnae_situacao
    ON public.fato_empresas_cnae (cnae_fiscal_principal, situacao_cadastral);

-- -----------------------------------------------------------------------------
-- 3. Tabela Fato: Movimentação de Emprego Formal Municipal (Novo CAGED)
--    218.448 registros mensais por município (jan/2023 a abr/2026).
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.fato_caged_municipal (
    ano                 BIGINT NOT NULL,
    mes                 BIGINT NOT NULL,
    id_municipio        BIGINT NOT NULL REFERENCES public.dim_municipios (id_municipio),
    admissoes           BIGINT,
    demissoes           BIGINT,
    saldo_movimentacao  INTEGER,
    PRIMARY KEY (ano, mes, id_municipio)
);

CREATE INDEX IF NOT EXISTS idx_fato_caged_municipio
    ON public.fato_caged_municipal (id_municipio);

-- =============================================================================
-- 4. Saneamento de Qualidade de Dados (Data Quality)
--    Na extração do BigQuery (Base dos Dados), o PIB municipal já vem em Reais
--    (e não em R$ mil como nas tabelas SIDRA), gerando valores de pib_per_capita
--    multiplicados por 1.000 em todos os 5.570 municípios com PIB preenchido.
--    O UPDATE abaixo é idempotente e corrige a escala para Reais (R$).
-- =============================================================================
UPDATE public.dim_municipios
SET pib_per_capita = ROUND(pib_per_capita / 1000.0, 2)
WHERE pib_per_capita > 1000000;
