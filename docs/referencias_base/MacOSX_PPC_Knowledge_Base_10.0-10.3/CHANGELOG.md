# Changelog

## 1.0.0 — 23/12/2026

- Criadas fichas separadas Cheetah 10.0, Puma 10.1, Jaguar 10.2 e Panther 10.3.
- Incorporadas as rotas principais e históricas discutidas na conversa.
- Preservadas as distinções Client/Server, PPC/G5 e dependências de hardware.
- Corrigido o quadro Java do Panther conforme Apple TN2110: Java Security Update (4.0) e Java 1.4.2 Update 5 também pertencem ao ramo 10.3; não confundir com J2SE 5.0 Release 5 do Tiger.
- Corrigida a interpretação do Security Update 2007-008: não atribuir automaticamente ao Panther as correções Safari/WebKit listadas com destino 10.4.x.
- Separados AirPort Update 2006-001 (builds específicos Tiger 10.4.7) e Security Update 2006-005 (inclui Panther 10.3.9).
- Mantida a revisão 2007-004 v1.1 como pacote Panther a usar na instalação limpa.
- Registradas as decisões anteriores substituídas em `HISTORICO-DECISOES.md`.
- Incluído o Security Update 2004-05-24 Jaguar Client (`SecUpd2004-05-24Jag.dmg`) na rota entre 2004-05-03 e 2004-06-07, com evidência CERT/CC da nota PGP Apple.
- Ampliado o CSV/JSON/SQLite com os boletins Panther de segurança anteriores ao 10.3.9, sem confundi-los com os pacotes posteriores ao Combo.
- Incluídos modelos de manifesto/registro e verificadores de SHA-256 para macOS/Linux e Windows.
- Criados CSV, JSON, SQLite, hashes e pacotes ZIP/TAR.GZ.


### Complemento de preservação — pacote final

- Adicionada `MASTER-UNIFICADA.md` para leitura e pesquisa integral em um único arquivo.
- Adicionada `ROTAS-INSTALACAO.csv`, exportada do SQLite, para consulta tabular das sequências.
- Adicionado `CONSULTAS-UTEIS.sql` com consultas de exemplo ao banco relacional.
- Regenerados manifesto, checksums e arquivos ZIP/TAR.GZ após as novas inclusões.
