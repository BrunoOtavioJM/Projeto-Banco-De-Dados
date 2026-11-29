# -*- coding: utf-8 -*-
"""
Script 03 - Análise preliminar e levantamento de problemas nos dados
Disciplina: Banco de Dados I - ADS (AESA/CESA)

Lê os dados brutos e organizados, calcula contagens por município e tipo de unidade,
verifica campos nulos/inconsistentes e gera um resumo estruturado em JSON.
"""

import csv
import json
import os
from collections import Counter

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_ORIGINAIS = os.path.join(BASE_DIR, "dados", "originais")
PASTA_ORGANIZADOS = os.path.join(BASE_DIR, "dados", "organizados")


def ler_csv(nome_arquivo):
    caminho = os.path.join(PASTA_ORGANIZADOS, nome_arquivo)
    with open(caminho, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def verificar_problemas_brutos():
    # Analisa diretamente o JSON original do CNES para registrar inconsistências da fonte
    with open(
        os.path.join(PASTA_ORIGINAIS, "cnes_estabelecimentos_regiao_arcoverde.json"),
        "r",
        encoding="utf-8",
    ) as f:
        bruto = json.load(f).get("estabelecimentos", [])

    total = len(bruto)
    campos_nulos = Counter()
    espacos_extras = 0
    tipos_mistos_sus = set()
    sem_numero_endereco = 0
    cnpjs_entidade_unicos = set()
    coordenadas_suspeitas = 0
    sem_coordenadas = 0
    desabilitados = 0

    for item in bruto:
        for chave, valor in item.items():
            if valor is None or (isinstance(valor, str) and valor.strip() == ""):
                campos_nulos[chave] += 1

        if item.get("codigo_motivo_desabilitacao_estabelecimento") is not None:
            desabilitados += 1

        esfera_cod = item.get("codigo_esfera_administrativa_unidade")
        if isinstance(esfera_cod, str) and esfera_cod != esfera_cod.strip():
            espacos_extras += 1

        tipos_mistos_sus.add(str(item.get("estabelecimento_faz_atendimento_ambulatorial_sus")))

        num = str(item.get("numero_estabelecimento") or "").strip().upper()
        if num in ("", "S/N", "SN", "S/Nº", "0"):
            sem_numero_endereco += 1

        if item.get("numero_cnpj_entidade"):
            cnpjs_entidade_unicos.add(str(item["numero_cnpj_entidade"]).strip())

        lat = item.get("latitude_estabelecimento_decimo_grau")
        lon = item.get("longitude_estabelecimento_decimo_grau")
        if lat is None or lon is None:
            sem_coordenadas += 1
        # Pernambuco fica aproximadamente entre lat -10 a -7 e lon -42 a -34
        elif not (-10.5 <= lat <= -6.5 and -42.5 <= lon <= -34.0):
            coordenadas_suspeitas += 1

    return {
        "total_registros_brutos": total,
        "desabilitados_no_cadastro": desabilitados,
        "sem_coordenadas": sem_coordenadas,
        "campos_com_nulos_ou_vazios": dict(campos_nulos.most_common()),
        "registros_com_espaco_extra_codigo_esfera": espacos_extras,
        "valores_campo_ambulatorial_sus": sorted(tipos_mistos_sus),
        "enderecos_sem_numero_ou_sn": sem_numero_endereco,
        "cnpjs_mantenedores_distintos": len(cnpjs_entidade_unicos),
        "coordenadas_fora_faixa_pe": coordenadas_suspeitas,
    }


def gerar_analise_organizada():
    municipios = ler_csv("municipios.csv")
    tipos = ler_csv("tipos_unidade.csv")
    turnos = ler_csv("turnos_atendimento.csv")
    estab = ler_csv("estabelecimentos_saude.csv")

    mapa_mun = {m["codigo_ibge_6"]: m for m in municipios}
    mapa_tipos = {str(t["codigo_tipo_unidade"]): t["descricao_tipo_unidade"] for t in tipos}

    por_municipio = {}
    for e in estab:
        cod_mun = e["codigo_municipio_ibge_6"]
        if cod_mun not in por_municipio:
            info_mun = mapa_mun.get(cod_mun, {})
            pop = int(info_mun["populacao_2022"]) if info_mun.get("populacao_2022") else 0
            por_municipio[cod_mun] = {
                "codigo_ibge_6": cod_mun,
                "municipio": info_mun.get("nome_municipio", cod_mun),
                "populacao_2022": pop,
                "total_estabelecimentos": 0,
                "atende_sus_ambulatorial": 0,
                "atendimento_hospitalar": 0,
            }

        reg = por_municipio[cod_mun]
        reg["total_estabelecimentos"] += 1
        if e["atende_ambulatorial_sus"] == "1":
            reg["atende_sus_ambulatorial"] += 1
        if e["possui_atendimento_hospitalar"] == "1":
            reg["atendimento_hospitalar"] += 1

    # Calcula taxa de estabelecimentos por 10 mil habitantes
    lista_municipios = []
    for reg in por_municipio.values():
        pop = reg["populacao_2022"]
        reg["estab_por_10mil_hab"] = round((reg["total_estabelecimentos"] / pop) * 10000, 2) if pop > 0 else 0.0
        lista_municipios.append(reg)

    lista_municipios.sort(key=lambda x: x["total_estabelecimentos"], reverse=True)

    contagem_tipos = Counter(
        mapa_tipos.get(str(e["codigo_tipo_unidade"]), f"Tipo {e['codigo_tipo_unidade']}")
        for e in estab
    )
    contagem_esfera = Counter(e["esfera_administrativa"] or "NAO INFORMADO" for e in estab)
    contagem_sus = Counter(e["atende_ambulatorial_sus"] for e in estab)

    return {
        "totais_tabelas": {
            "municipios_pe": len(municipios),
            "municipios_regiao_estudo": len(lista_municipios),
            "tipos_unidade": len(tipos),
            "turnos_atendimento": len(turnos),
            "estabelecimentos_saude": len(estab),
        },
        "por_municipio": lista_municipios,
        "top_10_tipos_unidade": [
            {"tipo": k, "quantidade": v} for k, v in contagem_tipos.most_common(10)
        ],
        "por_esfera_administrativa": dict(contagem_esfera.most_common()),
        "atende_ambulatorial_sus": {
            "sim": contagem_sus.get("1", 0),
            "nao": contagem_sus.get("0", 0),
        },
    }


def main():
    problemas = verificar_problemas_brutos()
    analise = gerar_analise_organizada()

    resultado = {
        "analise_organizada": analise,
        "problemas_encontrados": problemas,
    }

    caminho_saida = os.path.join(PASTA_ORGANIZADOS, "resumo_analise.json")
    with open(caminho_saida, "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=2)

    print("=== RESUMO PRELIMINAR DOS DADOS ===")
    print("Totais:", analise["totais_tabelas"])
    print("Atendimento ambulatorial SUS:", analise["atende_ambulatorial_sus"])
    print("Esfera administrativa:", analise["por_esfera_administrativa"])

    print("\nEstabelecimentos por município (região de estudo):")
    for m in analise["por_municipio"]:
        print(
            f"  - {m['municipio']:15s} | Pop: {m['populacao_2022']:6d} | "
            f"Estab: {m['total_estabelecimentos']:3d} | Hosp: {m['atendimento_hospitalar']:2d} | "
            f"Taxa/10k hab: {m['estab_por_10mil_hab']}"
        )

    print("\nTop 10 tipos de unidade:")
    for t in analise["top_10_tipos_unidade"]:
        print(f"  - {t['tipo']}: {t['quantidade']}")

    print("\nPrincipais campos com nulos/vazios no CNES bruto:")
    for campo, qtd in list(problemas["campos_com_nulos_ou_vazios"].items())[:12]:
        perc = round((qtd / problemas["total_registros_brutos"]) * 100, 1)
        print(f"  - {campo}: {qtd} ({perc}%)")

    print(f"\nRegistros com espaço extra em codigo_esfera_administrativa_unidade: {problemas['registros_com_espaco_extra_codigo_esfera']}")
    print(f"Estabelecimentos com motivo de desabilitação preenchido: {problemas['desabilitados_no_cadastro']}")
    print(f"Estabelecimentos sem latitude/longitude: {problemas['sem_coordenadas']}")
    print(f"Endereços sem número / S/N: {problemas['enderecos_sem_numero_ou_sn']}")
    print(f"Coordenadas fora da faixa geográfica de PE: {problemas['coordenadas_fora_faixa_pe']}")
    print(f"CNPJs mantenedores distintos: {problemas['cnpjs_mantenedores_distintos']}")
    print(f"\nResumo salvo em: {caminho_saida}")


if __name__ == "__main__":
    main()
