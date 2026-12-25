-- CONSULTAS-UTEIS.sql
-- Abra knowledge_base.sqlite em DB Browser for SQLite, SQLiteStudio ou sqlite3.

-- A) Todos os sistemas e builds finais
SELECT version, codename, base_build, final_version, final_build, status
FROM systems ORDER BY version;

-- B) Inventário de um sistema (exemplo Panther)
SELECT package, category, target, prerequisite, decision, evidence_status, notes
FROM packages WHERE system_version = '10.3 Panther' ORDER BY id;

-- C) Pacotes que ainda exigem condicionantes ou verificação
SELECT system_version, package, prerequisite, decision, evidence_status
FROM packages
WHERE decision LIKE '%CONDICIONAL%' OR decision LIKE '%VERIFICAR%' OR evidence_status LIKE '%PENDENTE%'
ORDER BY system_version, package;

-- D) Ordem de instalação de um sistema
SELECT route, step_no, operation, rationale
FROM install_steps WHERE system_version = '10.3' ORDER BY route, step_no;

-- E) Fontes por sistema
SELECT source_id, source_name, url, scope, evidence_type
FROM sources WHERE scope LIKE '%Panther%' OR scope LIKE '%10.3%' ORDER BY source_name;

-- F) Contagem de pacotes por sistema
SELECT system_version, COUNT(*) AS package_count
FROM packages GROUP BY system_version ORDER BY system_version;

-- G) Pacotes Client/Server para auditar nomes de arquivo
SELECT system_version, package, target, decision, notes
FROM packages
WHERE notes LIKE '%Client%' OR notes LIKE '%Server%' OR target LIKE '%Client%' OR target LIKE '%Server%'
ORDER BY system_version, package;
