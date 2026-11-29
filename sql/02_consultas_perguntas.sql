-- Consultas SQL para responder às perguntas do projeto no Letos / SQLite
-- Banco: banco/saude_regiao_arcoverde.db

-- 1. Cobertura de estabelecimentos ativos e unidades SUS por 10 mil habitantes em cada município
SELECT
    m.nome_municipio AS municipio,
    m.populacao_2022,
    COUNT(e.codigo_cnes) AS total_ativos,
    SUM(CASE WHEN e.atende_ambulatorial_sus = 1 THEN 1 ELSE 0 END) AS ativos_sus,
    ROUND((COUNT(e.codigo_cnes) * 10000.0) / m.populacao_2022, 2) AS taxa_total_10k_hab,
    ROUND((SUM(CASE WHEN e.atende_ambulatorial_sus = 1 THEN 1 ELSE 0 END) * 10000.0) / m.populacao_2022, 2) AS taxa_sus_10k_hab
FROM municipios m
JOIN estabelecimentos_saude e
  ON e.codigo_municipio_ibge_6 = m.codigo_ibge_6
WHERE m.na_regiao_estudo = 1
  AND e.codigo_motivo_desabilitacao IS NULL
GROUP BY m.codigo_ibge_6, m.nome_municipio, m.populacao_2022
ORDER BY taxa_total_10k_hab DESC;

-- 2. Municípios sem estabelecimento ativo com centro cirúrgico, obstétrico ou neonatal
SELECT
    m.nome_municipio AS municipio,
    COALESCE(SUM(CASE WHEN e.possui_centro_cirurgico = 1 THEN 1 ELSE 0 END), 0) AS qtd_centro_cirurgico,
    COALESCE(SUM(CASE WHEN e.possui_centro_obstetrico = 1 THEN 1 ELSE 0 END), 0) AS qtd_centro_obstetrico,
    COALESCE(SUM(CASE WHEN e.possui_centro_neonatal = 1 THEN 1 ELSE 0 END), 0) AS qtd_centro_neonatal
FROM municipios m
LEFT JOIN estabelecimentos_saude e
  ON e.codigo_municipio_ibge_6 = m.codigo_ibge_6
 AND e.codigo_motivo_desabilitacao IS NULL
WHERE m.na_regiao_estudo = 1
GROUP BY m.codigo_ibge_6, m.nome_municipio
HAVING qtd_centro_cirurgico = 0
    OR qtd_centro_obstetrico = 0
    OR qtd_centro_neonatal = 0
ORDER BY m.nome_municipio;

-- 3. Unidades ativas em regime de plantão 24 horas (codigo_turno = '06') por município e esfera
SELECT
    m.nome_municipio AS municipio,
    e.esfera_administrativa,
    COUNT(*) AS qtd_unidades_24h
FROM estabelecimentos_saude e
JOIN municipios m
  ON m.codigo_ibge_6 = e.codigo_municipio_ibge_6
WHERE e.codigo_turno_atendimento = '06'
  AND e.codigo_motivo_desabilitacao IS NULL
GROUP BY m.nome_municipio, e.esfera_administrativa
ORDER BY qtd_unidades_24h DESC, m.nome_municipio;

-- 4. Distribuição de estabelecimentos por tipo de unidade e atendimento ambulatorial SUS
SELECT
    t.descricao_tipo_unidade AS tipo_unidade,
    COUNT(*) AS total,
    SUM(CASE WHEN e.atende_ambulatorial_sus = 1 THEN 1 ELSE 0 END) AS com_sus,
    SUM(CASE WHEN e.atende_ambulatorial_sus = 0 THEN 1 ELSE 0 END) AS sem_sus
FROM estabelecimentos_saude e
JOIN tipos_unidade t
  ON t.codigo_tipo_unidade = e.codigo_tipo_unidade
GROUP BY t.codigo_tipo_unidade, t.descricao_tipo_unidade
ORDER BY total DESC
LIMIT 15;

-- 5. Concentração no polo regional (Arcoverde) vs. demais 13 municípios por tipo de unidade
SELECT
    t.descricao_tipo_unidade AS tipo_unidade,
    SUM(CASE WHEN m.nome_municipio = 'Arcoverde' THEN 1 ELSE 0 END) AS arcoverde,
    SUM(CASE WHEN m.nome_municipio <> 'Arcoverde' THEN 1 ELSE 0 END) AS demais_13_municipios,
    COUNT(*) AS total_regiao
FROM estabelecimentos_saude e
JOIN municipios m
  ON m.codigo_ibge_6 = e.codigo_municipio_ibge_6
JOIN tipos_unidade t
  ON t.codigo_tipo_unidade = e.codigo_tipo_unidade
GROUP BY t.codigo_tipo_unidade, t.descricao_tipo_unidade
ORDER BY total_regiao DESC
LIMIT 12;

-- 6. Quantidade de estabelecimentos ativos vs. desabilitados por município
SELECT
    m.nome_municipio AS municipio,
    SUM(CASE WHEN e.codigo_motivo_desabilitacao IS NULL THEN 1 ELSE 0 END) AS ativos,
    SUM(CASE WHEN e.codigo_motivo_desabilitacao IS NOT NULL THEN 1 ELSE 0 END) AS desabilitados,
    MAX(e.data_atualizacao) AS ultima_atualizacao
FROM municipios m
JOIN estabelecimentos_saude e
  ON e.codigo_municipio_ibge_6 = m.codigo_ibge_6
WHERE m.na_regiao_estudo = 1
GROUP BY m.codigo_ibge_6, m.nome_municipio
ORDER BY desabilitados DESC, m.nome_municipio;
