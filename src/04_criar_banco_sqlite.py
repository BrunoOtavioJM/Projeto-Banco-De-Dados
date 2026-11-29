# -*- coding: utf-8 -*-
"""
Script 04 - Criação e carga do banco de dados SQLite (compatível com Letos / SQLiteStudio)
Disciplina: Banco de Dados I - ADS (AESA/CESA)

Executa o script DDL sql/01_criar_tabelas.sql e importa os CSVs de dados/organizados/
para gerar o arquivo banco/saude_regiao_arcoverde.db.
"""

import csv
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_ORGANIZADOS = os.path.join(BASE_DIR, "dados", "organizados")
CAMINHO_DDL = os.path.join(BASE_DIR, "sql", "01_criar_tabelas.sql")
PASTA_BANCO = os.path.join(BASE_DIR, "banco")
CAMINHO_DB = os.path.join(PASTA_BANCO, "saude_regiao_arcoverde.db")


def ler_csv(nome_arquivo):
    caminho = os.path.join(PASTA_ORGANIZADOS, nome_arquivo)
    with open(caminho, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def para_int_ou_none(valor):
    if valor is None or str(valor).strip() == "":
        return None
    return int(valor)


def para_float_ou_none(valor):
    if valor is None or str(valor).strip() == "":
        return None
    return float(valor)


def para_texto_ou_none(valor):
    if valor is None or str(valor).strip() == "":
        return None
    return str(valor).strip()


def main():
    os.makedirs(PASTA_BANCO, exist_ok=True)
    if os.path.exists(CAMINHO_DB):
        os.remove(CAMINHO_DB)

    with open(CAMINHO_DDL, "r", encoding="utf-8") as f:
        script_ddl = f.read()

    conn = sqlite3.connect(CAMINHO_DB)
    try:
        conn.executescript(script_ddl)
        conn.execute("PRAGMA foreign_keys = ON;")

        # 1. Carga da tabela municipios
        municipios = ler_csv("municipios.csv")
        conn.executemany(
            """
            INSERT INTO municipios (
                codigo_ibge_6, codigo_ibge_7, nome_municipio, uf,
                microrregiao, mesorregiao, regiao_imediata,
                populacao_2022, na_regiao_estudo
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    m["codigo_ibge_6"],
                    m["codigo_ibge_7"],
                    m["nome_municipio"],
                    m["uf"],
                    m["microrregiao"],
                    m["mesorregiao"],
                    m["regiao_imediata"],
                    int(m["populacao_2022"]),
                    int(m["na_regiao_estudo"]),
                )
                for m in municipios
            ],
        )

        # 2. Carga da tabela tipos_unidade
        tipos = ler_csv("tipos_unidade.csv")
        conn.executemany(
            "INSERT INTO tipos_unidade (codigo_tipo_unidade, descricao_tipo_unidade) VALUES (?, ?)",
            [(int(t["codigo_tipo_unidade"]), t["descricao_tipo_unidade"]) for t in tipos],
        )

        # 3. Carga da tabela turnos_atendimento
        turnos = ler_csv("turnos_atendimento.csv")
        conn.executemany(
            "INSERT INTO turnos_atendimento (codigo_turno, descricao_turno) VALUES (?, ?)",
            [(t["codigo_turno"], t["descricao_turno"]) for t in turnos],
        )

        # 4. Carga da tabela estabelecimentos_saude
        estab = ler_csv("estabelecimentos_saude.csv")
        conn.executemany(
            """
            INSERT INTO estabelecimentos_saude (
                codigo_cnes, codigo_estabelecimento_saude, codigo_municipio_ibge_6,
                codigo_tipo_unidade, codigo_turno_atendimento, nome_fantasia,
                nome_razao_social, numero_cnpj_entidade, numero_cnpj_unidade,
                tipo_gestao, esfera_administrativa, natureza_juridica_codigo,
                codigo_motivo_desabilitacao, atende_ambulatorial_sus,
                possui_atendimento_hospitalar, possui_atendimento_ambulatorial,
                possui_centro_cirurgico, possui_centro_obstetrico,
                possui_centro_neonatal, possui_servico_apoio,
                cep, endereco, numero, bairro, telefone, email,
                latitude, longitude, data_atualizacao
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    int(e["codigo_cnes"]),
                    e["codigo_estabelecimento_saude"],
                    e["codigo_municipio_ibge_6"],
                    int(e["codigo_tipo_unidade"]),
                    para_texto_ou_none(e["codigo_turno_atendimento"]),
                    para_texto_ou_none(e["nome_fantasia"]),
                    e["nome_razao_social"],
                    para_texto_ou_none(e["numero_cnpj_entidade"]),
                    para_texto_ou_none(e["numero_cnpj_unidade"]),
                    para_texto_ou_none(e["tipo_gestao"]),
                    e["esfera_administrativa"],
                    para_texto_ou_none(e["natureza_juridica_codigo"]),
                    para_texto_ou_none(e["codigo_motivo_desabilitacao"]),
                    int(e["atende_ambulatorial_sus"]),
                    para_int_ou_none(e["possui_atendimento_hospitalar"]),
                    para_int_ou_none(e["possui_atendimento_ambulatorial"]),
                    para_int_ou_none(e["possui_centro_cirurgico"]),
                    para_int_ou_none(e["possui_centro_obstetrico"]),
                    para_int_ou_none(e["possui_centro_neonatal"]),
                    para_int_ou_none(e["possui_servico_apoio"]),
                    para_texto_ou_none(e["cep"]),
                    para_texto_ou_none(e["endereco"]),
                    para_texto_ou_none(e["numero"]),
                    para_texto_ou_none(e["bairro"]),
                    para_texto_ou_none(e["telefone"]),
                    para_texto_ou_none(e["email"]),
                    para_float_ou_none(e["latitude"]),
                    para_float_ou_none(e["longitude"]),
                    e["data_atualizacao"],
                )
                for e in estab
            ],
        )

        conn.commit()

        # Verificações de integridade após a carga
        fk_erros = conn.execute("PRAGMA foreign_key_check;").fetchall()
        integridade = conn.execute("PRAGMA integrity_check;").fetchone()[0]
        print(f"Banco SQLite gerado em: {CAMINHO_DB}")
        print(f"Integridade: {integridade} | Erros de chave estrangeira: {len(fk_erros)}")
        for tabela in ("municipios", "tipos_unidade", "turnos_atendimento", "estabelecimentos_saude"):
            qtd = conn.execute(f"SELECT COUNT(*) FROM {tabela}").fetchone()[0]
            print(f"  - {tabela}: {qtd} registros")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
