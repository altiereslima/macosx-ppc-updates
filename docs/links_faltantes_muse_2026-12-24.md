# Links faltantes — Mac OS X PowerPC (MUSE)

Arquivo do Muse, atualizado a cada rodada de busca (a cada 20 minutos). Fonte da verdade do que já existe: catálogo do GitHub `altiereslima/macosx-ppc-updates` (379 registros, 312 com download) e pasta **Mac** do Drive (rodada de outra IA, não duplicada aqui).

A cada rodada, antes de buscar, confiro o catálogo atual no GitHub: se o Altieres já integrou algum link daqui, marco como integrado e tiro da lista de faltantes; se ele adicionou itens novos sem link, eles entram na lista.

Regras: link oficial da Apple tem prioridade; mirror só Archive.org/sdfox7/Macintosh Garden/Repository; nenhum link entra aqui sem verificação ao vivo (status, tamanho, host final).

## Links encontrados pelo Muse

### Mídias base (Archive.org, verificados ao vivo em 24/12/2026 — HTTP 200)

| Item | URL | Tamanho (bytes) |
|---|---|---|
| Mac OS X 10.0 (4K78) | https://archive.org/download/cheetah-4k78/osx_100_4k78_install.iso | 592.859.136 |
| Mac OS X 10.1 (5G64) | https://archive.org/download/puma-5g64/osx_101_5g64_install.iso | 657.076.224 |
| Mac OS X 10.2.0 (build 6C115 esperado, não confirmado no metadado) | https://archive.org/download/mac-os-x-10.2-jaguar-installers/Mac%20OS%20X%2010.2.0.iso | 1.030.481.920 |
| Mac OS X 10.3.0 (build 7B85 esperado, não confirmado no metadado) | https://archive.org/download/mac-os-x-10.3-panther-installers/Mac%20OS%20X%2010.3.0.iso | 1.542.744.064 |
| Mac OS X 10.4.0 PPC (build 8A428 esperado, não confirmado no metadado) | https://archive.org/download/mac-os-x-10.4-tiger-powerpc-installers/Mac%20OS%20X%2010.4.0.iso | 2.832.271.360 |
| Mac OS X 10.5 (9A581, declarado no nome do item) | https://archive.org/download/mac-os-x-install-dvd-10.5-bulid-9a581/Mac%20OS%20X%20Install%20DVD%2010.5%20Bulid%209A581.dmg | 8.052.603.757 |
| Mac OS X 10.5 Retail 2Z691-6037-A (build não declarado) | https://archive.org/download/MacOSX10.5-Leopard-Retail-2Z691-6037-A/Mac%20OS%20X%20Install%20DVD.dmg | 6.796.390.392 |

Ressalvas: 10.0/10.1 têm o build explícito no título do item. 10.2/10.3/10.4 vêm de coleções "Installers" sem build no nome, e a descrição da coleção avisa que alguns instaladores foram montados combinando updates com base anterior — conferir hash/build antes de catalogar como mídia retail. O item 10.5 9A581 traz também o Combo 10.5.8 no mesmo item.

### Condicionais 10.3–10.5 (verificados em 24/12/2026 — HTTP 200)

| Item | URL | Tamanho (bytes) | Fonte |
|---|---|---|---|
| iCal 1.5.5 (10.2.3–10.3.9) | https://download.info.apple.com/Mac_OS_X/061-1576.20041210.Cal55/iCal155.dmg | 6.253.851 | Apple oficial (página support.apple.com/en-us/106543). Arquivo real é `iCal155.dmg`, não `iCal1.5.5.dmg` |
| Java Security Update 2005-09-13 (10.3.9) | https://archive.org/download/osx-panther-updates/JavaSecurityUpdate4.dmg | 42.998.016 | Archive.org. Já existe no catálogo em entrada duplicada ("Java Security Update (4.0)") — fundir as duas. SHA-1 oficial: `b6babb98a98c20bdc7d2ca9b14c56b93ff3813a7` |
| Xcode Tools 1.5 (7K571) | https://archive.org/download/xcode_tools_1.5_cd.dmg/xcode_tools_1.5_cd.dmg.bin | 390.483.712 | Archive.org; tamanho bate com o The Apple Wiki. Oficial era só via ADC com login |

Sem link verificável nesta rodada: X11User.pkg Panther (página no Macintosh Garden respondeu 403; fonte primária é o CD 3) e Tiger (só DVD de instalação); Java 1.4.2 Update 1 e 2 Panther; Java 3D/JAI Panther; AirPort Utility 5.4.2 Tiger (só FileHorse, fora das fontes aceitas); AirPort Extreme Driver Update 2005-001.
⚠️ Armadilha: o `JavaPantherUpdate.dmg` da coleção `osx-panther-updates` NÃO é o Java 1.4.2 Update 2 — é o Java 1.4.1 Panther (nov/2003). O catálogo rotula esse arquivo como "Java 1.4.2": corrigir o rótulo.
Fora do catálogo: AirPort Utility 5.5.3 (10.5.7+) não está catalogado, mas a página oficial DL1390 está morta e não há link direto verificável — não entra como achado.

### Teste de busca ao vivo (24/12/2026)

- **Software Update 1.3.1 (10.0)**: localizado o endereço original de 2001 na página preservada do artigo Apple 75126 — `SoftwareUpdate131.dmg.bin` (662 K, pacote 062-7962) — mas o link está morto hoje (Akamai 403; download.info.apple.com redireciona para not_found). Nenhum mirror localizado ainda; continua faltante, agora com nome/pacote exatos para as próximas rodadas.
- **Networking Update 1.0 e Security Update 2007-004 v1.1**: busca refeita ao vivo; só referências históricas (documento Apple 120124; 36,7 MB Panther Client), nenhum link direto novo. A coleção Panther do Archive.org confirma por escrito que o 2007-004 é o update que falta nela.

### Condicionais 10.0–10.2 (verificados em 24/12/2026 — HTTP 200, oficiais Apple)

| Item | URL | Tamanho (bytes) |
|---|---|---|
| Bluetooth Software 1.3.3 (10.2.8) | https://download.info.apple.com/Mac_OS_X/061-0889.20031113.Vby87/2Z/BluetoothUpdate133.dmg | 1.616.978 |
| Bluetooth Software 1.3.4 (10.2.8) | https://download.info.apple.com/Mac_OS_X/061-1065.20040216.Btth4/2Z/BluetoothUpdate134.dmg | 271.616 |
| Graphics Driver Update 1.0 (10.2) | https://download.info.apple.com/Mac_OS_X/061-1058.20040209.GDUte/GraphicsDriverUpd.dmg | 262.637 |
| NVIDIA FCode Flasher 1.1 (10.2) | https://download.info.apple.com/Mac_OS_X/061-1139.20040308.pPmjy/2Z/NVidiaROMUpdate.dmg | 576.592 |

Sem link verificável nesta rodada (distribuição original via Software Update, servidores pré-10.4 desligados ~2014): Web Sharing Update 1.0 (10.0); MRJ 2.2.5; iTunes 1.1.1 (Repository só tem 1.1); Epson Printer Driver Update 1.1 (10.0) — ⚠️ a página Apple "Epson Printer Driver 1.1" atual é do Leopard, não usar; AirPort 2.0.4 (requer 10.1.5 + Networking Update); Java 1.3.1 Update 1; Open Firmware Password 1.0.2; Java 1.4.1 Update 1 (não confundir com a versão Panther); iPod Driver 3.1.
Candidato a reteste: **Mac OS 9.2.2 Update** — URL oficial histórica morta (404), mas existe captura Wayback na cadeia de redirects; verificação final inconclusiva neste ambiente, retestar antes de catalogar (21,3 MB, requer 9.2.1).

### Ainda não encontrados (busca inicial, 24/12/2026)

- **Networking Update 1.0 (10.1.5)**: sem link direto. Nome exato `NetworkingUpdate1.0.dmg` e API do Archive.org: 0 resultados. Só referências históricas ao documento Apple 120124 (284 KB, 5S60→5S66); página oficial antiga fora do ar. (Confirma a pendência da outra IA.)
- **Security Update 2007-004 v1.1 (Panther Client)**: sem link direto confirmado. A coleção Archive.org `osx-panther-updates` tem os SecUpd Panther 2005–2007 mas pula justamente o 2007-004. Página antiga da Apple retorna 404; Wayback fora do ar na consulta. Não confundir com Tiger PPC nem Server. (Confirma a pendência da outra IA.)

## Faltantes prioritários — INSTALAR sem link

- [x] **Mac OS X 10.0 (Client PPC)** — link Archive.org na seção de encontrados (ver ressalvas de build) — (10.0, versão 4K78) — arquivo esperado: `MacOSX10.0_4K78.iso`
- [x] **Mac OS X 10.1 (Client PPC)** — link Archive.org na seção de encontrados (ver ressalvas de build) — (10.1, versão 5G64) — arquivo esperado: `MacOSX10.1_5G64.iso`
- [ ] **Networking Update 1.0 (10.1.5)** (10.1, versão 5S66) — arquivo esperado: `NetworkingUpdate1.0.dmg`
- [x] **Mac OS X 10.2 (6C115 G3/G4) / 10.2.7 G5 (6S80)** — link Archive.org na seção de encontrados (ver ressalvas de build) — (10.2, versão 6C115 / 6S80) — arquivo esperado: `MacOSX10.2_6C115.iso`
- [x] **Mac OS X 10.3 (Client PPC)** — link Archive.org na seção de encontrados (ver ressalvas de build) — (10.3, versão 7B85) — arquivo esperado: `MacOSX10.3_7B85_CD1-3.dmg`
- [x] **Safari 1.3.1 Update (10.3.9)** — link oficial já recuperado pela outra IA (pasta Mac do Drive) — (10.3, versão 1.3.1) — arquivo esperado: `SafariUpdate1.3.1.dmg`
- [ ] **Security Update 2007-004 v1.1 (10.3.9 Client)** (10.3, versão 2007-004 v1.1 (ID 13799)) — arquivo esperado: `SecUpd2007-004Pan.dmg`
- [x] **Mac OS X 10.4 (Client PPC Retail)** — link Archive.org na seção de encontrados (ver ressalvas de build) — (10.4, versão 8A428) — arquivo esperado: `MacOSX10.4_8A428.iso`
- [x] **Mac OS X 10.5 (Client Universal DVD)** — link Archive.org na seção de encontrados (ver ressalvas de build) — (10.5, versão 9A581) — arquivo esperado: `MacOSX10.5_9A581.iso`

Nota: o Safari 1.3.1 (Panther) saiu desta lista porque a outra IA já recuperou o link oficial dele (pasta Mac do Drive).

## Faltantes condicionais — CONDICIONAL sem link

- [ ] **Mac OS X Web Sharing Update 1.0** (10.0, versão 1.0) — arquivo esperado: `WebSharingUpdate1.0.dmg`
- [ ] **Mac OS Runtime for Java 2.2.5 (MRJ)** (10.0, versão 2.2.5) — arquivo esperado: `MRJ2.2.5.smi`
- [ ] **iTunes 1.1.1 for Mac OS X** (10.0, versão 1.1.1) — arquivo esperado: `iTunes1.1.1.dmg`
- [ ] **Epson Printer Driver Update 1.0 / 1.1** (10.0, versão 1.0 / 1.1) — arquivo esperado: `EpsonPrinterDriver1.1.dmg`
- [ ] **Software Update 1.3.1** (10.0, versão 1.3.1) — arquivo esperado: `SoftwareUpdate1.3.1.dmg`
- [ ] **AirPort 2.0.4 for Mac OS X** (10.1, versão 2.0.4) — arquivo esperado: `AirPort2.0.4.dmg`
- [ ] **Java 1.3.1 Update 1** (10.1, versão 1.3.1 Update 1) — arquivo esperado: `Java1.3.1Update1.dmg`
- [ ] **iTunes 2.0.4 / 3.0, iPhoto 1.1.1, DVD Player 3.0.1** (10.1, versão Vários) — arquivo esperado: `iApps_10.1.5.dmg`
- [ ] **Mac OS 9.2.2 Update (Classic)** (10.1, versão 9.2.2) — arquivo esperado: `MacOS9.2.2Update.smi`
- [ ] **Open Firmware Password 1.0.2** (10.1, versão Puma) — arquivo esperado: `None`
- [ ] **Java 1.4.1 Update 1** (10.2, versão 1.4.1 Update 1) — arquivo esperado: `Java1.4.1Update1.dmg`
- [ ] **iCal 1.5.5 + iSync 1.5 + SecUpd 2005-004** (10.2, versão 1.5.5 / 1.5) — arquivo esperado: `iCal1.5.5_iSync1.5.dmg`
- [x] **Bluetooth Software 1.3.3 + Update 1.3.4** — links oficiais Apple verificados na seção de encontrados — (10.2, versão 10.2.8) — arquivo esperado: `None`
- [x] **Graphics Driver Update 1.0 / NVIDIA FCode Flasher 1.1** — links oficiais Apple verificados na seção de encontrados — (10.2, versão 10.2.8) — arquivo esperado: `None`
- [ ] **iPod Driver 3.1 / Updaters 2006** (10.2, versão 10.2.8) — arquivo esperado: `None`
- [ ] **X11User.pkg (Mídia Original 10.3 CD 3)** (10.3, versão 1.0) — arquivo esperado: `X11User.pkg`
- [ ] **Java 1.4.2 Update 2** (10.3, versão 1.4.2_05 (Update 2)) — arquivo esperado: `Java142Update2.dmg`
- [ ] **AirPort Extreme Driver Update 2005-001** (10.3, versão 2005-001) — arquivo esperado: `AirPortExtremeDriverUpdate2005-001.dmg`
- [ ] **Apple Remote Desktop 3.2.2 (Client)** (10.3, versão 3.2.2) — arquivo esperado: `Apple_Remote_Desktop-3.2.2.zip`
- [x] **iCal 1.5.5** — link verificado na seção de encontrados — (10.3, versão 1.5.5) — arquivo esperado: `iCal1.5.5.dmg`
- [ ] **iLife '06 (DVD Base — G4/G5)** (10.3, versão 6.0) — arquivo esperado: `iLife06_DVD.iso`
- [ ] **Security Update 2003-10-28** (10.3, versão 2003-10-28) — arquivo esperado: `SecurityUpd2003-10-28.dmg`
- [ ] **Java 1.4.2 Update 1** (10.3, versão 1.4.2 U1) — arquivo esperado: `Java142Update1.dmg`
- [ ] **Java 3D and Java Advanced Imaging Update** (10.3, versão 1.0) — arquivo esperado: `Java3D_and_JAI.dmg`
- [x] **Xcode Tools 1.5** — link verificado na seção de encontrados — (10.3, versão 1.5) — arquivo esperado: `XcodeTools1.5__CD.dmg`
- [x] **Java Security Update 2005-09-13** — link verificado na seção de encontrados — (10.3, versão 10.3.9 Client) — arquivo esperado: `None`
- [ ] **X11User.pkg (Mídia Original 10.4)** (10.4, versão 1.1) — arquivo esperado: `X11User.pkg`
- [ ] **AirPort Utility 5.4.2 (Tiger)** (10.4, versão 5.4.2) — arquivo esperado: `AirPortUtility5.4.2.dmg`

## Sem link, mas não fazem falta na rota limpa


### PULAR — COMBO (16)

- Mac OS X 10.0.1 a 10.0.3 Updates (10.0)
- Mac OS X 10.0.4 Update (Delta) (10.0)
- Security Updates 10.0.1 / 10.0.2 (OpenSSH, FTP, NTP) (10.0)
- Mac OS X 10.1.1 a 10.1.4 Updates (10.1)
- Mac OS X 10.2.1 a 10.2.6 / Delta 10.2.8 (10.2)
- Mac OS X 10.3.1 a 10.3.8 Updates (incl. 7D28) (10.3)
- Security Updates pré-10.3.9 (2003-12-19 a 2005-003) (10.3)
- Security Update 2003-11-04 (10.3)
- Security Update 2003-11-19 (Panther) (10.3)
- Security Update 2003-12-05 (Panther) (10.3)
- Security Update 2003-12-19 (Panther) (10.3)
- Security Update 2005-001 (Panther Client) (10.3)
- Security Update 2005-003 (Panther Client) (10.3)
- Ethernet Update (Panther) (10.3)
- Mac OS X 10.4.1 a 10.4.10 Updates (PPC) (10.4)
- Mac OS X 10.5.1 a 10.5.7 Updates (10.5)

### PULAR — SUBSTITUÍDO (5)

- Security Update July 2002 (10.1)
- Mac OS X 10.2.8 Update (Build 6R50 Retirado) (10.2)
- Security Update 2007-004 Original (Retirado) (10.3)
- Security Updates 2007-009 a 2009-004 (10.4.11 PPC) (10.4)
- Security Updates 2009-005 a 2011-003 (10.5.8) (10.5)

### HISTÓRICO (5)

- Mac OS X 10.0.4 Quicksilver / Dual 800 (OEM) (10.0)
- QuickTime 5.0.2 (10.0)
- J2SE 1.3.0 nativo (10.0)
- Xcode Tools 1.0 (CD do Panther, 7B85) (10.3)
- Mac OS X 10.5.9 (Comunidade PPC) (10.5)

### EXCLUIR — SERVER (4)

- Mac OS X 10.0.4 Server Update (10.0)
- Mac OS X 10.3 Server (7B86) / SecUpd Srvr (10.3)
- Mac OS X 10.4.11 Server / Intel (8S2167) (10.4)
- Mac OS X 10.5.8 Server Combo / SecUpd Server (10.5)

## Pacotes fora do catálogo

A outra IA já achou 7 (DVD Player 3.1.1 Puma; Security Updates Jaguar 2003-03-03, 03-24, 06-09, 07-14; AirPort Utility 5.3.2 Tiger/Leopard) — ver pasta Mac do Drive. Novos achados do Muse entram aqui.

## Registro das rodadas

- 24/12/2026 — condicionais 10.0–10.2: Bluetooth 1.3.3/1.3.4, Graphics Driver Update 1.0 e NVIDIA FCode Flasher 1.1 com links oficiais Apple ativos; 11 itens sem link verificável (Software Update antigo); Mac OS 9.2.2 candidato a reteste via Wayback. Busca inicial completa.
- 24/12/2026 — condicionais 10.3–10.5: iCal 1.5.5 (oficial Apple), Java Security Update 2005-09-13 e Xcode Tools 1.5 (Archive.org) verificados; teste ao vivo confirmou Networking Update 1.0 e SecUpd 2007-004 v1.1 sem link e achou o endereço original morto do Software Update 1.3.1.
- 24/12/2026 — rodada inicial (grupo prioritário): 6 mídias base localizadas no Archive.org e verificadas (HTTP 200); Networking Update 1.0 e Security Update 2007-004 v1.1 seguem sem link direto confirmado.
- 24/12/2026 — arquivo criado; inventário inicial: 67 registros sem link (9 INSTALAR, 28 CONDICIONAL, 30 dispensáveis na rota limpa). Busca inicial lançada.
