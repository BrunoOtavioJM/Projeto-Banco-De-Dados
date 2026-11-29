# -*- coding: utf-8 -*-
"""
Script 02 - Limpeza e organização dos dados para formato tabular (CSV)
Disciplina: Banco de Dados I - ADS (AESA/CESA)

Lê os arquivos JSON brutos de dados/originais/ e gera tabelas normalizadas
em dados/organizados/, tratando espaços extras, campos nulos e padronizando
colunas booleanas e chaves entre IBGE e CNES.
"""

import csv
import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_ORIGINAIS = os.path.join(BASE_DIR, "dados", "originais")
PASTA_ORGANIZADOS = os.path.join(BASE_DIR, "dados", "organizados")


def limpar_texto(valor):
    # Remove espaços no início/fim e converte string vazia para None
    if valor is None:
        return None
    texto = " ".join(str(valor).strip().split())
    return texto if texto != "" else None


def sim_nao_para_int(valor):
    # Padroniza campos "SIM"/"NAO" ou 1/0 para inteiro (1, 0 ou vazio)
    if valor is None:
        return ""
    if isinstance(valor, (int, float)):
        return int(valor)
    texto = str(valor).strip().upper()
    if texto in ("SIM", "S", "1", "TRUE"):
        return 1
    if texto in ("NAO", "NÃO", "N", "0", "FALSE"):
        return 0
    return ""


def salvar_csv(caminho, colunas, linhas):
    with open(caminho, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=colunas, delimiter=";")
        writer.writeheader()
        writer.writerows(linhas)


def organizar_municipios(municipios_alvo):
    with open(os.path.join(PASTA_ORIGINAIS, "ibge_municipios_pe.json"), "r", encoding="utf-8") as f:
        lista_mun = json.load(f)

    with open(os.path.join(PASTA_ORIGINAIS, "ibge_populacao_pe_2022.json"), "r", encoding="utf-8") as f:
        dados_pop = json.load(f)

    # Monta dicionário {codigo_ibge_7: populacao}
    mapa_pop = {}
    series = dados_pop[0]["resultados"][0]["series"]
    for item in series:
        cod_7 = str(item["localidade"]["id"])
        valor_pop = item["serie"].get("2022")
        mapa_pop[cod_7] = int(valor_pop) if valor_pop and valor_pop.isdigit() else ""

    linhas = []
    for mun in lista_mun:
        cod_7 = str(mun["id"])
        # O CNES usa apenas os 6 primeiros dígitos (sem o dígito verificador do IBGE)
        cod_6 = cod_7[:6]
        linhas.append({
            "codigo_ibge_6": cod_6,
            "codigo_ibge_7": cod_7,
            "nome_municipio": limpar_texto(mun["nome"]),
            "uf": mun["microrregiao"]["mesorregiao"]["UF"]["sigla"],
            "microrregiao": limpar_texto(mun["microrregiao"]["nome"]),
            "mesorregiao": limpar_texto(mun["microrregiao"]["mesorregiao"]["nome"]),
            "regiao_imediata": limpar_texto(mun["regiao-imediata"]["nome"]),
            "populacao_2022": mapa_pop.get(cod_7, ""),
            "na_regiao_estudo": 1 if cod_6 in municipios_alvo else 0,
        })

    linhas.sort(key=lambda x: x["nome_municipio"])
    colunas = [
        "codigo_ibge_6",
        "codigo_ibge_7",
        "nome_municipio",
        "uf",
        "microrregiao",
        "mesorregiao",
        "regiao_imediata",
        "populacao_2022",
        "na_regiao_estudo",
    ]
    salvar_csv(os.path.join(PASTA_ORGANIZADOS, "municipios.csv"), colunas, linhas)
    return len(linhas)


def organizar_tipos_unidade():
    with open(os.path.join(PASTA_ORIGINAIS, "cnes_tipos_unidade.json"), "r", encoding="utf-8") as f:
        dados = json.load(f)

    linhas = []
    for item in dados.get("tipos_unidade", []):
        linhas.append({
            "codigo_tipo_unidade": item["codigo_tipo_unidade"],
            "descricao_tipo_unidade": limpar_texto(item["descricao_tipo_unidade"]),
        })

    linhas.sort(key=lambda x: int(x["codigo_tipo_unidade"]))
    salvar_csv(
        os.path.join(PASTA_ORGANIZADOS, "tipos_unidade.csv"),
        ["codigo_tipo_unidade", "descricao_tipo_unidade"],
        linhas,
    )
    return len(linhas)


def organizar_estabelecimentos():
    with open(
        os.path.join(PASTA_ORIGINAIS, "cnes_estabelecimentos_regiao_arcoverde.json"),
        "r",
        encoding="utf-8",
    ) as f:
        bruto = json.load(f).get("estabelecimentos", [])

    turnos_unicos = {}
    linhas_estab = []

    for est in bruto:
        cod_turno = limpar_texto(est.get("codigo_identificador_turno_atendimento"))
        desc_turno = limpar_texto(est.get("descricao_turno_atendimento"))
        if cod_turno and cod_turno not in turnos_unicos:
            turnos_unicos[cod_turno] = desc_turno

        # Algumas coordenadas vêm nulas ou com texto vazio; mantemos vazio se não houver número válido
        lat = est.get("latitude_estabelecimento_decimo_grau")
        lon = est.get("longitude_estabelecimento_decimo_grau")

        linhas_estab.append({
            "codigo_cnes": est.get("codigo_cnes"),
            "codigo_estabelecimento_saude": limpar_texto(est.get("codigo_estabelecimento_saude")),
            "codigo_municipio_ibge_6": str(est.get("codigo_municipio")),
            "codigo_tipo_unidade": est.get("codigo_tipo_unidade"),
            "codigo_turno_atendimento": cod_turno or "",
            "nome_fantasia": limpar_texto(est.get("nome_fantasia")) or "",
            "nome_razao_social": limpar_texto(est.get("nome_razao_social")) or "",
            "numero_cnpj_entidade": limpar_texto(est.get("numero_cnpj_entidade")) or "",
            "numero_cnpj_unidade": limpar_texto(est.get("numero_cnpj")) or "",
            "tipo_gestao": limpar_texto(est.get("tipo_gestao")) or "",
            "esfera_administrativa": limpar_texto(est.get("descricao_esfera_administrativa")) or "",
            "natureza_juridica_codigo": limpar_texto(est.get("descricao_natureza_juridica_estabelecimento")) or "",
            "codigo_motivo_desabilitacao": limpar_texto(est.get("codigo_motivo_desabilitacao_estabelecimento")) or "",
            "atende_ambulatorial_sus": sim_nao_para_int(est.get("estabelecimento_faz_atendimento_ambulatorial_sus")),
            "possui_atendimento_hospitalar": sim_nao_para_int(est.get("estabelecimento_possui_atendimento_hospitalar")),
            "possui_atendimento_ambulatorial": sim_nao_para_int(est.get("estabelecimento_possui_atendimento_ambulatorial")),
            "possui_centro_cirurgico": sim_nao_para_int(est.get("estabelecimento_possui_centro_cirurgico")),
            "possui_centro_obstetrico": sim_nao_para_int(est.get("estabelecimento_possui_centro_obstetrico")),
            "possui_centro_neonatal": sim_nao_para_int(est.get("estabelecimento_possui_centro_neonatal")),
            "possui_servico_apoio": sim_nao_para_int(est.get("estabelecimento_possui_servico_apoio")),
            "cep": limpar_texto(est.get("codigo_cep_estabelecimento")) or "",
            "endereco": limpar_texto(est.get("endereco_estabelecimento")) or "",
            "numero": limpar_texto(est.get("numero_estabelecimento")) or "",
            "bairro": limpar_texto(est.get("bairro_estabelecimento")) or "",
            "telefone": limpar_texto(est.get("numero_telefone_estabelecimento")) or "",
            "email": limpar_texto(est.get("endereco_email_estabelecimento")) or "",
            "latitude": lat if lat is not None else "",
            "longitude": lon if lon is not None else "",
            "data_atualizacao": limpar_texto(est.get("data_atualizacao")) or "",
        })

    # Tabela auxiliar de turnos de atendimento (extraída para reduzir repetição de texto)
    linhas_turnos = [
        {"codigo_turno": cod, "descricao_turno": desc or ""}
        for cod, desc in sorted(turnos_unicos.items())
    ]
    salvar_csv(
        os.path.join(PASTA_ORGANIZADOS, "turnos_atendimento.csv"),
        ["codigo_turno", "descricao_turno"],
        linhas_turnos,
    )

    linhas_estab.sort(key=lambda x: (x["codigo_municipio_ibge_6"], int(x["codigo_cnes"])))
    colunas_estab = list(linhas_estab[0].keys()) if linhas_estab else []
    salvar_csv(
        os.path.join(PASTA_ORGANIZADOS, "estabelecimentos_saude.csv"),
        colunas_estab,
        linhas_estab,
    )
    return len(linhas_estab), len(linhas_turnos)


def main():
    os.makedirs(PASTA_ORGANIZADOS, exist_ok=True)

    with open(os.path.join(PASTA_ORIGINAIS, "metadados_coleta.json"), "r", encoding="utf-8") as f:
        metadados = json.load(f)
    municipios_alvo = metadados["municipios_alvo"]

    qtd_mun = organizar_municipios(municipios_alvo)
    qtd_tipos = organizar_tipos_unidade()
    qtd_estab, qtd_turnos = organizar_estabelecimentos()

    print("Arquivos organizados gerados em dados/organizados/:")
    print(f"  - municipios.csv: {qtd_mun} registros")
    print(f"  - tipos_unidade.csv: {qtd_tipos} registros")
    print(f"  - turnos_atendimento.csv: {qtd_turnos} registros")
    print(f"  - estabelecimentos_saude.csv: {qtd_estab} registros")


if __name__ == "__main__":
    main()
