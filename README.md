# Inteligência de Mercado no Setor Bancário Brasileiro

Análise de inteligência de mercado e expansão regional no setor bancário brasileiro, cruzando **86.123 estabelecimentos** da Receita Federal (CNPJ), **5.571 municípios** do IBGE e **218.448 registros mensais** de emprego formal do Novo CAGED.

---

## Contexto de Negócio e Objetivo

### O Problema
Com o avanço da digitalização financeira (Pix, bancos digitais e redução de custos operacionais), os bancos tradicionais brasileiros passaram a encerrar milhares de agências físicas nos últimos anos. Apesar disso, a demanda por crédito, folha de pagamento, atendimento PJ e serviços financeiros locais continua crescendo em diversos polos econômicos do país — criando lacunas de atendimento e abrindo espaço para modelos alternativos, como **cooperativas de crédito** e **correspondentes bancários**.

### Objetivo do Projeto
Construir uma análise de **Inteligência de Mercado e Expansão Regional** capaz de orientar decisões estratégicas de instituições financeiras com base em dados públicos reais, respondendo a três frentes complementares:

1. **Diagnóstico de retração:** mapear em quais portes de municípios a rede bancária tradicional está encolhendo com mais intensidade.
2. **Prospecção de mercados "Oceano Azul":** identificar municípios brasileiros com alta geração de renda (PIB per capita) e dinamismo do mercado de trabalho (Novo CAGED), mas ainda com baixa densidade bancária ativa.
3. **Dinâmica competitiva e substituição de canais:** medir se correspondentes bancários e cooperativas de crédito estão ocupando o vácuo deixado pelo fechamento de agências tradicionais — e onde ainda existem déficits de cobertura.

### Para quem esta análise gera valor
- **Cooperativas de crédito (ex.: Sicoob, Sicredi, Cresol):** priorização de praças para abertura de novos pontos de atendimento e captura de carteira PJ/folha.
- **Bancos digitais e redes de correspondentes:** identificação de cidades subatendidas para expansão *asset-light* via parceiros locais.
- **Bancos tradicionais:** apoio à decisão de reestruturação de rede (fechamento vs. conversão em unidades leves de negócios/investimentos).

---

## Resumo Executivo

| Indicador-Chave | Resultado Real | Significado Estratégico |
| :--- | :---: | :--- |
| **Saldo líquido de agências tradicionais (5 anos)** | **-1.687 agências** *(622 aberturas vs. 2.309 fechamentos)* | Encolhimento generalizado em todos os portes de cidade; **3,71 fechamentos por abertura** no país. |
| **Desertificação em municípios pequenos (< 20 mil hab.)** | **47,5x mais fechamentos** *(10 aberturas vs. 475 fechamentos)* | Bancos tradicionais abandonam cidades pequenas, abrindo espaço direto para cooperativas e correspondentes. |
| **Potencial "Oceano Azul" (Top 20 municípios)** | **+97.185 empregos formais** *(densidade de 0,27 a 0,73 unid./10 mil hab.)* | 90% dos 20 municípios de alta renda e baixa oferta bancária concentram-se no **Sudeste (9)** e **Nordeste (9)**. |
| **Taxa agregada de substituição (Top 30 fechamentos)** | **2,71 novos pontos / agência** *(2.835 novos vs. 1.046 fechadas)* | **86,4%** da reposição vem de correspondentes bancários e **13,6%** de cooperativas; apenas **Belém (0,67x)** e **Diadema (0,64x)** ficaram em déficit. |

---

## Perguntas de Negócio

1. **Onde a rede física tradicional está encolhendo mais?** Como se comportaram aberturas, fechamentos e saldo líquido de agências bancárias tradicionais nos últimos 5 anos por porte de município?
2. **Onde estão os mercados "Oceano Azul" para expansão?** Quais municípios brasileiros (≥ 20 mil habitantes) combinam alto PIB per capita (percentil ≥ 75%), geração positiva de empregos formais (CAGED) e baixa densidade bancária ativa (percentil ≤ 25%)?
3. **Quem está ocupando o espaço deixado pelos bancos tradicionais?** Nas 30 cidades com mais fechamentos de agências, qual é a taxa de substituição e o mix entre correspondentes bancários e cooperativas de crédito?

---

## Arquitetura, Dados e Qualidade

![Arquitetura e Estrutura — Inteligência de Mercado Bancário](images/00_arquitetura_excalidraw.png)

### Fontes de Dados e Modelagem (Star Schema)
- **`dim_municipios` (IBGE — 5.571 linhas):** código IBGE, nome, UF, macrorregião, população e PIB per capita.
- **`fato_empresas_cnae` (Receita Federal / CNPJ — 86.123 linhas, 1939 a nov/2024):** filtrada pelos 7 CNAEs bancários:
  - *Bancos tradicionais:* `6421200` (Bancos comerciais — 4.095) e `6422100` (Bancos múltiplos — 44.949).
  - *Cooperativas de crédito:* `6424701` (458), `6424702` (182), `6424703` (11.363) e `6424704` (1.872).
  - *Correspondentes bancários:* `6619302` (23.204).
- **`fato_caged_municipal` (Novo CAGED — 218.448 linhas, jan/2023 a abr/2026):** admissões, demissões e saldo mensal de emprego formal por município.

### Destaque de Data Quality (Saneamento de Escala)
Durante a auditoria exploratória da view `vw_oceano_azul_bancario`, identificou-se que os valores de `pib_per_capita` oriundos da extração inicial estavam multiplicados por **1.000** em todos os 5.570 municípios com PIB preenchido (armadilha clássica ao combinar convenções do SIDRA/IBGE em *R\$ mil* com tabelas da Base dos Dados já expressas em *Reais*). A correção idempotente foi aplicada diretamente em `dim_municipios` (documentada em [`sql/01_create_tables.sql`](sql/01_create_tables.sql)), mantendo inalterados os percentis e o ranking da view e garantindo fidelidade monetária nos indicadores.

---

## Análises e Resultados

### 1. Encolhimento da Rede Bancária Tradicional por Porte de Município

![Encolhimento da Rede Bancária Tradicional por Porte de Município](images/01_saldo_agencias_5a.png)

| Porte do Município | Aberturas (5a) | Fechamentos (5a) | Saldo Líquido (5a) | Razão Fech./Abert. |
| :--- | :---: | :---: | :---: | :---: |
| **Pequeno (< 20 mil hab.)** | 10 | 475 | **-465** | **47,5x** |
| **Médio (20 mil a 100 mil)** | 88 | 180 | **-92** | 2,0x |
| **Grande (100 mil a 500 mil)** | 161 | 531 | **-370** | 3,3x |
| **Metrópole (> 500 mil hab.)** | 363 | 1.123 | **-760** | 3,1x |
| **Total Brasil** | **622** | **2.309** | **-1.687** | **3,7x** |

**Principais insights:**
- **Retração estrutural em todos os portes:** nenhuma faixa populacional apresentou saldo positivo nos últimos 5 anos.
- **Volume absoluto nas metrópoles vs. colapso relativo nas pequenas:** metrópoles respondem por **45,0%** do saldo negativo nacional (-760 agências), mas municípios pequenos sofrem **desertificação bancária aguda** — foram apenas 10 novas agências contra 475 fechamentos (**47,5 fechamentos para cada abertura**).
- **Cidades médias são a faixa mais resiliente:** apresentaram o menor déficit líquido (-92) e a menor razão fechamento/abertura (2,0x), indicando equilíbrio relativo entre custo operacional e demanda física.

---

### 2. Mapa "Oceano Azul" Bancário (Top 20 Municípios)

![Mapa Oceano Azul Bancário](images/02_oceano_azul_bancario.png)

Destaques estratégicos dentro do Top 20 (critérios: população ≥ 20 mil, PIB per capita ≥ P75, CAGED positivo e densidade bancária ≤ P25):

| Perfil do Polo | Município (UF) | População | PIB per Capita | Saldo CAGED | Unidades Ativas | Densidade (/10k hab.) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Royalties / Petróleo** | Saquarema (RJ) | 95.315 | R\$ 678.814 | +3.965 | 7 | 0,73 |
| **Royalties / Petróleo** | Maricá (RJ) | 212.470 | R\$ 631.110 | +4.366 | 11 | 0,52 |
| **Industrial / Metropolitano** | Duque de Caxias (RJ) | 866.225 | R\$ 80.889 | **+19.585** | 42 | **0,48** |
| **Polo Petroquímico** | Camaçari (BA) | 321.636 | R\$ 85.248 | **+10.099** | 18 | 0,56 |
| **Industrial / Portuário** | Cabo de Santo Agostinho (PE) | 218.049 | R\$ 72.908 | **+9.321** | 11 | **0,50** |
| **Mineração / Serviços** | Parauapebas (PA) | 305.771 | R\$ 86.408 | **+9.148** | 18 | 0,59 |
| **Logístico / Portuário (Pecém)** | São Gonçalo do Amarante (CE) | 58.191 | R\$ 118.719 | +1.274 | 2 | **0,34** |
| **Menor Densidade do Top 20** | Embu das Artes (SP) | 259.788 | R\$ 66.557 | +170 | 7 | **0,27** |

**Principais insights:**
- **Dois arquétipos distintos de oportunidade:**
  1. *Polos de petróleo/royalties* (**Saquarema/RJ, São Francisco do Conde/BA e Maricá/RJ**), com PIB per capita acima de **R\$ 630 mil** — altíssima liquidez fiscal e demanda por soluções de gestão patrimonial, PJ e setor público.
  2. *Polos industriais, portuários e metropolitanos de massa salarial crescente* (**Duque de Caxias/RJ, Camaçari/BA, Cabo de Santo Agostinho/PE e Parauapebas/PA**), que sozinhos geraram **+48.153 empregos formais** mantendo densidade abaixo de 0,60 unidade por 10 mil habitantes.
- **Lacunas extremas:** **Embu das Artes (0,27)** e **São Gonçalo do Amarante (0,34)** operam com cobertura bancária física muito abaixo do dinamismo econômico local.
- **Concentração geográfica:** **18 dos 20 municípios (90%)** estão no **Sudeste (9)** e no **Nordeste (9)**, com forte presença da Região Metropolitana do Rio de Janeiro (6 cidades) e da Região Metropolitana de Salvador (5 cidades).

---

### 3. Efeito Substituição: Correspondentes e Cooperativas vs. Agências Fechadas

![Efeito Substituição Bancária](images/03_substituicao_bancaria.png)

**Principais insights:**
- **A rede não desaparece — ela muda de formato:** nas 30 cidades com mais fechamentos, **1.046 agências tradicionais** encerraram atividades, mas **2.835 novos pontos** foram abertos (**2,71 novos pontos por agência fechada**).
- **Liderança do modelo asset-light:** **86,4%** (2.449) das novas unidades são **correspondentes bancários** e **13,6%** (386) são **cooperativas de crédito**.
- **Campeãs de aceleração:** **Cuiabá/MT (9,10x)**, **Fortaleza/CE (7,33x)**, **São Gonçalo/RJ (4,92x)**, **Manaus/AM (4,38x)** e **Brasília/DF (4,29x)** multiplicaram a capilaridade após o fechamento de agências. Em volume absoluto, **São Paulo/SP** liderou com 311 fechamentos frente a 930 novos pontos (2,99x).
- **Bolsões de força do cooperativismo:** em praças fora do eixo RJ-SP tradicional, cooperativas assumem papel central no mix de novas unidades — destaque para **Londrina/PR (52%)**, **Bauru/SP (43%)**, **Campo Grande/MS (34%)**, **Goiânia/GO (33%)**, **Salvador/BA (32%)**, **Vitória/ES (32%)** e **Belo Horizonte/MG (27%)**.
- **Apenas 2 déficits líquidos no Top 30:** **Belém/PA (0,67x — 18 fechadas vs. 12 novos)** e **Diadema/SP (0,64x — 11 fechadas vs. 7 novos)** são os únicos grandes mercados onde o modelo alternativo ainda não compensou a saída dos bancos tradicionais.

---

## Recomendações Estratégicas

1. **Para Cooperativas de Crédito (Expansão Física + Relacionamento):**
   - Priorizar polos de forte emprego formal e baixa densidade como **Duque de Caxias (RJ)**, **Camaçari (BA)**, **Cabo de Santo Agostinho (PE)** e **Parauapebas (PA)** para captura de folha de pagamento, crédito consignado e contas PJ.
   - Avaliar entrada tática em **Belém (PA)** e **Diadema (SP)**, únicos grandes centros do Top 30 ainda em déficit de substituição (< 1,0x), e em **municípios pequenos (< 20 mil hab.)**, onde os grandes bancos fecharam 47,5 agências para cada abertura.
2. **Para Bancos Digitais e Redes de Correspondentes Bancários:**
   - Replicar o modelo de capilaridade leve observado em **Cuiabá (9,10x)** e **Fortaleza (7,33x)** em praças subatendidas como **Embu das Artes (SP)** e **São Gonçalo do Amarante (CE)**.
   - Atuar via parceiros comerciais locais para absorver a demanda presencial residual (saques, boletos, crédito assistido) deixada pelo fechamento de agências tradicionais sem o custo fixo de agências próprias.
3. **Para Bancos Tradicionais (Otimização de Rede):**
   - Em vez de encerramento puro em praças de alta geração de renda/emprego, converter agências deficitárias em **unidades leves de consultoria (agências de negócios/investimentos)** nos polos de alta renda (**Maricá**, **Saquarema**, **Ipojuca**), mantendo presença de marca com menor CAPEX.

---

## Estrutura do Projeto

```text
Projeto 01/
├── images/
│   ├── 00_arquitetura_excalidraw.png   # Diagrama de arquitetura e estrutura do projeto
│   ├── 01_saldo_agencias_5a.png        # Gráfico 1 — Aberturas, fechamentos e saldo por porte
│   ├── 02_oceano_azul_bancario.png     # Gráfico 2 — Top 20 municípios "Oceano Azul"
│   └── 03_substituicao_bancaria.png    # Gráfico 3 — Taxa e mix de substituição (Top 30)
├── sql/
│   ├── 01_create_tables.sql            # DDL Star Schema + saneamento de Data Quality
│   └── 02_analytical_views.sql         # Views analíticas de negócio (PostgreSQL)
├── src/
│   └── gerar_graficos.py               # Pipeline Python (SQLAlchemy → Plotly/Kaleido)
├── .env.example                        # Modelo de configuração da DATABASE_URL
├── .gitignore                          # Proteção de .env, .venv/ e dados brutos locais
├── requirements.txt                    # Dependências Python fixadas
└── README.md
```

---

## Como Reproduzir

1. **Clonar o repositório e criar o ambiente virtual:**
   ```bash
   git clone https://github.com/Eduardoxpro/projeto-analise-dados-inteligencia-mercado-bancario.git
   cd projeto-analise-dados-inteligencia-mercado-bancario
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Instalar o Chromium gerenciado pelo Plotly (necessário para exportação PNG com Kaleido v1+):**
   ```bash
   plotly_get_chrome -y
   ```
3. **Configurar as credenciais do banco PostgreSQL (Supabase):**
   - Copie `.env.example` para `.env` e preencha `DATABASE_URL` com a sua Session Pooler URI.
   - Execute `sql/01_create_tables.sql` e `sql/02_analytical_views.sql` no banco de dados após a carga das tabelas base.
4. **Executar o script de geração dos gráficos:**
   ```bash
   python src/gerar_graficos.py
   ```

---

## Stack Tecnológica

- **Extração:** Google BigQuery (`basedosdados`)
- **Banco de Dados & Modelagem:** PostgreSQL (Supabase), SQL analítico (CTEs, `FILTER`, Window Functions `PERCENT_RANK`)
- **Processamento & Visualização:** Python, `pandas`, `SQLAlchemy`, `psycopg2-binary`, `Plotly`, `Kaleido`, `python-dotenv`

---

## Autor

**Eduardo Rodrigues** — Projeto de Portfólio em Análise de Dados e Inteligência de Mercado.
