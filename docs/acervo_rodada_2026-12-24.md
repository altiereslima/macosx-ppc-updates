# Acervo de updates do Mac OS X PowerPC

## 24/12/2026 — rodada inicial

Inventário comparado com o [catálogo da main](https://github.com/altiereslima/macosx-ppc-updates/blob/main/output/catalogo_unificado.json), blob `88725efe8f788b72cfd7cd0f0c4a3073b90f4aa3` (379 registros; 312 com download direto). Os oito arquivos abaixo foram baixados integralmente do CDN da Apple. Os checksums SHA-256 são dos bytes publicados no URL. O SHA-1 do DMG interno nas duas atualizações de março foi conferido separadamente. Não executei nenhum instalador. Os quatro updates antigos do Jaguar são para preservação, não uma recomendação para aplicar depois do Combo final.

### Safari 1.3.1 para Panther

- Situação: registro existente, link oficial recuperado.
- [Download original](https://download.info.apple.com/Mac_OS_X/061-2039.20050829.SAfPth/SafariUpdate1.3.1.dmg) · 3937377 bytes · SHA-256 `31450ee70db92753db9b68bd81d9e7187fa2e809360732e391ea249551bfa48f`.
- 10.3.9; preencher `10.3-app-safari-1.3.1`; MD5 bate com o cabeçalho da Apple.

### DVD Player 3.1.1 para Puma

- Situação: ausente como pacote individual no snapshot.
- [Download original](https://download.info.apple.com/Mac_OS_X/062-9567.20020307/2z/DVDPlayerUpdate.dmg.bin) · 5270656 bytes · SHA-256 `9fda104a455686c3930428899a0d61e5b7085d5bd459a903847610c13d4384e4`.
- 10.1.2 ou posterior segundo a [Apple](https://support.apple.com/pt-br/106920); Power Mac G3 azul e branco e Power Mac G4 com vídeo PCI; condicional.

### Security Update 2003-03-03 para Jaguar

- Situação: ausente como pacote individual no snapshot.
- [Download original](https://download.info.apple.com/Mac_OS_X/061-0481.20030303.SRty3/2Z/1024SecUpd2003-03-03.dmg.bin) · 1394048 bytes · SHA-256 `86be8a04ef21c0cfefa9799705912e57b6072822f9ca15bf1fd47c6e1fc97807`.
- 10.2.4; SHA-1 do DMG extraído `2eb722f340d4e57aa79bb5422b94d556888cbf38`, conforme o [comunicado original da Apple](https://seclists.org/bugtraq/2003/Mar/50).

### Security Update 2003-03-24 para Jaguar

- Situação: ausente como pacote individual no snapshot.
- [Download original](https://download.info.apple.com/Mac_OS_X/061-0523.20030324.SrTy4/2Z/SecurityUpd2003-03-24.dmg.bin) · 4800000 bytes · SHA-256 `4312d9caf644fa533a823a83c264d2958b688faf495e12371a5d3349ce5bab22`.
- 10.2.4; SHA-1 do DMG extraído `0a80081453bca85493fcbaccd6adad222b41809e`, conforme o [comunicado da Apple preservado pelo CERT](https://kb.cert.org/vuls/vendor/VU%23298233/).

### Security Update 2003-06-09 v2.0 para Jaguar

- Situação: ausente como pacote individual no snapshot.
- [Download original](https://download.info.apple.com/Mac_OS_X/061-0641.20030613.cj29t/2Z/SecurityUpd2003-06-09.dmg.bin) · 1059584 bytes · SHA-256 `727090461a2532f1197cd3f769c9bfa21ca69d4546a0f256309c96deef0bb8c4`.
- 10.2.6 segundo o índice de downloads; DMG interno com rodapé UDIF; SHA-1 interno medido `e477afae561de83fe47928ca4aefd4f1e723e7c4`; [registro da Apple](https://support.apple.com/pt-br/104191).

### Security Update 2003-07-14 para Jaguar

- Situação: ausente como pacote individual no snapshot.
- [Download original](https://download.info.apple.com/Mac_OS_X/061-0687.20030714.j2dj4/2Z/SecurityUpd2003-07-14.dmg) · 1374731 bytes · SHA-256 `ca5190f13af76dd3fc1ac56481645c8f576fe1cc8f2d695b1522c02557743721`.
- 10.2.6 segundo o índice de downloads; rodapé UDIF; [registro da Apple](https://support.apple.com/pt-br/104191).

### AirPort Utility 5.3.2 para Tiger

- Situação: ausente como pacote individual no snapshot.
- [Download original](https://download.info.apple.com/Mac_OS_X/061-4606.20080611.derfg/AirPortUtility.dmg) · 9789278 bytes · SHA-256 `a47a98614876fca5cd871c8480ee97f4474ba44ad0a2ac1e71ced0c7f50407d6`.
- [Ficha Tiger](https://support.apple.com/en-lb/106877); binário Universal PPC/i386 conferido; versão histórica diante de 5.4.2.

### AirPort Utility 5.3.2 para Leopard

- Situação: ausente como pacote individual no snapshot.
- [Download original](https://download.info.apple.com/Mac_OS_X/061-4614.20080611.vbh98/AirPortUtility_Leopard.dmg) · 9211880 bytes · SHA-256 `71ed6ffcdfe7bd6bf460d7977809b9e99baa42e73004881714b609b284386ca3`.
- [Ficha Leopard](https://support.apple.com/en-lb/106896); binário Universal PPC/i386 conferido; versão histórica diante de 5.6.1.

## Pendências

- Networking Update 1.0 para 10.1.5: [tabela histórica da Apple preservada](https://savagetaylor.com/til/TA20693.html); não foi localizado o instalador autônomo. O iMac Update 1.0 tem requisitos diferentes, portanto não substitui o binário no catálogo.
- Security Update 2007-004 v1.1 Panther Client: [confirmação da versão pela Apple](https://support.apple.com/pt-br/104190), mas instalador não confirmado. Não confundir com as builds Tiger ou Panther Server.
- Revisar a entrada `iDVD7.1.2Update`: [ficha da Apple](https://support.apple.com/pt-br/106536) pede 10.6.7+, enquanto o catálogo lista Leopard. Verificar Distribution antes de corrigir.
- Outros nomes históricos testados mas sem cópia confirmada nesta rodada: Security Update April 2002, 2002-08-23, 2002-09-20, 2002-11-21, 2003-07-23 e 2003-08-14. Os URLs históricos testados retornaram 404; não promover a download confirmado.

