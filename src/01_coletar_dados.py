# -*- coding: utf-8 -*-
"""
Script 01 - Coleta de dados públicos (IBGE e DataSUS/CNES)
Disciplina: Banco de Dados I - ADS (AESA/CESA)

Fontes oficiais utilizadas (dados abertos - Lei nº 12.527/2011 e Decreto nº 8.777/2016):
1. IBGE API de Localidades (municípios de Pernambuco)
2. IBGE API de Agregados / SIDRA (população residente - Censo 2022)
3. Ministério da Saúde / DataSUS - API Dados Abertos CNES (tipos de unidade e estabelecimentos)
"""

import json
import os
import time
from datetime import datetime
import requests

# Diretório onde os arquivos brutos (originais) serão salvos
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_ORIGINAIS = os.path.join(BASE_DIR, "dados", "originais")

# Códigos IBGE (6 dígitos usados pelo CNES) dos 14 municípios da região de estudo:
# VI GERES (Região de Saúde de Arcoverde) + Betânia (Sertão do Moxotó)
MUNICIPIOS_ALVO = {
    "260120": "Arcoverde",
    "260180": "Betânia",
    "260280": "Buíque",
    "260510": "Custódia",
    "260660": "Ibimirim",
    "260700": "Inajá",
    "260805": "Jatobá",
    "260915": "Manari",
    "261080": "Pedra",
    "261100": "Petrolândia",
    "261410": "Sertânia",
    "261480": "Tacaratu",
    "261580": "Tupanatinga",
    "261600": "Venturosa",
}


def salvar_json(caminho, conteudo):
    # Salva os dados em formato JSON mantendo acentuação legível (ensure_ascii=False)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(conteudo, f, ensure_ascii=False, indent=2)


def coletar_ibge_municipios():
    url = "https://servicodados.ibge.gov.br/api/v1/localidades/estados/26/municipios"
    print("Baixando municípios de Pernambuco no IBGE...")
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    dados = resp.json()

    caminho = os.path.join(PASTA_ORIGINAIS, "ibge_municipios_pe.json")
    salvar_json(caminho, dados)
    print(f"  -> {len(dados)} municípios salvos em {caminho}")
    return url, len(dados)


def coletar_ibge_populacao():
    # Tabela 4714 (Censo 2022), variável 93 (População residente), nível N6 dentro da UF 26 (PE)
    url = (
        "https://servicodados.ibge.gov.br/api/v3/agregados/4714/"
        "periodos/2022/variaveis/93?localidades=N6[N3[26]]"
    )
    print("Baixando população do Censo 2022 (IBGE/SIDRA)...")
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    dados = resp.json()

    caminho = os.path.join(PASTA_ORIGINAIS, "ibge_populacao_pe_2022.json")
    salvar_json(caminho, dados)

    total_series = len(dados[0]["resultados"][0]["series"]) if dados else 0
    print(f"  -> {total_series} registros populacionais salvos em {caminho}")
    return url, total_series


def coletar_cnes_tipos_unidade():
    url = "https://apidadosabertos.saude.gov.br/cnes/tipounidades"
    print("Baixando tabela de tipos de unidade do CNES...")
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    dados = resp.json()

    caminho = os.path.join(PASTA_ORIGINAIS, "cnes_tipos_unidade.json")
    salvar_json(caminho, dados)

    qtd = len(dados.get("tipos_unidade", []))
    print(f"  -> {qtd} tipos de unidade salvos em {caminho}")
    return url, qtd


def coletar_cnes_estabelecimentos():
    # A API do CNES retorna no máximo 20 registros por página, por isso fazemos paginação com offset
    base_url = "https://apidadosabertos.saude.gov.br/cnes/estabelecimentos"
    todos_estabelecimentos = []

    print("Baixando estabelecimentos de saúde do CNES para os 14 municípios...")
    for cod_mun, nome_mun in MUNICIPIOS_ALVO.items():
        offset = 0
        qtd_mun = 0

        while True:
            params = {
                "codigo_municipio": cod_mun,
                "limit": 20,
                "offset": offset,
            }
            resp = requests.get(base_url, params=params, timeout=30)
            resp.raise_for_status()
            lote = resp.json().get("estabelecimentos", [])

            if not lote:
                break

            todos_estabelecimentos.extend(lote)
            qtd_mun += len(lote)

            # Se veio menos de 20 itens, significa que já chegou na última página desse município
            if len(lote) < 20:
                break

            offset += 20
            time.sleep(0.1)  # Pausa curta para não sobrecarregar a API pública

        print(f"  -> {nome_mun} ({cod_mun}): {qtd_mun} estabelecimentos")

    caminho = os.path.join(PASTA_ORIGINAIS, "cnes_estabelecimentos_regiao_arcoverde.json")
    salvar_json(caminho, {"estabelecimentos": todos_estabelecimentos})
    print(f"  -> Total geral salvo: {len(todos_estabelecimentos)} estabelecimentos")
    return base_url, len(todos_estabelecimentos)


def main():
    os.makedirs(PASTA_ORIGINAIS, exist_ok=True)

    url_mun, qtd_mun = coletar_ibge_municipios()
    url_pop, qtd_pop = coletar_ibge_populacao()
    url_tipos, qtd_tipos = coletar_cnes_tipos_unidade()
    url_estab, qtd_estab = coletar_cnes_estabelecimentos()

    # Registra quando e de onde os dados foram obtidos
    metadados = {
        "data_coleta": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "municipios_alvo": MUNICIPIOS_ALVO,
        "fontes": {
            "ibge_municipios": {"url": url_mun, "registros": qtd_mun},
            "ibge_populacao_2022": {"url": url_pop, "registros": qtd_pop},
            "cnes_tipos_unidade": {"url": url_tipos, "registros": qtd_tipos},
            "cnes_estabelecimentos": {"url": url_estab, "registros": qtd_estab},
        },
    }
    salvar_json(os.path.join(PASTA_ORIGINAIS, "metadados_coleta.json"), metadados)
    print("\nColeta finalizada com sucesso.")


if __name__ == "__main__":
    main()
