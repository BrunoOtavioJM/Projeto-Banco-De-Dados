# Documentação do Projeto — Banco de Dados I

**Instituição:** AESA – Autarquia de Ensino Superior de Arcoverde / CESA  
**Curso:** Tecnológico em Análise e Desenvolvimento de Sistemas (ADS)  
**Disciplina:** Banco de Dados I — Prof. Esp. Pedro Paz  
**Avaliação:** Projeto da 2ª Avaliação da Disciplina  
**Equipe:** Bruno Otávio Jeronimo Melo; Italo Ferreira Machado; Nathan Alves Queiroz; José Victor Alves Oliveira; Gustavo Henrique Morais dos Santos; Manoel Roberto Ferreira Bezerra; Octacílio Vinicius  

---

## 1. Fluxo do Trabalho Executado

O trabalho foi dividido em seis etapas sequenciais:

1. **Definição das fontes e verificação legal:** Seleção de APIs governamentais de dados abertos (IBGE e DataSUS/CNES), garantindo ausência de dados pessoais (LGPD) e respaldo na Lei nº 12.527/2011.
2. **Coleta automatizada (`src/01_coletar_dados.py`):** Consumo das APIs REST em JSON, com paginação de 20 em 20 registros no endpoint do CNES para os 14 municípios da VI GERES (Arcoverde) e Sertão do Moxotó. Os arquivos originais foram preservados integralmente em `dados/originais/`.
3. **Limpeza e organização (`src/02_organizar_dados.py`):** Padronização de códigos municipais (6 dígitos do CNES vinculados aos 7 dígitos do IBGE), remoção de espaços extras, conversão de indicadores `"SIM"`/`"NAO"` para `1`/`0`, extração de tabelas auxiliares e exportação em CSV (`dados/organizados/`).
4. **Análise preliminar (`src/03_analisar_dados.py`):** Contagem de registros por município e tipo de unidade, cálculo da taxa de estabelecimentos por 10 mil habitantes e levantamento quantitativo de campos nulos e inconsistências.
5. **Modelagem preliminar e definição de subtema:** Identificação das entidades candidatas, elaboração do dicionário inicial de dados e escolha do subtema principal com base nas perguntas de negócio.
6. **Preparação do pitch e entrega:** Montagem da apresentação em PDF (`apresentacao/slides_banco_de_dados.pdf`), revisão dos comentários nos códigos e organização do repositório no GitHub.

---

## 2. Divisão de Responsabilidades por Etapa

| Etapa | Atividade | Entregáveis | Responsável(is) |
| :--- | :--- | :--- | :--- |
| 1. Levantamento | Escolha das APIs (IBGE + CNES) e checagem legal | Fontes validadas | Bruno Otávio Jeronimo Melo, Italo Ferreira Machado |
| 2. Coleta | Desenvolvimento do script de extração e download dos JSONs | `01_coletar_dados.py`, `dados/originais/` | Nathan Alves Queiroz, José Victor Alves Oliveira |
| 3. Organização | Tratamento, limpeza e geração dos arquivos CSV | `02_organizar_dados.py`, `dados/organizados/` | Gustavo Henrique Morais dos Santos, Manoel Roberto Ferreira Bezerra |
| 4. Análise e Dicionário | Estatísticas, problemas encontrados e dicionário inicial | `03_analisar_dados.py`, `resumo_analise.json` | Octacílio Vinicius, Bruno Otávio Jeronimo Melo |
| 5. Documentação e Slides | Redação do Markdown, slides em PDF e envio no GitHub/Classroom | `DOCUMENTACAO.md`, `slides_banco_de_dados.pdf` | Toda a equipe |

---

## 3. Resumo das Reuniões da Equipe

### Reunião 1 — Definição do tema e das fontes de dados
- **Data:** 27/11/2026
- **Participantes:** Bruno Otávio, Italo Ferreira, Nathan Alves, José Victor, Gustavo Henrique, Manoel Roberto, Octacílio Vinicius
- **Pauta e decisões:**
  - Definição do recorte geográfico focado na região de Arcoverde (14 municípios da VI GERES e Sertão do Moxotó).
  - Escolha das APIs do IBGE e do DataSUS/CNES por serem bases oficiais, gratuitas e sem restrições de direitos autorais ou dados pessoais.

### Reunião 2 — Coleta, tratamento e análise dos problemas nos dados
- **Data:** 28/11/2026 (manhã)
- **Participantes:** Bruno Otávio, Italo Ferreira, Nathan Alves, José Victor, Gustavo Henrique, Manoel Roberto, Octacílio Vinicius
- **Pauta e decisões:**
  - Execução dos scripts de coleta (740 estabelecimentos no CNES, 39 tipos de unidade e 185 municípios no IBGE).
  - Identificação da diferença entre o código municipal de 6 dígitos (CNES) e 7 dígitos (IBGE), além dos campos nulos e registros desabilitados.

### Reunião 3 — Modelagem inicial, subtema e revisão do pitch
- **Data:** 28/11/2026 (noite)
- **Participantes:** Bruno Otávio, Italo Ferreira, Nathan Alves, José Victor, Gustavo Henrique, Manoel Roberto, Octacílio Vinicius
- **Pauta e decisões:**
  - Definição das 5 entidades preliminares e escolha do subtema de cobertura da rede SUS por município.
  - Revisão final dos slides em PDF, comentários nos scripts e validação dos itens do checklist antes do push no GitHub.

---

## 4. Análise Preliminar e Problemas Encontrados

### Totais coletados
- **Municípios de PE (IBGE):** 185 registros (14 na região de estudo).
- **Tipos de unidade (CNES):** 39 registros.
- **Turnos de atendimento extraídos:** 7 registros.
- **Estabelecimentos de saúde na região:** 740 registros (374 com atendimento ambulatorial SUS e 366 sem; 717 de esfera municipal, 17 estadual e 6 dupla).
- **Destaques regionais:** Arcoverde concentra 200 estabelecimentos (25,73 por 10 mil hab. e 6 com atendimento hospitalar), enquanto municípios como Inajá (24 estabelecimentos; 9,37 por 10 mil hab.) e Manari (28 estabelecimentos; 11,78 por 10 mil hab.) apresentam menor densidade assistencial.

### Problemas reais identificados na base
1. **Incompatibilidade de chave entre fontes:** O CNES armazena `codigo_municipio` com 6 dígitos (`260120`), enquanto o IBGE utiliza 7 dígitos com dígito verificador (`2601201`). Foi necessário derivar `codigo_ibge_6` na tabela de municípios para permitir o relacionamento.
2. **Colunas totalmente vazias na API do CNES:** 4 campos vieram nulos em 100% dos 740 registros (`natureza_organizacao_entidade`, `descricao_nivel_hierarquia`, `codigo_natureza_organizacao_unidade` e `codigo_nivel_hierarquia_unidade`).
3. **Espaços em branco residuais:** Todos os 740 registros apresentaram espaço à direita em `codigo_esfera_administrativa_unidade` (`"M "`).
4. **Mistura de padrões booleanos:** O campo `estabelecimento_faz_atendimento_ambulatorial_sus` usa texto `"SIM"`/`"NAO"`, enquanto os indicadores estruturais (`centro_cirurgico`, `atendimento_hospitalar`, etc.) usam `0`/`1`.
5. **Alta ausência de dados cadastrais complementares:** `endereco_email_estabelecimento` nulo em 69,1% (511), `numero_cnpj` da unidade nulo em 65,5% (485), `numero_telefone_estabelecimento` ausente em 47,8% (354), `numero_cnpj_entidade` nulo em 37,7% (279), 330 endereços sem número (`S/N`) e 38 estabelecimentos sem latitude/longitude.
6. **Registros desabilitados misturados aos ativos:** 85 estabelecimentos (11,5%) possuem `codigo_motivo_desabilitacao_estabelecimento` preenchido e trazem `null` nos campos de centro cirúrgico, obstétrico e neonatal.
7. **Paginação fixa da API e redundância no JSON:** O endpoint do CNES limita a resposta a 20 itens por página mesmo enviando `limit=100`, e repete texto descritivo de turno em cada estabelecimento.

---

## 5. Dicionário Inicial dos Dados

### Tabela `municipios.csv` (185 registros)
| Coluna | Tipo | Chave / Restrição | Descrição |
| :--- | :--- | :--- | :--- |
| `codigo_ibge_6` | CHAR(6) | PK (ligação CNES) | Código municipal sem dígito verificador |
| `codigo_ibge_7` | CHAR(7) | UNIQUE, NOT NULL | Código oficial completo do IBGE |
| `nome_municipio` | VARCHAR(100) | NOT NULL | Nome do município |
| `uf` | CHAR(2) | NOT NULL | Sigla da unidade federativa (`PE`) |
| `microrregiao` | VARCHAR(80) | NOT NULL | Microrregião geográfica do IBGE |
| `mesorregiao` | VARCHAR(80) | NOT NULL | Mesorregião geográfica do IBGE |
| `regiao_imediata` | VARCHAR(80) | NOT NULL | Região geográfica imediata |
| `populacao_2022` | INT | NOT NULL | População residente (Censo 2022) |
| `na_regiao_estudo` | TINYINT(1) | NOT NULL | `1` se pertence aos 14 municípios analisados, `0` caso contrário |

### Tabela `tipos_unidade.csv` (39 registros)
| Coluna | Tipo | Chave / Restrição | Descrição |
| :--- | :--- | :--- | :--- |
| `codigo_tipo_unidade` | INT | PK | Código oficial do tipo de estabelecimento no CNES |
| `descricao_tipo_unidade` | VARCHAR(120) | NOT NULL | Descrição do tipo (ex.: Hospital Geral, UBS, Farmácia) |

### Tabela `turnos_atendimento.csv` (7 registros)
| Coluna | Tipo | Chave / Restrição | Descrição |
| :--- | :--- | :--- | :--- |
| `codigo_turno` | CHAR(2) | PK | Identificador do turno de atendimento |
| `descricao_turno` | VARCHAR(120) | NOT NULL | Descrição do horário/regime de funcionamento |

### Tabela `estabelecimentos_saude.csv` (740 registros)
| Coluna | Tipo | Chave / Restrição | Descrição |
| :--- | :--- | :--- | :--- |
| `codigo_cnes` | INT | PK | Código único do estabelecimento no CNES |
| `codigo_estabelecimento_saude` | VARCHAR(20) | UNIQUE | Código composto UF + município + CNES |
| `codigo_municipio_ibge_6` | CHAR(6) | FK -> `municipios` | Município onde a unidade está localizada |
| `codigo_tipo_unidade` | INT | FK -> `tipos_unidade` | Classificação da unidade de saúde |
| `codigo_turno_atendimento` | CHAR(2) | FK -> `turnos_atendimento` | Turno de funcionamento (pode ser nulo) |
| `nome_fantasia` | VARCHAR(150) | NULL | Nome fantasia do estabelecimento |
| `nome_razao_social` | VARCHAR(150) | NOT NULL | Razão social da entidade mantenedora |
| `numero_cnpj_entidade` | CHAR(14) | NULL | CNPJ da entidade mantenedora (25 distintos) |
| `numero_cnpj_unidade` | CHAR(14) | NULL | CNPJ próprio da unidade, quando existente |
| `esfera_administrativa` | VARCHAR(20) | NOT NULL | `MUNICIPAL`, `ESTADUAL` ou `DUPLA` |
| `codigo_motivo_desabilitacao` | VARCHAR(10) | NULL | Preenchido quando a unidade foi desabilitada |
| `atende_ambulatorial_sus` | TINYINT(1) | NOT NULL | `1` = atende ambulatorial SUS, `0` = não |
| `possui_atendimento_hospitalar` | TINYINT(1) | NULL | `1` = possui internação/atendimento hospitalar |
| `possui_centro_cirurgico` | TINYINT(1) | NULL | `1` = possui centro cirúrgico |
| `possui_centro_obstetrico` | TINYINT(1) | NULL | `1` = possui centro obstétrico |
| `possui_centro_neonatal` | TINYINT(1) | NULL | `1` = possui centro neonatal |
| `latitude` / `longitude` | DECIMAL(10,6) | NULL | Coordenadas geográficas da unidade |
| `data_atualizacao` | DATE | NOT NULL | Data da última atualização cadastral no CNES |

---

## 6. Entidades Identificadas Preliminarmente

- **MUNICIPIO** (`codigo_ibge_6`, `codigo_ibge_7`, `nome_municipio`, `microrregiao`, `mesorregiao`, `populacao_2022`)
- **TIPO_UNIDADE** (`codigo_tipo_unidade`, `descricao_tipo_unidade`)
- **TURNO_ATENDIMENTO** (`codigo_turno`, `descricao_turno`)
- **ENTIDADE_MANTENEDORA** (`numero_cnpj_entidade`, `nome_razao_social`, `esfera_administrativa`, `natureza_juridica_codigo`) — extraível na normalização futura, pois 25 CNPJs mantêm centenas de unidades municipais/estaduais.
- **ESTABELECIMENTO_SAUDE** (`codigo_cnes`, `nome_fantasia`, endereço, flags assistenciais, coordenadas, status de habilitação), relacionando-se em cardinalidade `N:1` com `MUNICIPIO`, `TIPO_UNIDADE`, `TURNO_ATENDIMENTO` e `ENTIDADE_MANTENEDORA`.

---

## 7. Subtemas Possíveis e Escolha Justificada

1. **Subtema 1 (Escolhido): Mapeamento da Rede SUS e Cobertura Populacional na VI GERES de Arcoverde**  
   Analisar a distribuição de unidades básicas, especializadas e hospitalares frente à população de cada município (Censo 2022).
2. **Subtema 2: Infraestrutura de Alta Complexidade e Atendimento 24 Horas no Sertão Pernambucano**  
   Mapear especificamente estabelecimentos com plantão contínuo, centro cirúrgico, obstétrico e neonatal.
3. **Subtema 3: Auditoria e Qualidade Cadastral do CNES na Região do Moxotó**  
   Focar no acompanhamento de unidades desabilitadas, desatualização cadastral e lacunas de contato/geolocalização.

**Justificativa da escolha (Subtema 1):** O cruzamento entre o CNES e a população do IBGE permite responder diretamente a questões práticas de planejamento regional em saúde, aproveita 100% das chaves relacionais construídas entre as duas APIs e apresenta grande relevância local para Arcoverde (polo regional) e os 13 municípios vizinhos.

---

## 8. Perguntas que o Banco de Dados Deverá Responder

1. Qual a taxa de estabelecimentos de saúde e de unidades com atendimento SUS por 10 mil habitantes em cada município da região?
2. Quais municípios dependem de Arcoverde ou de polos vizinhos por não possuírem centro cirúrgico, obstétrico ou neonatal?
3. Qual a proporção entre estabelecimentos públicos municipais/estaduais e privados/conveniados por tipo de unidade?
4. Quantas unidades funcionam em regime contínuo de 24 horas (plantão) em cada microrregião?
5. Quais tipos de unidade são mais concentrados na cidade-polo (Arcoverde) em comparação aos municípios de menor porte (como Betânia, Inajá e Manari)?
6. Quantos estabelecimentos estão desabilitados ou sem atualização recente no cadastro por município?
