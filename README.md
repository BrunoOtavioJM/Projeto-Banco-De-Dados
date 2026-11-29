# Projeto de Banco de Dados I — Rede de Saúde Pública e Privada na Região de Arcoverde (PE)

Projeto desenvolvido para a 2ª Avaliação da disciplina de **Banco de Dados I** (Curso Tecnológico em Análise e Desenvolvimento de Sistemas — AESA/CESA, Prof. Esp. Pedro Paz).

## Objetivo

Coletar, organizar e analisar preliminarmente dados públicos oficiais sobre os estabelecimentos de saúde da **VI Região de Saúde de Pernambuco (VI GERES - Arcoverde)** e do **Sertão do Moxotó** (14 municípios ao todo), cruzando o cadastro do CNES com os dados territoriais e populacionais do IBGE (Censo 2022).

## Fontes de Dados e Segurança Legal

Todas as informações utilizadas são públicas, gratuitas e disponibilizadas por APIs oficiais do Governo Federal:

1. **IBGE — API de Localidades (v1)**: lista oficial dos 185 municípios de Pernambuco, microrregiões e mesorregiões (`servicodados.ibge.gov.br`).
2. **IBGE — API de Agregados / SIDRA (v3)**: população residente por município segundo o Censo Demográfico 2022 (`servicodados.ibge.gov.br`, tabela 4714).
3. **Ministério da Saúde / DataSUS — API de Dados Abertos do CNES**: tipos de unidade (`cnes/tipounidades`) e cadastro dos estabelecimentos de saúde (`cnes/estabelecimentos`) para os 14 municípios da região.

**Conformidade legal e LGPD:**
- Os dados são regidos pela **Lei de Acesso à Informação (Lei nº 12.527/2011)** e pelo **Decreto nº 8.777/2016** (Política de Dados Abertos).
- Não há coleta de dados pessoais de pacientes, profissionais ou cidadãos (sem CPF, prontuários ou dados sensíveis de pessoas naturais), atendendo integralmente à **LGPD (Lei nº 13.709/2018)**.
- A obtenção foi feita diretamente pelas APIs REST públicas, sem raspagem de áreas restritas ou quebra de termos de uso.

## Estrutura do Repositório

```text
Projeto-Banco-De-Dados/
├── README.md
├── DOCUMENTACAO.md
├── requirements.txt
├── src/
│   ├── 01_coletar_dados.py      # Baixa os JSONs originais das APIs do IBGE e CNES
│   ├── 02_organizar_dados.py    # Limpa e converte os dados para CSVs normalizados
│   ├── 03_analisar_dados.py     # Gera estatísticas e aponta problemas nos dados
│   └── 04_criar_banco_sqlite.py # Cria o banco SQLite e importa os CSVs organizados
├── sql/
│   ├── 01_criar_tabelas.sql     # DDL das 4 tabelas (chaves primárias, estrangeiras e índices)
│   └── 02_consultas_perguntas.sql # Consultas SQL respondendo às perguntas do projeto
├── banco/
│   └── saude_regiao_arcoverde.db # Banco SQLite pronto para abrir no Letos / SQLiteStudio
├── dados/
│   ├── originais/               # Cópia fiel dos arquivos JSON baixados das APIs
│   └── organizados/             # Tabelas CSV tratadas e resumo da análise
└── apresentacao/
    └── slides_banco_de_dados.pdf
```

## Como Executar

Com Python 3 instalado, instale a dependência e rode os scripts na ordem:

```bash
pip install -r requirements.txt
python src/01_coletar_dados.py
python src/02_organizar_dados.py
python src/03_analisar_dados.py
python src/04_criar_banco_sqlite.py
```

Para explorar as tabelas e rodar as consultas no **Letos (SQLiteStudio)**, basta abrir o arquivo `banco/saude_regiao_arcoverde.db` e executar as queries de `sql/02_consultas_perguntas.sql`.

## Equipe

- Bruno Otávio Jeronimo Melo
- Italo Ferreira Machado
- Nathan Alves Queiroz
- Gustavo Henrique Morais dos Santos
- Manoel Roberto Ferreira Bezerra
- Octacílio Vinicius

## Documentação e Entrega

- O fluxo detalhado da etapa, divisão de responsabilidades da equipe e atas resumidas estão em [DOCUMENTACAO.md](DOCUMENTACAO.md).
- Os slides do pitch estão disponíveis em [apresentacao/slides_banco_de_dados.pdf](apresentacao/slides_banco_de_dados.pdf).
