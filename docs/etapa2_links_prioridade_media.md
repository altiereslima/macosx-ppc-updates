# Etapa 2 — Caça de Links, Filenames e Checksums (Prioridade Média)

**Data:** 2026-12-24  
**Base:** Seção 7 (Prioridade Média) de `docs/auditoria_nomes_descobertos.md`  
**Status:** Coleta de URLs verbatim, nomes exatos de arquivo e hashes concluída; **validação ao vivo `HTTP 200` + extração dos links `.dmg` por trás dos botões "Download" das páginas `support.apple.com/en-us/...` deve ser executada localmente pelo Opus** antes de promover qualquer item para `catalog/*.yaml`.

---

## 1. Boot ROMs PowerPC — 12 Links Oficiais `download.info.apple.com` (Verbatim)

| Item | Hardware Alvo PPC | Arquivo Exato | URL Oficial Apple (Verbatim) | Mirror / SHA-1 & Notas |
|---|---|---|---|---|
| **Power Mac G5 Firmware Update 5.1.4** | Power Mac G5 (2003) | `G5FirmwareUpdate.dmg` | `https://download.info.apple.com/Mac_OS_X/061-0869.20031215.5g5G3/G5FirmwareUpdate.dmg` | Mac OS X (~1,3 MB). |
| **Power Mac G5 Uniprocessor 5.1.5 f2** | Power Mac G5 SP (2003–Mid 2004) | `PMG5UniFWU5.1.5f2.dmg` | `https://download.info.apple.com/Mac_OS_X/061-1469.20040927.MG5fW2/PMG5UniFWU5.1.5f2.dmg` | Mac OS X; apenas modelos Single Processor. |
| **Power Mac G5 (June 2004) 5.1.8f7** | Power Mac G5 (June 2004) | `G5FWUpdater.dmg` | `https://download.info.apple.com/Mac_OS_X/061-1487.20041117.fKPG5/G5FWUpdater.dmg` | Exige Mac OS X 10.3.5+ (~1,2 MB). |
| **Power Mac G5 (Late 2004 1.8GHz SP) 1.0 (10.3.9)** | Power Mac G5 1.8 GHz SP (Late 2004) | `PMG5FirmwareUpdate10.3.dmg` | `https://download.info.apple.com/Mac_OS_X/061-2212.20051114.pmg539/PMG5FirmwareUpdate10.3.dmg` | Específico para `10.3.9`. |
| **Power Mac G5 (Late 2004 1.8GHz SP) 1.0 (10.4.3)** | Power Mac G5 1.8 GHz SP (Late 2004) | `PMG5FirmwareUpdate10.4.dmg` | `https://download.info.apple.com/Mac_OS_X/061-2196.20051114.PMg543/PMG5FirmwareUpdate10.4.dmg` | Substituído pela v1.1 abaixo. |
| **Power Mac G5 (Late 2004 1.8GHz SP) v1.1** | Power Mac G5 1.8 GHz SP (Late 2004) | `PMG5FirmwareUpdate10.4.dmg` | `https://download.info.apple.com/Mac_OS_X/061-2378.20060301.MUsFW/PMG5FirmwareUpdate10.4.dmg` | `10.4.3+`; corrige travamento após 2h de inatividade. |
| **Power Mac G4 (AGP Sawtooth) 4.2.8** | Power Mac G4 AGP | `G4_FW_Update_4.2.8.smi.bin` | `http://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/English-North_American/Macintosh/Power_Mac_G4/G4_FW_Update_4.2.8.smi.bin` | Rodar no Mac OS 9.1–9.2. Mirror MR: `https://www.macintoshrepository.org/28556-powermac-g4-firmware-update-4-2-8` (SHA-1 `.smi.sit`: `fe07f3ad17454436a5e16b64c61207aff9739b41`). |
| **Power Mac G4 Cube 4.1.9** | Power Mac G4 Cube | `G4_Cube_FWUpdate_4.1.9.smi.bin` | `http://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/English-North_American/Macintosh/G4_Cube/G4_Cube_FWUpdate_4.1.9.smi.bin` | Rodar no Mac OS 9.1+. |
| **iMac G3 (Slot-Loading) 4.1.9** | iMac G3 Slot-Loading | `iMac_FWUpdate_4.1.9.smi.bin` | `http://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/English-North_American/Macintosh/iMac/iMac_FWUpdate_4.1.9.smi.bin` | Rodar no Mac OS 9.1–9.2. Mirror MR: `https://www.macintoshrepository.org/24108-imac-g3-firmware-update-4-1-9?ns=1` (SHA-1 `3cc243aaa58633b6640c8e1bd260282bb0f63231`). |
| **iMac Firmware Update 1.2 (Tray-Loading)** | iMac G3 Tray-Loading | `iMac_FirmwareUpdate_1.2.smi.bin` | `https://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/English-North_American/Macintosh/iMac/iMac_FirmwareUpdate_1.2.smi.bin` | OS 8.1–9.2. Mirrors: `https://www.macintoshrepository.org/29632-imac-firmware-update-1-2` (SHA-1 `960be053f3721343667b0159f111b831f8a78164`) e `http://dosdude1.com/files/macstuff/firmwareupdates/`. |
| **iBook G3 (Clamshell) 4.1.7** | iBook G3 Clamshell | `iBook_FWUpdate_4.1.7.smi.bin` | `http://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/English-North_American/Macintosh/iBook/iBook_FWUpdate_4.1.7.smi.bin` | OS 9.1–9.2.2. Mirrors: `https://www.macintoshrepository.org/34363-ibook-g3-clamshell-firmware-update-4-1-7` (SHA-1 `a3c3ab825a778cca322a93d3887d844cfcb37143`) e `http://dosdude1.com/files/macstuff/firmwareupdates/`. |
| **PowerBook G4 (Titanium) 4.2.9** | PowerBook G4 Titanium 550–667 MHz | `PBook_FWUpdate_4.2.9.smi.bin` | `http://download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/English-North_American/Macintosh/PowerBook/PBook_FWUpdate_4.2.9.smi.bin` | OS 9.1–9.2. Mirrors: `https://www.macintoshrepository.org/35685-powerbook-g4-firmware-update-4-2-9-titanium-550mhz-667mhz-` (SHA-1 `89169deda899609b2313d4c4d18bded4f4e196c2`) e `https://powerbook.micahgartman.com/`. |

### Boot ROMs PPC com Mirror Verificado (URL Apple truncada na fonte)
- **Power Mac G4 (FW400 MDD) Firmware Update 4.4.8** (`PMG4FWUpdate4.4.8.smi.bin` / `PMG4FirmwareUpdate-1-0--Manual-.dmg`, SHA-1 `f597efa5c06b7f3922c85218fb22b9840d815a6c`): `https://mirrors.kalleboo.com/download.info.apple.com/Apple_Support_Area/Apple_Software_Updates/English-North_American/Macintosh/Power_Mac_G4/` e `https://www.macintoshrepository.org/22023-powermac-g4-mdd-wind-tunnel-firmware-update`.
- **PowerBook G3 (Pismo) Firmware Update 4.1.8** (`PBook_FWUpdate_4.1.8.smi.bin`, SHA-1 `96cb627c45c87571b23882bdd3a6c618cce0ea70`): `https://www.macintoshrepository.org/33955-powerbook-firmware-update-4-1-8` e `https://powerbook.micahgartman.com/`.

---

## 2. Periféricos, Óptico, Bateria, Bluetooth e AirPort (PPC / Universal)

| Item | OS / Hardware | Arquivo Exato | Página Oficial Apple (Verbatim) | Mirror / Hashes & Alertas |
|---|---|---|---|---|
| **Wireless Mouse Software Update 1.0 (Leopard)** | `10.5.8` (Magic Mouse) | `WirelessMouseSoftware.dmg` (36,22 MB) | `https://support.apple.com/en-us/106465` | **ATENÇÃO:** `DL950` é do Snow Leopard `10.6+`! Usar `106465` (HT3925) e extrair o `href` do botão Download localmente. |
| **Aluminum Keyboard Firmware Update 1.1** | `10.5.8` / `10.6.2` | — (1,74 MB) | `https://support.apple.com/en-us/106678` | Universal (HT4010); extrair o `href` do botão Download localmente. |
| **AirPort Utility 5.3.2 (Tiger)** | `10.4` Tiger (final PPC) | `AirPortUtility.dmg` (9,34 MiB) | `https://support.apple.com/en-us/106877` | Mirror MR: `https://www.macintoshrepository.org/88705-airport-utility-5-3-2-for-mac-os-x-10-4-tiger` (SHA-1 `25fd82a1e498266ecef2fd29db1cfa403124db79`). |
| **Apple SuperDrive (Matshita UJ-835) FW Update 2.0** | PB G4 Alum, iMac G5, Mac mini G4 | — (7,3 MB, jun/2006) | `https://support.apple.com/kb/dl356?locale=en_CA` | **Exclusivo UJ-835 PPC** (não usar 2.1/3.0 Intel). Mirror: `https://powerbook.micahgartman.com/`. |
| **Battery Update 1.1 (15" Alum PowerBook G4)** | `10.3.9` / `10.4.3+` | — (420 KB, mar/2006) | NONE | Mirror: `https://powerbook.micahgartman.com/` (distinto do Battery Update 1.1 antigo de 144 KB). |
| **Bluetooth Firmware Update v1.2** *(+ bônus `v1.2.1`)* | `10.4`–`10.5` PPC | `BluetoothFWUpdate1.2.dmg` (1,33 MiB) | `https://support.apple.com/kb/DL354` (legado `v1.2.1`) | Mirror MR: `https://www.macintoshrepository.org/85187-bluetooth-firmware-update-v1-2-for-ppc-macs-10-4-and-10-5-` (SHA-1 `e36cf6c342dbfc783b51fa761487762a4aef25ee`). |

---

## 3. Impressoras Oficiais Leopard 10.5 (`v1.1` — 4 pacotes que faltavam no SWCDN)

Todas as 4 páginas oficiais da Apple estão **ativas** (republicadas em mar/2024) e mantêm o botão **Download** apontando para o CDN oficial da Apple (`updates.cdn-apple.com` / `download.info.apple.com`). O Opus só precisa puxar o HTML bruto de cada página localmente para extrair a URL direta `.dmg`:

| Item | OS | Tamanho Oficial Apple | Página Oficial Apple (Verbatim) | Notas / Cuidado `10.5` vs `10.6` |
|---|---|---|---|---|
| **Epson Printer Driver 1.1** | `10.5.3+` | **672 MB** | `https://support.apple.com/en-us/106795` | Provável `EPSONPrinterDrivers.dmg` (672,37 MB; MD5 ReByte `1b810b80939743a374520fb11a73d9a2`). Conferir tamanho ~672 MB (Apple reutilizou o nome em v2.7+ para 10.6+). |
| **Lexmark Printer Driver 1.1** | `10.5.3+` | **71 MB** | `https://support.apple.com/en-us/106901` | Conferir tamanho ~71 MB (não confundir com v2.5+ do 10.6). |
| **Brother Printer Driver 1.1** | `10.5.3+` | **54,5 MB** | `https://support.apple.com/en-us/106850` | Provável `BrotherPrinterDrivers.dmg` (~54,5 MB; não confundir com versão 232 MB de 10.8–10.12). |
| **Samsung Printer Driver 1.1** | `10.5.3+` | **25 MB** | `https://support.apple.com/en-us/106849` | Conferir tamanho ~25 MB (não confundir com v2.1/v2.6 de 10.6+). |

---

## 4. Roteiro Rápido para o Opus na Máquina Local

1. **Testar os 12 links `download.info.apple.com` da Seção 1** com `curl -sI` (`HTTP 200` + `Content-Length` + anti-HTML).
2. **Extrair os `.dmg` oficiais das 7 páginas `support.apple.com/en-us/...`** (`106465`, `106678`, `106877`, `106795`, `106901`, `106850`, `106849`) buscando o `href` do botão Download no HTML bruto local, validar `HTTP 200` e confirmar os tamanhos exatos (672 MB, 71 MB, 54,5 MB, 25 MB, 36,22 MB, 1,74 MB, 9,79 MB).
3. Promover somente os links validados `OK_200` para `catalog/*.yaml` e reexecutar `scripts/build_unified_catalog.py`, `unittest` e `app/baixador_macosx_ppc.py --dry-run`.
