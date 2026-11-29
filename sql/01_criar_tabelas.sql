-- Script DDL para criação das tabelas do projeto no SQLite (compatível com Letos / SQLiteStudio)
-- Disciplina: Banco de Dados I - ADS (AESA/CESA)

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS estabelecimentos_saude;
DROP TABLE IF EXISTS turnos_atendimento;
DROP TABLE IF EXISTS tipos_unidade;
DROP TABLE IF EXISTS municipios;

-- Tabela de municípios de Pernambuco (fonte: IBGE Localidades + Censo 2022)
CREATE TABLE municipios (
    codigo_ibge_6    TEXT PRIMARY KEY,
    codigo_ibge_7    TEXT NOT NULL UNIQUE,
    nome_municipio   TEXT NOT NULL,
    uf               TEXT NOT NULL,
    microrregiao     TEXT NOT NULL,
    mesorregiao      TEXT NOT NULL,
    regiao_imediata  TEXT NOT NULL,
    populacao_2022   INTEGER NOT NULL,
    na_regiao_estudo INTEGER NOT NULL CHECK (na_regiao_estudo IN (0, 1))
);

-- Tabela de domínio com os tipos oficiais de unidade de saúde (fonte: DataSUS/CNES)
CREATE TABLE tipos_unidade (
    codigo_tipo_unidade    INTEGER PRIMARY KEY,
    descricao_tipo_unidade TEXT NOT NULL
);

-- Tabela auxiliar de turnos de atendimento (extraída do CNES para evitar repetição de texto)
CREATE TABLE turnos_atendimento (
    codigo_turno    TEXT PRIMARY KEY,
    descricao_turno TEXT NOT NULL
);

-- Tabela principal com os estabelecimentos de saúde dos 14 municípios analisados
CREATE TABLE estabelecimentos_saude (
    codigo_cnes                   INTEGER PRIMARY KEY,
    codigo_estabelecimento_saude  TEXT NOT NULL UNIQUE,
    codigo_municipio_ibge_6       TEXT NOT NULL,
    codigo_tipo_unidade           INTEGER NOT NULL,
    codigo_turno_atendimento      TEXT,
    nome_fantasia                 TEXT,
    nome_razao_social             TEXT NOT NULL,
    numero_cnpj_entidade          TEXT,
    numero_cnpj_unidade           TEXT,
    tipo_gestao                   TEXT,
    esfera_administrativa         TEXT NOT NULL,
    natureza_juridica_codigo      TEXT,
    codigo_motivo_desabilitacao   TEXT,
    atende_ambulatorial_sus       INTEGER NOT NULL CHECK (atende_ambulatorial_sus IN (0, 1)),
    possui_atendimento_hospitalar INTEGER CHECK (possui_atendimento_hospitalar IN (0, 1)),
    possui_atendimento_ambulatorial INTEGER CHECK (possui_atendimento_ambulatorial IN (0, 1)),
    possui_centro_cirurgico       INTEGER CHECK (possui_centro_cirurgico IN (0, 1)),
    possui_centro_obstetrico      INTEGER CHECK (possui_centro_obstetrico IN (0, 1)),
    possui_centro_neonatal        INTEGER CHECK (possui_centro_neonatal IN (0, 1)),
    possui_servico_apoio          INTEGER CHECK (possui_servico_apoio IN (0, 1)),
    cep                           TEXT,
    endereco                      TEXT,
    numero                        TEXT,
    bairro                        TEXT,
    telefone                      TEXT,
    email                         TEXT,
    latitude                      REAL,
    longitude                     REAL,
    data_atualizacao              TEXT NOT NULL,
    FOREIGN KEY (codigo_municipio_ibge_6)  REFERENCES municipios (codigo_ibge_6),
    FOREIGN KEY (codigo_tipo_unidade)      REFERENCES tipos_unidade (codigo_tipo_unidade),
    FOREIGN KEY (codigo_turno_atendimento) REFERENCES turnos_atendimento (codigo_turno)
);

-- Índices para acelerar consultas por município, tipo de unidade e turno
CREATE INDEX idx_estab_municipio ON estabelecimentos_saude (codigo_municipio_ibge_6);
CREATE INDEX idx_estab_tipo      ON estabelecimentos_saude (codigo_tipo_unidade);
CREATE INDEX idx_estab_turno     ON estabelecimentos_saude (codigo_turno_atendimento);
