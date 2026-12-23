# Histórico de decisões e correções

Este arquivo evita que conclusões antigas e corrigidas sejam reintroduzidas em futuras versões da Master.

## 10.0 — Cheetah

| Tema | Informação antiga/ambígua | Decisão prevalente |
|---|---|---|
| Java | MRJ 2.2.5 inicialmente apareceu como runtime independente sem separar Classic. | J2SE 1.3.0 é o Java nativo do 10.0. MRJ 2.2.5 pertence ao Mac OS 9 Classic. J2SE 1.3.1 estreia no 10.1. |
| QuickTime | QT 5.0.2 ficou como validar/condicional. | QT 5.0.2 é atualização independente válida após o Combo 10.0.4. |
| iTunes | Nome genérico iTunes para Mac OS X. | Identificar `iTunes 1.1.1 for Mac OS X`; não vinha pré-instalado na mídia 10.0 original; gravação de CD requer 10.0.2+. |
| Combo | Deltas foram listados individualmente. | Rota direta base 4K78 → 10.0.4 Combined Update 4Q12; não aplicar 10.0.1–10.0.3 depois. |
| Builds OEM | 4R14 e 4S10 poderiam ser tratados como updates. | São builds associados a máquinas específicas; não são pacotes pós-Combo. |

## 10.1 — Puma

| Tema | Informação antiga/ambígua | Decisão prevalente |
|---|---|---|
| 7-18-02 | Duas variantes podiam ser confundidas. | `for v10.1` é pré-requisito do 10.1 original; a variante genérica 10.1.1–10.1.5 é pacote separado e deve ser instalada após o Combo, antes de outros updates, salvo receipt próprio presente. |
| Receipt | Um receipt poderia ser aceito como prova para as duas variantes. | Verificar o receipt específico; receipt `for v10.1` não substitui o da variante genérica. |
| July 2002 | Inicialmente indicada para instalar separadamente. | Security Update July 2002 é tratado como incorporado pelo 2002-08-02, segundo a Tabela 7 de Gerald W. Wilson; manter registro histórico, não instalar separadamente. |
| QuickTime 6.3.1 | Houve sugestão de excluir como Jaguar-only. | Correção: QT 6.3.1 é válido para Mac OS X 10.1.5 Puma; preferir 6.3.1 sobre 6.3. |
| 2004-01-26 | Poderia ser entendido como patch geral. | Variante Puma 10.1.5 corrige exclusivamente Apple Mail (`CAN-2004-0085`). |
| Networking Update | Build e pré-requisitos podiam ser misturados com 10.1.5 puro. | Networking Update 1.0 é independente; build associado 5S66; AirPort 2.0.4 exige 10.1.5 + Networking Update 1.0. |
| IE | Versão do navegador não especificada. | IE 5.2.3 é a última versão identificada como compatível com 10.1.5+. |

## 10.2 — Jaguar

| Tema | Informação antiga/ambígua | Decisão prevalente |
|---|---|---|
| G3/G4 versus G5 | Uma única rota 10.2.8 poderia ser aplicada a todos. | G3/G4: 10.2 build 6C115 → 10.2.8 Combo Client PPC 6R73. G5: 10.2.7 G5 6S80 → 10.2.8 G5 Update 6S90. |
| Build Combo | 6R50/6R65 poderiam ser usados como versão final. | 6R73 é o build Combo final usado na rota G3/G4; 6R50 é revisão inicial retirada; 6R65 pertence ao 10.2.7. |
| Security 2004-02-23 | Poderia ser dado como incluído no 2004-04-05/05-03 por analogia. | Manter 2004-02-23 independente; não inferir incorporação sem evidência específica Jaguar Client. |
| Security 2004-05-03 | Pode parecer que incorpora toda a cadeia anterior. | Incorpora 2004-04-05, que incorpora 2004-01-26; isso não elimina 2004-02-23. |
| Security 2004-05-24 Jaguar | Estava pendente/não explicitado na rota fechada. | Incluir como pacote Client separado `SecUpd2004-05-24Jag.dmg`, corrigindo HelpViewer (`CAN-2004-0486`) e Terminal (`CAN-2004-0485`); a nota PGP reproduzida pelo CERT/CC identifica variantes Jaguar e Panther. |
| Security Updates Panther pré-10.3.9 | O CSV inicial registrava principalmente os patches pós-Combo. | Adicionados ao inventário estruturado os boletins de 2003-12-19 a 2004-12-02, mantendo-os como históricos pré-Combo e separando o 2004-09-16 iChat como condicional. A rota limpa continua base 10.3 + Combo 10.3.9. |
| Security 2004-06-07, 08-09, 09-30 e 12-02 | Ficaram como VALIDAR. | Na auditoria posterior, foram classificados como pacotes Client independentes aplicáveis à rota Jaguar 10.2.8, além do 2005-001. |
| 2004-12-02 | Pacote Server poderia entrar na instalação Client. | Usar `SecUpd2004-12-02Jag` para Client; excluir `...Srvr`. |
| QuickTime/Safari/Java | Versões do Panther/Tiger poderiam ser transplantadas. | Jaguar: QuickTime 6.5.3, Safari 1.0.3, Java 1.4.1 Update 1. QuickTime for Java é componente separado/condicional. |

## 10.3 — Panther

| Tema | Informação antiga/ambígua | Decisão prevalente |
|---|---|---|
| 10.3.9 Combo | Segurança anterior poderia ser instalada novamente uma a uma. | Rota limpa: 10.3 Client → 10.3.9 Combo `7W98`; pular updates de sistema anteriores cobertos pela Combo. Aplicativos/Java independentes permanecem separados. |
| Client/Server | Sufixo do pacote poderia ser ignorado. | Selecionar variantes Panther Client (`Pan` / `10.3.9Client`) e excluir `Srvr`; conferir README/Distribution e arquitetura. |
| 2007-004 | Pacote inicial poderia ser recomendado. | Na instalação limpa Panther, usar `2007-004 v1.1`; não instalar o original. Correção adicional importante: AirPort no Client 10.3.9; a correção FTPServer descrita na nota é Server 10.4.9. |
| 2007-008 | Safari/WebKit podia ser atribuído ao Panther por listagem combinada. | 2007-008 é o último patch Panther e incorpora 2007-007. Safari/WebCore/WebKit citados com destino explícito 10.4.x não são atribuídos ao Panther. |
| AirPort 2006 | AirPort Update 2006-001 podia ser confundido com Security Update 2006-005. | Panther 10.3.9 usa Security Update 2006-005. AirPort Update 2006-001 manual destina-se a builds específicos Tiger 10.4.7. Para 10.3.9, AirPort 4.2 + AirPort Extreme Driver Update 2005-001 podem ser necessários para o 2006-005 aparecer. |
| Java Update 5 | Poderia ser declarado Tiger-only por causa do nome “Release 5”. | TN2110 lista `Java for Mac OS X 10.3 Update 5`, Java 1.4.2_12, no Panther. Não confundir com J2SE 5.0 Release 5 do Tiger. |
| Java security | A cadeia poderia terminar no 2005-002. | TN2110 lista Java Security Update (4.0) e Panther Update 5 além do Java 1.4.2 Update 2 / SU 2005-002. |
| Safari 1.3.2 | Poderia ser tratado como parte/condição do 2007-008. | Safari 1.3.2 é update independente que requer Safari 1.3.1; não declarar que o 2007-008 o instala ou exige. |
| QuickTime | 7.5 podia ser confundido com versão Tiger/Leopard. | Existe QuickTime 7.5 específico para Panther, exigindo 10.3.9. |
| iTunes 7.7.1 | Podia ser descartado por exigir Tiger. | iTunes 7.7.1 é compatível com Panther 10.3.9; instalar depois de QuickTime 7.5 (requisito de QT 7.1.6+). |

## Alterações feitas nesta edição

- Separadas as quatro rotas em arquivos próprios.
- Normalizadas as decisões por sistema, não por mera ordem cronológica.
- Corrigido o Java do Panther com a TN2110.
- Corrigida a interpretação de Safari/WebKit no Security Update 2007-008.
- Diferenciados AirPort Update 2006-001 e Security Update 2006-005.
- Preservadas as incertezas de instaladores que não passaram por inspeção binária nesta etapa.
