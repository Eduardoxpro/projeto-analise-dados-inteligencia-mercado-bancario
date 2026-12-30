-- =============================================================================
-- Projeto 1: Inteligência de Mercado no Setor Bancário Brasileiro
-- Arquivo: sql/02_analytical_views.sql
-- Banco: PostgreSQL (Supabase) — Views Analíticas de Negócio
-- =============================================================================

-- -----------------------------------------------------------------------------
-- VIEW 1: public.vw_saldo_agencias_5a
-- Pergunta de negócio:
--   Como evoluíram as aberturas, os fechamentos e o saldo líquido de agências
--   bancárias tradicionais (CNAEs 6421200 e 6422100) nos últimos 5 anos,
--   segmentados por porte populacional do município?
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW public.vw_saldo_agencias_5a AS
WITH bancos_tradicionais AS (
    SELECT
        e.id_municipio::TEXT AS id_municipio,
        m.populacao,
        CASE
            WHEN m.populacao < 20000 THEN '1. Pequeno (< 20 mil)'
            WHEN m.populacao >= 20000 AND m.populacao <= 100000 THEN '2. Médio (20 mil a 100 mil)'
            WHEN m.populacao >= 100001 AND m.populacao <= 500000 THEN '3. Grande (100 mil a 500 mil)'
            ELSE '4. Metrópole (> 500 mil)'
        END AS porte_municipio,
        UPPER(TRIM(e.situacao_cadastral::TEXT)) AS situacao,
        e.data_inicio_atividade,
        e.data_situacao_cadastral
    FROM public.fato_empresas_cnae e
    JOIN public.dim_municipios m
        ON e.id_municipio::TEXT = m.id_municipio::TEXT
    WHERE TRIM(e.cnae_fiscal_principal::TEXT) IN ('6421200', '6422100')
)
SELECT
    porte_municipio,
    COUNT(*) FILTER (
        WHERE data_inicio_atividade >= (CURRENT_DATE - INTERVAL '5 years')
    ) AS aberturas_5a,
    COUNT(*) FILTER (
        WHERE situacao IN ('BAIXADA', '8', '08')
          AND data_situacao_cadastral >= (CURRENT_DATE - INTERVAL '5 years')
    ) AS fechamentos_5a,
    COUNT(*) FILTER (
        WHERE data_inicio_atividade >= (CURRENT_DATE - INTERVAL '5 years')
    ) - COUNT(*) FILTER (
        WHERE situacao IN ('BAIXADA', '8', '08')
          AND data_situacao_cadastral >= (CURRENT_DATE - INTERVAL '5 years')
    ) AS saldo_liquido_5a
FROM bancos_tradicionais
GROUP BY porte_municipio
ORDER BY porte_municipio;


-- -----------------------------------------------------------------------------
-- VIEW 2: public.vw_oceano_azul_bancario
-- Pergunta de negócio:
--   Quais são os 20 municípios brasileiros (>= 20 mil hab.) com maior potencial
--   de expansão ("Oceano Azul"), combinando alto PIB per capita (>= P75),
--   geração positiva de empregos formais (CAGED) e baixa densidade bancária
--   ativa (<= P25)?
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW public.vw_oceano_azul_bancario AS
WITH caged_recente AS (
    SELECT
        id_municipio::TEXT AS id_municipio,
        SUM(saldo_movimentacao) AS saldo_empregos_12m
    FROM public.fato_caged_municipal
    GROUP BY id_municipio::TEXT
),
presenca_ativa AS (
    SELECT
        id_municipio::TEXT AS id_municipio,
        COUNT(*) AS total_unidades_ativas
    FROM public.fato_empresas_cnae
    WHERE UPPER(TRIM(situacao_cadastral::TEXT)) IN ('ATIVA', '2', '02')
      AND TRIM(cnae_fiscal_principal::TEXT) IN (
          '6421200', '6422100',
          '6424701', '6424702', '6424703', '6424704'
      )
    GROUP BY id_municipio::TEXT
),
base_indicadores AS (
    SELECT
        m.id_municipio::TEXT AS id_municipio,
        m.nome_municipio,
        m.sigla_uf,
        m.populacao,
        m.pib_per_capita,
        COALESCE(c.saldo_empregos_12m, 0) AS saldo_empregos_12m,
        COALESCE(p.total_unidades_ativas, 0) AS unidades_ativas,
        ROUND(
            (COALESCE(p.total_unidades_ativas, 0)::NUMERIC / NULLIF(m.populacao, 0)::NUMERIC) * 10000,
            2
        ) AS unidades_por_10k_hab
    FROM public.dim_municipios m
    LEFT JOIN caged_recente c
        ON m.id_municipio::TEXT = c.id_municipio
    LEFT JOIN presenca_ativa p
        ON m.id_municipio::TEXT = p.id_municipio
    WHERE m.populacao >= 20000
      AND m.pib_per_capita IS NOT NULL
),
percentis AS (
    SELECT
        id_municipio,
        nome_municipio,
        sigla_uf,
        populacao,
        pib_per_capita,
        saldo_empregos_12m,
        unidades_ativas,
        unidades_por_10k_hab,
        PERCENT_RANK() OVER (ORDER BY pib_per_capita) AS pct_pib,
        PERCENT_RANK() OVER (ORDER BY unidades_por_10k_hab) AS pct_densidade
    FROM base_indicadores
)
SELECT
    nome_municipio,
    sigla_uf,
    populacao,
    pib_per_capita,
    saldo_empregos_12m,
    unidades_ativas,
    unidades_por_10k_hab
FROM percentis
WHERE pct_pib >= 0.75
  AND saldo_empregos_12m > 0
  AND pct_densidade <= 0.25
ORDER BY pib_per_capita DESC, saldo_empregos_12m DESC
LIMIT 20;


-- -----------------------------------------------------------------------------
-- VIEW 3: public.vw_substituicao_bancaria
-- Pergunta de negócio:
--   Nos 30 municípios com maior fechamento de agências tradicionais nos últimos
--   5 anos, em que medida correspondentes bancários (6619302) e cooperativas de
--   crédito (6424701–6424704) estão substituindo a rede física tradicional?
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW public.vw_substituicao_bancaria AS
WITH movimentacao_5a AS (
    SELECT
        id_municipio::TEXT AS id_municipio,
        COUNT(*) FILTER (
            WHERE TRIM(cnae_fiscal_principal::TEXT) IN ('6421200', '6422100')
              AND UPPER(TRIM(situacao_cadastral::TEXT)) IN ('BAIXADA', '8', '08')
              AND data_situacao_cadastral >= (CURRENT_DATE - INTERVAL '5 years')
        ) AS bancos_fechados,
        COUNT(*) FILTER (
            WHERE TRIM(cnae_fiscal_principal::TEXT) = '6619302'
              AND data_inicio_atividade >= (CURRENT_DATE - INTERVAL '5 years')
        ) AS novos_correspondentes,
        COUNT(*) FILTER (
            WHERE TRIM(cnae_fiscal_principal::TEXT) IN ('6424701', '6424702', '6424703', '6424704')
              AND data_inicio_atividade >= (CURRENT_DATE - INTERVAL '5 years')
        ) AS novas_cooperativas
    FROM public.fato_empresas_cnae
    GROUP BY id_municipio::TEXT
)
SELECT
    m.nome_municipio,
    m.sigla_uf,
    m.populacao,
    mov.bancos_fechados,
    mov.novos_correspondentes,
    mov.novas_cooperativas,
    ROUND(
        (mov.novos_correspondentes + mov.novas_cooperativas)::NUMERIC
        / NULLIF(mov.bancos_fechados, 0)::NUMERIC,
        2
    ) AS taxa_substituicao
FROM movimentacao_5a mov
JOIN public.dim_municipios m
    ON mov.id_municipio = m.id_municipio::TEXT
WHERE mov.bancos_fechados > 0
ORDER BY mov.bancos_fechados DESC, taxa_substituicao DESC
LIMIT 30;
