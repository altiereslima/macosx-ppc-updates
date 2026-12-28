# Auditoria Consolidada de Nomes Oficiais de Updates — Mac OS X 10.0 a 10.5 (Client PowerPC / Universal)

**Data da auditoria:** 2026-12-24  
**Escopo estrito:** Mac OS X `10.0 Cheetah` a `10.5 Leopard` — **Client PowerPC / Universal** (excluídos Mac OS X Server, WebObjects, Intel-only EFI/SMC/Boot Camp/Flashback/2012-003 e `10.6+`).  
**Base de comparação (já catalogada):** `output/catalogo_unificado.csv` (**352 registros**; 296 downloads diretos verificados).  
**Objetivo deste documento:** Servir como **backlog oficial de nomes verificados** (Rodadas 1, 2 e 3) que ainda **não** constam no catálogo de produção (ou que precisam de revisão de escopo), para a **Etapa 2 (caça aos links oficiais / Archive.org / Macintosh Garden e integração controlada com o Claude Opus)**.

> **Regra de ouro para a Etapa 2 (Opus):** Nenhum link deve ser inventado ou adivinhado. Todo item promovido para `catalog/*.yaml` ou `output/catalogo_unificado.json` precisa passar por verificação ao vivo (`HTTP 200`, checagem anti-HTML e tamanho real em bytes), mantendo intactos os 352 registros atuais e a suíte de testes (`tests/`).

---

## Alertas de Escopo e Revisão no Catálogo Atual (Ação Recomendada para o Opus)

Antes de adicionar novos itens, revisar estes pontos encontrados na auditoria:

1. **`SuperDrive Firmware Update 2.1` (`10.4-fw-superdrive-2.1`)**: A versão `2.1` (jun/2007) e a `3.0` (dez/2009) têm requisitos verificados focados em Macs Intel (`MacBook Core Duo`, `iMac EFI 1.4`, `Mac mini EFI 1.2`). Para PowerPC, o firmware óptico confirmado é o **`Apple SuperDrive (Matshita/Panasonic UJ-835) Firmware Update 2.0`** (jun/2006 — PowerBook G4 Alum, iMac G5, Mac mini G4) e os antigos `iMac / Power Mac SuperDrive Update 1.0` (2002). Recomenda-se revalidar ou sinalizar o `10.4-fw-superdrive-2.1`.
2. **`Front Row Update 1.3.1` (10.4) e `2.1.7` (10.5)**: Oficialmente travados para Macs com receptor IR (majoritariamente Intel, além do iMac G5 iSight; nos demais PowerPC só via *enabler* comunitário). Se forem incluídos no futuro, marcar como `CONDICIONAL` com nota explícita de hardware IR.
3. **`Java for Mac OS X 10.5 Update 1`**: A parte Java SE 6 era exclusiva de Intel 64-bit (PowerPC só recebeu atualizações de J2SE 5.0 / 1.4.2 a partir do Update 2 até o Update 10).
4. **Cortes definitivos confirmados para PowerPC (NÃO incluir versões acima):**
   - **Xcode:** `Xcode 2.5` (10.4 Tiger) e **`Xcode 3.1.4`** (Build 1203, jul/2009 — último para 10.5 Leopard PPC).
   - **CHUD Tools:** **`Apple CHUD Tools 4.6.2`** (set/2009 — último para 10.5 PPC).
   - **iWork:** **`iWork Update 5` (`iWork 9.0.5`)** (jan/2011 — último para 10.5 PPC; `iWork 9.1` exige `10.6.6+`).
   - **AppleWorks:** **`AppleWorks 6.2.9 for Mac OS X`** (jan/2004 — último da história).
   - **QuickTime Broadcaster:** **`QuickTime Broadcaster 1.5.3`** (jan/2009 — último Universal/PPC).
   - **FireWire SDK:** **`Apple FireWire SDK 26`** (nov/2008).

---

## 1. Pré-requisitos Críticos, Sistema Obscuro, Localização e Classic (10.0–10.4)

Itens frequentemente esquecidos que quebram rotas de instalação limpa ou migração do Mac OS 9:

| OS | Nome Oficial | Subcategoria | Data / Versão | Pré-req / Notas | Fonte de Confirmação |
|---|---|---|---|---|---|
| `10.0` | **Software Update 1.3.1** (`SoftwareUpdate131.pkg`) | Sistema | 2001-04-13 / v1.3.1 | **Pré-req obrigatório** antes de instalar o `10.0.1` no Cheetah `4K78`. | [CNET](https://www.cnet.com/tech/computing/mac-os-x-10-0-1-is-out-its-build-4l13-software-update-epson-drivers-amp-darwin-updates-also-out/) · [TIL n75125](https://til-2001.mirror.kb1max.com/techinfo.nsf/artnum/n75125/) |
| `10.0` | **Mac OS X Web Sharing Update 1.0** | Segurança | 2001 / v1.0 | Atualiza Apache 1.3.19, `mod_hfs_apple`, OpenSSH 2.9p2 e `sudo` no 10.0.4. | [Apple Support 104191](https://support.apple.com/en-my/104191) |
| `10.0` | **MRJ 2.2.5** (Mac OS Runtime for Java 2.2.5) | Java / Classic | 2001 / v2.2.5 | Correção de segurança para applets Java no Classic/OS 9. | [Apple Support 104191](https://support.apple.com/pt-br/104191) |
| `10.1` | **Installer Update 1.0** (`InstallerUpdate1-0.dmg.bin`) | Sistema | 2001-11-07 / v1.0 | **Pré-req obrigatório** antes de instalar `10.1.1` até `10.1.5`. (Distinto do pacote 10.6.8). | [Macworld](https://www.macworld.com/article/163717/update-10.html) · [TidBITS](https://tidbits.com/2001/11/19/mac-os-x-10-1-1-update-released-2/) |
| `10.1` | **Networking Update 1.0** | Sistema / Rede | 2002-06 / Build `5S66` | Patch intermediário raro que eleva o `10.1.5` de `5S60` para `5S66`. | [Apple Wiki](https://apple.fandom.com/wiki/Mac_OS_X_10.1.5) · [Green Concepts](https://www.greenconcepts.com/consulting/macosx101.html) |
| `10.1` | **iMac Update for Mac OS X (v1.0)** | Sistema / HW | 2002-06-26 / Build `5T95` | No iMac G4 de tela plana, exige Mac OS X 10.1.5 build `5T91` e instala `5T95`, conforme o SystemVersion.plist do pacote. | [Ficha Apple 120130 preservada](https://web.archive.org/web/20021010172152id_/http://docs.info.apple.com/article.html?artnum=120130) |
| `10.1` | **Repair Privileges Utility 1.1** | Utilitário | 2002-06-25 / v1.1 | Precursor avulso do "Reparar Permissões" do Disk Utility (apenas `10.1.5`, KB 106900). | [Macworld](https://www.macworld.com/article/154822/repair.html) · [Stanford](https://earthsci.stanford.edu/computing/macintosh/software/macosx10.3upgrade.php) |
| `10.1` | **AppleScript 1.8.3** | Sistema | 2002-06-24 / v1.8.3 | Atualização oficial via Software Update para `10.1` (e OS 9.1+). | [MacTech](https://www.mactech.com/2002/06/24/apple-updates-mac-os-x-applescript/) · [MacScripter](https://www.macscripter.net/t/applescript-1-8-3-mac-os-9-1-higher-os-x-puma-higher/14503) |
| `10.1` | **Mac OS X 10.1.5 Language Updates** (`Language Support Updates`) | Localização | 2002 | Pacotes de idiomas (CJK/Tier 2) para CDs originais `1Z` do 10.1. | [ChineseMac](https://chinesemac.org/pages/old/osx.html) · [Green Concepts](https://www.greenconcepts.com/consulting/macosx101.html) |
| `10.1`–`10.5` | **File Name Encoding Repair Utility (v1.0 / v1.1)** | Localização | v1.0 (2002) / v1.1 (2006-05-26) | Utilitário oficial Apple **DL355** para corrigir nomes de arquivos WorldScript→Unicode migrados do OS 8/9. | [ChineseMac](https://chinesemac.org/pages/old/osx.html) · [Ask Different](https://apple.stackexchange.com/questions/71859/how-do-i-fix-a-bad-file-name-encoding-on-an-intel-mac) |
| `10.1`–`10.2` | **Keychain First Aid 1.0** | Utilitário / Seg. | 2002-11 / v1.0 | Utilitário avulso (KB 107097) antes de ser integrado ao Keychain Access no 10.3. | [CNET](https://www.cnet.com/tech/computing/idisk-utility-keychain-first-aid-codewarrior-omnidisk-sweeper-key-xing-more/) |
| `10.2` | **Mac OS X Update (G5) 10.2.8** (`Build 6S90`) | Sistema / HW | 2003-10-03 / `6S90` | Exclusivo **Power Mac G5** (não instalar em G3/G4, que usam `6R73`). | [Apple Wiki](https://apple.fandom.com/wiki/Mac_OS_X_10.2.8_(build_6S90)) |
| `10.2` | **Mac OS X Update (Ethernet and Battery Patch) 10.2.8** | Sistema / Driver | 2003 / KB `n152615` | Patch emergencial pós-10.2.8 inicial (`6R65`) antes do re-release `6R73`. | [Apple Support Digest](https://ibneko.livejournal.com/179383.html) |
| `10.0`–`10.4` | **Mac OS 9.1 Update** | Classic (OS 9) | 2001-01-09 / v9.1 | Base mínima do Classic para o Mac OS X 10.0. | [TidBITS](https://tidbits.com/2001/01/10/mac-os-9-1-available-online-at-nearly-70-mb/) |
| `10.0`–`10.4` | **Mac OS 9.2.1 Update** | Classic (OS 9) | 2001-08-21 / v9.2.1 | **Pré-req obrigatório** antes de aplicar o `Mac OS 9.2.2 Update` (já no catálogo). | [Classic Macs Archive](https://classicmacs.sourceforge.io/downloads/update/macos9.2.1.html) |
| `10.0`–`10.4` | **CarbonLib 1.3.1 / 1.4 / 1.5 / 1.6** | Classic (OS 9) | 2001–2002 (1.6 em 2002-06-20) | Biblioteca Carbon do lado Classic; **1.6** é a versão final essencial para apps Classic. | [Pure Mac](https://www.pure-mac.com/appud.html) · [Macintosh Repository](https://www.macintoshrepository.org/17069-carbonlib) |

---

## 2. Developer Tools, Xcode, CHUD Tools e SDKs (10.0–10.5 PPC)

Categoria praticamente ausente do catálogo atual (só tínhamos `CHUD Tools 3.5.2`):

| OS | Nome Oficial | Subcategoria | Data / Versão | Pré-req / Notas | Fonte de Confirmação |
|---|---|---|---|---|---|
| `10.0` | **Mac OS X Developer Tools (March 2001)** | Dev Tools | 2001-03 | Primeira suíte de desenvolvimento do OS X 10.0. | [MacRumors](https://forums.macrumors.com/threads/the-cheetah-thread-mac-os-x-10-0.2134207/) |
| `10.1` | **Mac OS X Developer Tools (Version 10.1, September 2001)** | Dev Tools | 2001-09 / `691-3169-A` | Disco oficial de ferramentas para o Puma 10.1. | [Macintosh Repository](https://www.macintoshrepository.org/18808-apple-developer-cd-series-october-2001-) |
| `10.1` | **December 2001 Developer Tools** | Dev Tools | 2001-12 | Introduziu o AppleScript Studio no 10.1.1+. | [MacTech](http://www.mactech.com/articles/mactech/Vol.18/18.01/AppleScriptandCocoa/) |
| `10.1` | **December 2001 Developer Tools Update (ProjectBuilder & FileMerge)** | Dev Tools | 2002-02 | Patch intermediário para o pacote de dez/2001. | [CNET](https://www.cnet.com/tech/computing/new-amp-noteworthy-golive-tenon-itools-dev-tools-update/) |
| `10.1` | **April 2002 Developer Tools (Public Beta Seed)** | Dev Tools | 2002-04-30 | Última suíte Dev Tools para `10.1.x`. | [Inessential](https://inessential.com/archive.html) |
| `10.2` | **July 2002 Developer Tools** | Dev Tools | 2002-07 | Migrou o Jaguar para `gcc 3.1`. | [Apple Repair Manuals](http://www.applerepairmanuals.com/the_manuals_are_in_here/Developer_Tools_10.2.pdf) |
| `10.2` | **December 2002 Mac OS X Developer Tools** | Dev Tools | 2002-12 | Versão final do Project Builder (`2.1`) no 10.2. | [Wikipedia](https://en.wikipedia.org/wiki/Project_Builder) |
| `10.2` | **August 2003 gcc 3.3 Updater** | Dev Tools | 2003-08 | Otimizações `gcc 3.3` para PowerPC 970 (G5) sobre o Dec 2002 Dev Tools. | [CNET](https://www.cnet.com/tech/computing/apple-posts-new-developer-tools-gcc-3-3-for-g5-development/) |
| `10.3` | **Xcode 1.0 / 1.1 / 1.2 / 1.5** | Xcode | 2003-09 a 2004-08 | Linha completa do Xcode para Panther (`1.5` é a final do 10.3). | [Wikipedia: Xcode](https://en.wikipedia.org/wiki/Xcode) |
| `10.3` | **November 2004 gcc 3.3 Updater** | Dev Tools | 2004-11 / Build `1671` | Patch crítico de geração de código para `Xcode 1.5` no Panther. | [MacPorts Ticket #2554](https://trac.macports.org/ticket/2554) |
| `10.4` | **Xcode 2.0 / 2.1 / 2.2 / 2.2.1 / 2.3 / 2.4 / 2.4.1 / 2.5** | Xcode | 2005-04 a 2007-10-30 | Linha completa do Xcode para Tiger (`2.5` é a final do 10.4; roda também no 10.5). | [Wikipedia: Xcode](https://en.wikipedia.org/wiki/Xcode) |
| `10.5` | **Xcode 3.0 / 3.1 / 3.1.1 / 3.1.2 / 3.1.3 / 3.1.4** | Xcode | 2007-10 a 2009-07-15 | **`Xcode 3.1.4` (Build 1203)** é o último Xcode da história para Leopard e PowerPC. | [Wikipedia: Xcode](https://en.wikipedia.org/wiki/Xcode) · [MacRumors](https://forums.macrumors.com/threads/developing-for-tiger-and-leopard-powerpc-a-devlog.2383838/) |
| `10.2`–`10.5` | **CHUD Tools 2.5.3 / 3.0 / 3.0.1 / 4.0.2 / 4.1.0 / 4.2.3 / 4.4.2 / 4.4.3 / 4.5 / 4.6.1 / 4.6.2** | CHUD | 2003–2009 | Ferramentas de profiling/hardware (Shark, contadores G4/G5). **`4.6.2`** (2009-09-12, 34.7 MB) é a final para 10.5 PPC. *(3.5.2 já está no catálogo).* | [CNET](https://www.cnet.com/tech/computing/utilities-updates-apple-chud-tools-4-0-2-virex-7-dat-050105-safer-workstation-1-0-more/) · [Apponic](https://apple-chud-tools.apponic.com/mac/) · [MacRumors](https://forums.macrumors.com/threads/vnc-server-for-powerpc.2278991/) |
| `10.4` | **Core Audio SDK 1.4.3** | SDK | 10.4 era | SDK oficial de Audio Units / Core Audio para Tiger. | [Leopard ADC Mirror](https://leopard-adc.pepas.com/documentation/MusicAudio/Conceptual/AudioUnitProgrammingGuide/AQuickTouroftheCoreAudioSDK/AQuickTouroftheCoreAudioSDK.html) |
| `10.4`–`10.5` | **FireWire SDK 24 / 25 / 26** | SDK | 2007-07 a 2008-11-05 | `SDK 24` (`firewiresdk24.dmg`) trazia fix `AppleFWAudio-2.0.1`; **`SDK 26`** é o final oficial. | [CNET](https://www.cnet.com/tech/computing/mac-os-x-10-4-10-9-fix-for-firewire-audio-interface-issues-sound-input-issues-fixes/) · [Low End Mac](https://lowendmac.com/2023/a-forgotten-gem-apple-firewire-sdk/) |
| `10.4` | **Dashcode Beta for Mac OS X 10.4 Tiger** | Dev Tools | 2006/2007 | IDE oficial da Apple para criar Dashboard Widgets no Tiger. | [MacCast](https://www.maccast.com/2007/01/03/dashcode-beta-for-mac-os-x-104-tiger/) |
| `10.3` | **Java 1.4.2 Developer Preview 1 / Update 1 DP 2** | SDK / Java | 2003-11 / 2004 | Previews oficiais de desenvolvedor para Java 1.4.2 no Panther. | [ibiblio](https://www.ibiblio.org/java/2003november.html) · [Mozilla Bugzilla](https://bugzilla.mozilla.org/show_bug.cgi?id=osxjava1.4) |

---

## 3. iWork '09 (PPC), AppleWorks 6 e QuickTime Add-ons / Reinstallers

*(Já estão no catálogo SWCDN: `Keynote 1.1.1`, `2.0.2`, `3.0.1v2`, `3.0.2`, `4.0.4`, `Pages 1.0.2`, `2.0.1v2`, `2.0.2`, `3.0.3`, `Numbers 1.0.3`. Abaixo estão **apenas os novos**.)*

| OS | Nome Oficial | Subcategoria | Data / Versão | Pré-req / Notas | Fonte de Confirmação |
|---|---|---|---|---|---|
| `10.5` | **iWork 09 9.0.1** (`iWork '09 Update 1`) | iWork | 2009 / v9.0.1 | Primeiro updater unificado do iWork '09 (10.5.6+, 42.75 MB). | [Apple Support 106639](https://support.apple.com/en-us/106639) |
| `10.5` | **iWork '09 Update 2** (`iWork 9.0.2`) | iWork | 2009-05-28 / v9.0.2 | Updater intermediário para iWork '09 (10.5.6+). | [Apfeltalk](https://www.apfeltalk.de/community/threads/iwork-09-update-2-verfuegbar.231630/) |
| `10.4.11`–`10.5` | **iWork '09 Update 3** (`iWork 9.0.3`) | iWork | 2009-09-28 / v9.0.3 | 59.62 MB; suporta `10.4.11` ou `10.5.6+`. | [AppleInsider](https://appleinsider.com/articles/09/09/28/apple_addresses_numerous_issues_with_iwork_09_9_0_3_update) |
| `10.5` | **iWork 9.0.4** (`iWork '09 Update 4`) | iWork | 2010-08-26 / v9.0.4 | Adicionou exportação ePub no Pages; compatível com Leopard PPC (`10.5.6+`). | [Wikipedia: iWork](https://en.wikipedia.org/wiki/IWork) |
| `10.5` | **iWork Update 5** (`iWork 9.0.5`) | iWork | 2011-01-05 / v9.0.5 | **ÚLTIMO iWork '09 compatível com PowerPC / Leopard** (67 MB; G4 500 MHz+/G5). | [The Loop](https://loopinsight.com/2011/01/05/apple-releases-iwork-update-5/) · [Macintosh Repository](https://www.macintoshrepository.org/13568-iwork-05-06-08-09-) |
| `10.2`–`10.5` | **Intermediários iWork '05/'08 ausentes:** `Keynote 1.1 Update`, `Keynote 2.0.1`, `Pages 1.0.1`, `Keynote 4.0.1/4.0.2/4.0.3`, `Pages 3.0.1/3.0.2`, `Numbers 1.0.1/1.0.2` | iWork | 2003–2008 | Histórico de versões delta anteriores aos finais já no SWCDN (`Keynote 4.0.3` exige `4.0.2`). | [TidBITS](https://tidbits.com/2005/03/21/pages-1-0-1-and-keynote-2-0-1-updates-released/) · [CNET](https://www.cnet.com/tech/computing/apple-updates-iwork-apps-keynote-4-0-2-pages-3-0-2-numbers-1-0-2/) · [iClarified](https://www.iclarified.com/897/apple-keynote-403-update-posted) |
| `10.1`–`10.5` | **AppleWorks 6.2.2 / 6.2.4 / 6.2.7 Update / 6.2.9 for Mac OS X** | AppleWorks | 2001-12 a 2004-01-14 | **`6.2.9`** (16 MB; pacote combinado `6.2.8` OS 8/9 + `6.2.9` OS X) é a versão final oficial. | [TidBITS](https://tidbits.com/2004/01/19/appleworks-updates-span-platforms/) · [Macworld](https://www.macworld.com/article/169481/appleworks-10.html) |
| `10.1`–`10.5` | **QuickTime Broadcaster 1.0 / 1.0.1 / 1.5 / 1.5.1 / 1.5.2 / 1.5.3** | QuickTime Add-on | 2002-07 a 2009-01-27 | App oficial gratuito de transmissão ao vivo; **`1.5.3`** (1.1 MB, G3 400+, 10.4.10+/10.5) é o final. | [Apple Support PL171](https://support.apple.com/en-my/docs/software/pl171) · [Apple Wiki](https://apple.fandom.com/wiki/QuickTime_Broadcaster) |
| `10.1`–`10.2` | **QuickTime 6.3 + 3GPP** (componente 3GPP avulso) | QuickTime Add-on | 2003-06-03 / v6.3 | Add-on separado no Software Update para `.3gp`, `.amr` e H.263. | [Apple Developer](https://developer.apple.com/library/archive/documentation/QuickTime/QT6_3/Chap1/QT6WhatsNew.html) · [TidBITS](https://tidbits.com/2003/06/09/quicktime-6-3-adds-3gpp-improves-iapp-support-2/) |
| `10.2` | **QuickTime for Java 6.4** | QuickTime Add-on | 2003-10-24 / v6.4 | Patch separado de compatibilidade QT 6.4 + Java no Jaguar `10.2.5–10.2.8`. | [CNET](https://www.cnet.com/tech/computing/utilities-updates-apple-quicktime-for-javai-12-6-4-apple-keynote-1-1-1-pgp-8-0-3-more/) |
| `10.2`–`10.4` | **QuickTime MPEG-2 Playback Component (6.3 / 6.4)** | QuickTime Add-on | 2003–2006 | Componente comercial pago (DMG dual-flavor 6.3/6.4); nunca distribuído via Software Update. | [Apple Discussions 679004](https://discussions.apple.com/thread/679004) |
| `10.2`–`10.4` | **QuickTime Reinstallers Oficiais:** `6.3 Reinstaller`, `6.4 Reinstaller 1.0`, `6.5.2 Reinstaller (for QT 7.0/7.0.1 — 10.3.9 only)`, `7.0.1 Reinstaller (for QT 7.0.3)`, `7.0.1 Reinstaller for QuickTime 7.0.4` | QuickTime Add-on | 2003–2006 | Utilitários oficiais de downgrade da Apple (especialmente famosos para contornar travamentos do QT 7.0.4 em Power Mac G5 Dual-Core). | [Digital Rebellion](https://www.digitalrebellion.com/blog/posts/list_of_quicktime_downloads) · [TidBITS](https://tidbits.com/2006/01/16/itunes-6-0-2-and-quicktime-7-0-4-released/) · [CNET](https://www.cnet.com/tech/computing/quicktime-7-0-4-5-repeated-freezes-on-dual-core-g5s-problems-saving-embedded-media-export-issues-more/) |

---

## 4. Hardware PowerPC, Firmwares (Boot ROM / Óptico / Periféricos) e AirPort/iPod

| OS | Nome Oficial | Subcategoria | Data / Versão | Hardware Alvo / Notas | Fonte de Confirmação |
|---|---|---|---|---|---|
| `10.0`–`10.4` | **Boot ROMs pré-OS X / OS 9 obrigatórios:** `iMac Firmware Update 1.2` (Tray G3), `iMac G3 Slot-Loading 4.1.9`, `iBook G3 Clamshell 4.1.7`, `PowerBook G3 Pismo 2.7 / 4.1.8`, `PowerBook G4 Titanium 4.2.9`, `Power Mac G3 B&W 1.1 / 1.2`, `Power Mac G4 AGP 2.4 / 4.2.8`, `Power Mac G4 Cube 4.1.9`, `Power Mac G4 MDD FW400 4.4.8` | Firmware (Boot ROM) | 1999–2002 | **Executados via Mac OS 9** antes de instalar/rodar OS X 10.0–10.5. | [MacRumors PPC Boot ROM Thread](https://forums.macrumors.com/threads/powerpc-mac-firmware-boot-rom-updates.2285855/) · [CNET](https://www.cnet.com/tech/computing/apple-firmware-updates-for-desktop-macs-improve-os-x-performance/) |
| `10.2`–`10.4` | **Power Mac G5 Boot ROMs:** `5.1.4` (2003), `Uniprocessor 5.1.5f1 / 5.1.5f2` (2004), `(June 2004) 5.1.8f7`, `(Late 2004 1.8GHz SP) 1.0` (builds 10.3.9 e 10.4.3) e `v1.1` (mar/2006) | Firmware (Boot ROM) | 2003–2006 | Corrigem sono, ventoinhas e travamento após 2h de inatividade no G5 SP Late 2004. | [MacRumors](https://forums.macrumors.com/threads/powerpc-mac-firmware-boot-rom-updates.2285855/) · [CNET](https://www.cnet.com/tech/computing/apple-releases-power-mac-g5-uniprocessor-firmware-fixes-no-sleeping-issue/) |
| `10.2`–`10.3` | **Fan Control Update 1.0** | Firmware / Térmico | 2004-03-17 | Curva térmica/ventoinhas do Power Mac G5 (10.2.7/10.2.8/10.3). | [CNET](https://www.cnet.com/tech/computing/apple-issues-g5-fan-control-update-for-os-x-10-2-7-and-10-2-8/) |
| `10.2`–`10.5` | **Gráficos PPC:** `Graphics Driver Update 1.0` (10.2.8), `iBook G4 Graphics Updater 1.0` (10.3/10.4), `Nvidia Graphics Firmware Updater 1.0 / FCode flasher 1.1` (10.2/10.3), `Leopard Graphics Update 1.0` (10.5.2) | Vídeo / GPU | 2003–2008 | Patches pontuais de vídeo ATI/NVIDIA para modelos PPC. | [Apple Support 106458](https://support.apple.com/en-ph/106458) · [CNET](https://www.cnet.com/tech/computing/leopard-graphics-update-troubles-unable-to-save-large-files-distortion/) |
| `10.1`–`10.5` | **Ópticos (SuperDrive PPC):** `Apple iMac SuperDrive Update 1.0` (A227), `Power Mac SuperDrive Update 1.0` (Quicksilver 2002), `Apple SuperDrive (Matshita UJ-835) Firmware Update 2.0` (jun/2006) | Óptico | 2002–2006 | Firmwares confirmados para SuperDrives de Macs PowerPC. | [512 Pixels](https://512pixels.net/2018/05/kbase-article-of-the-week-power-mac-superdrive-update-1-0/) · [MacRumors](https://forums.macrumors.com/threads/powerpc-mac-firmware-boot-rom-updates.2285855/) |
| `10.3`–`10.4` | **PowerBook (15") Battery Update 1.0 / Battery Update 1.1** | Bateria | Jan–Mar 2006 | Recupera baterias de PowerBook G4 15" Alumínio (10.3.9 ou 10.4.3+). | [CNET](https://www.cnet.com/tech/computing/apple-releases-powerbook-15-battery-update-1-0/) · [Macworld](https://www.macworld.com/article/179176/powerbook-38.html) |
| `10.2`–`10.5` | **Bluetooth & Entrada:** `Bluetooth Updater 1.3.3 / 1.3.4` (10.2.8), `Bluetooth Software 1.5` (10.3), `Bluetooth Firmware Updater 1.1 / 1.2` (10.3–10.5 PPC), `Wireless Keyboard/Mouse Software 1.1` (`2Z691-4661-A`), `Aluminum Keyboard Firmware Update 1.1` (10.5.8), `Wireless Mouse Software Update 1.0` (Magic Mouse no 10.5.8 PPC!) | Periféricos | 2003–2009 | Destaque: Magic Mouse tem suporte oficial Universal no Leopard `10.5.8`. | [Apple Support 106464](https://support.apple.com/en-us/106464) · [Apple Support 106678](https://support.apple.com/en-us/106678) · [MacUpdate](https://wireless-mouse-software-update.macupdate.com/) |
| `10.2`–`10.4` | **Áudio / Vídeo / Telefonia:** `FireWire Audio Driver Update 1.0.8`, `iSight Firmware Update 1.0.2 / 1.0.3`, `iTunes Phone Driver 1.1` (Motorola ROKR E1, 10.3.9) | Drivers / FW | 2004–2005 | Drivers e firmwares raros de periféricos FireWire/USB. | [MacRumors](https://www.macrumors.com/2004/02/19/isight-1-0-2-firmware-update/) · [Macworld](https://www.macworld.com/article/175283/isight-3.html) |
| `10.1`–`10.5` | **AirPort (Software & Base Station FW):** `AirPort 2.0 / 2.0.2 / 2.0.4 / 2.0.5 / 3.0.4` (10.1), `3.1 / 3.1.1 / 3.2 / 3.3.1 / 3.4.1 / 3.4.2`, `AirPort Card Update 2004-08-31 (3.4.3)`, `AirPort 4.1 / 4.2` (WPA2 no 10.3.9), `AirPort Extreme Driver Update 2005-001`, `AirPort Update 2006-001`, `AirPort Extreme Update 2007-001 / 2007-002`, `AirPort Utility 5.3.2` (último do 10.4), Base Station FW `4.0.8 / 5.3 / 5.4 / 5.5.1 / 5.7 / 6.1.1 / 6.3 / 7.1 / 7.2.1` | Rede / AirPort | 2001–2008 | Cobertura completa de placas AirPort/Extreme e estações base gerenciadas via PPC. | [Apple Support 104190](https://support.apple.com/en-au/104190) · [Macintosh Repository](https://www.macintoshrepository.org/88705-airport-utility-5-3-2-for-mac-os-x-10-4-tiger) |
| `10.1`–`10.4` | **iPod Software / Updaters:** `iPod Software 1.3 / 1.3.1 / 2.0.1 / 2.1` (10.2) e série datada `iPod Updater 2004-04-28` até **`2006-06-28`** (final antes do iTunes 7) | iPod | 2003–2006-06 | Série completa de restauradores/firmwares de iPod FireWire/USB. | [Apple Support 106624](https://support.apple.com/en-us/106624) · [MacRumors](https://forums.macrumors.com/threads/software-updates-for-mac-os-x-10-1-10-2-and-10-3.1546655/) |

---

## 5. Impressoras Leopard, Camera RAW, Utilitários, Sync e Hotfixes (10.1–10.5)

*(Já estão no SWCDN: `Canon Printer Driver 1.1` e `HP Printer Driver 1.1.1`. Abaixo estão os novos.)*

| OS | Nome Oficial | Subcategoria | Data / Versão | Pré-req / Notas | Fonte de Confirmação |
|---|---|---|---|---|---|
| `10.5` | **Epson Printer Driver 1.1** (672 MB), **Lexmark Printer Driver 1.1** (71 MB), **Brother Printer Driver 1.1** (54.5 MB), **Samsung Printer Driver 1.1** (25 MB) | Impressoras | v1.1 (`10.5.3+`) | Pacotes oficiais Apple para Leopard que completam o conjunto junto a Canon/HP. | [Apple Support 106795](https://support.apple.com/en-us/106795) · [106901](https://support.apple.com/en-us/106901) · [106850](https://support.apple.com/en-us/106850) · [106849](https://support.apple.com/en-us/106849) |
| `10.4`–`10.5` | **Digital Camera RAW Support Update 1.0.1** (10.4) e **Digital Camera RAW Compatibility Update 2.0 / 2.1 / 2.2 / 2.3 / 2.4 / 2.5 / 2.6 / 2.7** | Camera RAW | 2006-11 a 2009-12-16 | Série completa para iPhoto/Aperture no Tiger/Leopard (`2.6` também corrige `CVE-2009-1728`). | [Macworld](https://www.macworld.com/article/182393/raw-9.html) · [GFI 2010](https://www.gfi.com/lannetscan/macfullreport2010.asp) |
| `10.1`–`10.5` | **Sync / .Mac / MobileMe:** `Apple iDisk Utility 1.0.1`, `iSync 1.0 / 1.1 / 1.2.1 / 1.3 / 1.4 / 1.5 / 2.1`, `iSync Palm Conduit 1.1 / 1.2`, `Backup 3.1`, `MobileMe Backup v3.2` (2010), `Mac OS X Update For MobileMe v1.1` (10.5.4) | Utilitário / Sync | 2002–2010 | Inclui utilitários legados de Palm OS e último Backup 3.2 compatível com PPC. | [Wikipedia: iSync](https://en.wikipedia.org/wiki/ISync) · [Engadget](https://www.engadget.com/2010-04-14-apple-releases-backup-3-2.html) |
| `10.3`–`10.5` | **Sistema / Rede / Migração:** `Daylight Saving Time Update 1.0` (10.3.9 & 10.4.8), `WWAN Support Update 1.0` (10.4), `DVD or CD Sharing Setup Update v1.0` & `Migration and DVD/CD Sharing Update 1.1` (10.4/10.5), `Time Machine and AirPort Update 1.0` (10.5.2), `Mail Update 1.0` (10.5.6 — hotfix de 58 MB!) | Hotfix / Rede | 2007–2008 | Hotfixes oficiais críticos e compartilhamento de drive óptico para MacBook Air. | [Apple Support 106729](https://support.apple.com/en-us/106729) · [MacRumors](https://www.macrumors.com/2008/12/22/apple-releases-mail-update-1-0/) |
| `10.1`–`10.5` | **Apps / X11 / ARD:** `DVD Player 3.0.1 / 3.1.1 / 4.6 / 4.6.1`, `iCal 1.5.5`, `iChat AV 2.1 Update`, `X11 for Mac OS X 1.0` (10.3) & `X11 Update 2006 (1.1.3)` (10.4), `Apple Remote Desktop 1.2.4 / 2.2 / 3.2 / 3.3.1 Client`, `Compatibility Update for QuickTime 7.2 (1.0)` | Apps | 2001–2009 | Patches avulsos de apps nativos, X11 e cliente ARD. | [Apple Support 106543](https://support.apple.com/en-us/106543) · [106454](https://support.apple.com/en-jo/106454) · [GFI 2010](https://www.gfi.com/lannetscan/macfullreport2010.asp) |
| `10.3`–`10.5` | **Java Histórico Completo:** `Java 3D & JAI Update 1.0` (10.3), `Java for Mac OS X 10.3 Update 5` (final Panther + DST 2007), `Java 1.3.1 & 1.4.2 Release 2` (10.4), `J2SE 5.0 Release 1 / 3 / 4` (10.4), `Java 10.4 Release 5–9`, `Java 10.5 Update 2–10` | Java | 2003–2011 | Completar os intermediários/finais que ainda faltem em `10.3`–`10.5`. | [MuchSoft](https://muchsoft.com/java/macosxjavaversions.html) · [CNET](https://www.cnet.com/tech/computing/java-for-mac-os-x-10-3-update-5-available-resolves-java-app-launching-issues/) |

---

## 6. ProKit, Pro Applications Updates e iLife (Deltas Ausentes do SWCDN)

*(A maior parte dos ProApps/iLife finais já está no nosso SWCDN de 352 itens; abaixo estão os **pacotes de suporte/framework** e **finais mais novos** que ficaram de fora.)*

| OS | Nome Oficial | Subcategoria | Data / Versão | Pré-req / Notas | Fonte de Confirmação |
|---|---|---|---|---|---|
| `10.3`–`10.5` | **Pro Application Support 3.0 / 3.1** (10.3.9 & 10.4), **4.0 / 4.0.1 / 4.0.2** (10.4/10.5) e **ProKit 4.5 / 5.0 / 5.1** (10.5 — mar/2010) | ProKit | 2005–2010 | Frameworks UI compartilhados obrigatórios para Final Cut Studio, Logic Studio e Aperture. | [CNET](https://www.cnet.com/tech/computing/apple-releases-pro-application-support-3-0-for-mac-os-x-10-4-and-mac-os-x-10-3-9/) · [Macworld](https://www.macworld.com/article/199293/prokit.html) · [iMasters](https://imasters.com.br/noticia/apple-libera-prokit-51-para-mac-os-x-105-leopard) |
| `10.4`–`10.5` | **Pro Applications Update:** `2005-01 (1.1)`, `2005-02`, `2006-01`, `2006-02`, `2007-01`, `2007-02`, `2008-01`, `2008-02`, `2008-04`, `2008-05` | ProKit / Bundle | 2005–2008-12 | Pacotes guarda-chuva (ex.: `2008-02` traz FCP 6.0.4; `2008-05` traz Color 1.0.4). | [GFI 2010](https://www.gfi.com/lannetscan/macfullreport2010.asp) · [Digital Rebellion](https://www.digitalrebellion.com/blog/posts/pro_applications_update_200802_aka_fcp_6.0.4) |
| `10.4`–`10.5` | **Apple ProRes QuickTime Decoder 1.0** | Codec | 2008-08-28 / v1.0 | Decodificador gratuito de 369 KB para reproduzir ProRes 422 sem Pro Apps instalados. | [DVXuser](https://www.dvxuser.com/threads/apple-releases-prores-quicktime-decoder-1-0.145443/) |
| `10.4`–`10.5` | **Final Cut Pro Update 6.0.6** (nosso SWCDN parou no `6.0.5`), **Final Cut Express 2.0.3 / 3.0.1 / 3.5.1 / 4.0.1** | ProApp | 2005–2009-06 | `FCP 6.0.6` e `FCE 4.0.1` são os últimos compatíveis com PowerPC/Leopard. | [GFI 2010](https://www.gfi.com/lannetscan/macfullreport2010.asp) · [MacRumors](https://www.macrumors.com/2008/08/29/apple-releases-final-cut-express-update-4-0-1/) |
| `10.1`–`10.5` | **iLife ausentes do SWCDN:** `iDVD 2.1 Update`, `iLife Support 8.1 / 8.2 / 9.0.3` (temos `8.3.1` e `9.0.4`), `GarageBand Jam Pack Voices Update 1.0.1`, `GarageBand Instruments and Apple Loops 1.0` | iLife | 2002–2009 | Complementos de suporte e conteúdo do iLife '06/'08/'09. | [CNET](https://www.cnet.com/tech/computing/ilife-support-8-2-released-tiger-and-leopard/) · [GFI 2007](https://www.gfi.com/lannetscan/macfullreport2007.asp) |

---

## 7. Roteiro Sugerido para a Etapa 2 (Execução com Claude Opus)

1. **Prioridade Alta (Rota Limpa & Essenciais PPC):**
   - Buscar links verificados para: `Software Update 1.3.1` (10.0), `Installer Update 1.0` (10.1), `Repair Privileges Utility 1.1` (10.1.5), `Mac OS 9.1` & `9.2.1`, `CarbonLib 1.6`, `Daylight Saving Time Update 1.0` (10.3.9/10.4.8), `Java for Mac OS X 10.3 Update 5`, `Mail Update 1.0` (10.5.6), `Xcode 1.5` + `Nov 2004 gcc 3.3 Updater`, `Xcode 2.5`, `Xcode 3.1.4`, `CHUD 4.6.2`, `iWork Update 5 (9.0.5)`, `AppleWorks 6.2.9`, `ProKit 5.1`, `FCP 6.0.6` e `Digital Camera RAW Compatibility Update 2.7`.
2. **Prioridade Média (Hardware, Firmwares & Periféricos):**
   - Boot ROMs PPC (`Power Mac G4/G5`, `iMac`, `iBook`, `PowerBook`), `SuperDrive UJ-835 FW 2.0`, `Battery Update 1.1`, `Bluetooth FW 1.2`, `Wireless Mouse Software Update 1.0`, `AirPort Utility 5.3.2` e impressoras Leopard (`Epson/Lexmark/Brother/Samsung 1.1`).
3. **Prioridade Histórica / Preservação Completa:**
   - Demais intermediários de `Dev Tools`, `CHUD`, `iWork`, `QuickTime Broadcaster`, `QuickTime Reinstallers`, `iPod Updaters` e `File Name Encoding Repair Utility v1.1`.
4. **Validação Obrigatória pós-edição:**
   - Rodar `python scripts/build_unified_catalog.py`, `python -m unittest discover -s tests` e `python app/baixador_macosx_ppc.py --dry-run`.
