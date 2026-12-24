# Etapa 2 — Caça de Links, Filenames e Checksums (Prioridade Histórica)

**Data:** 2026-12-24  
**Base:** Seção 7 (Prioridade Histórica / Preservação Completa) de `docs/auditoria_nomes_descobertos.md`  
**Status:** Coleta de URLs oficiais/históricas, páginas ativas migradas da Apple (`106577`, `106624`, `106553`, `106639`), mirrors de preservação, nomes exatos de arquivo e hashes concluída; **validação ao vivo `HTTP 200` + extração das URLs diretas atrás dos botões *Download* deve ser executada localmente pelo Opus** antes de promover qualquer registro para `catalog/*.yaml`.

---

## 1. QuickTime Broadcaster, Reinstallers e ProRes Decoder (10.1–10.5 PPC / Universal)

| Item | OS | Link Oficial / Histórico (Verbatim) | Arquivo, Tamanho & Hash | KB / DL ID & Notas para o Opus |
|---|---|---|---|---|
| **QuickTime Broadcaster 1.5.3** | `10.4.10+` / `10.5` (Univ./PPC) | **`https://support.apple.com/en-us/106577`** (ativa, republicada 2024-03-08) · índice: `https://support.apple.com/en-ca/docs/software/pl171` | `QuickTimeBroadcaster.dmg` (**1,03 MB**) | Último Universal/PPC (`2009-01-27`). Extrair o `.dmg` real atrás do botão *Download* em `106577`. Versões `1.0` (`2002-07-14`), `1.0.1`, `1.5` (2005), `1.5.1` e `1.5.2` sem mirror standalone indexado. |
| **QuickTime 6.3 Reinstaller** | `10.2` (PPC) | KB legado `http://www.info.apple.com/kbnum/n120255` | Filename/hash não indexados | KB `120255` (out/2003). Listado em `https://www.digitalrebellion.com/blog/posts/list_of_quicktime_downloads` (ler HTML localmente p/ extrair `href`). |
| **QuickTime 6.4 Reinstaller 1.0** | `10.2` / `10.3` (PPC) | KB legado `http://www.info.apple.com/kbnum/n152623` | Filename/hash não indexados | KB `152623` (jun/2004). Também listado na página da Digital Rebellion. |
| **QuickTime 6.5.2 Reinstaller** | `10.3.9` (PPC only) | QT 7.0: `http://www.apple.com/support/downloads/quicktime652reinstallerformac.html` · QT 7.0.1: `http://www.apple.com/support/downloads/quicktime652reinstallerforquicktime701.html` | Filename/hash não indexados | TIL `TA23172` / KB `301714` (jun/2005). **Só Panther 10.3.9** (não rebaixa QT no 10.4 Tiger). |
| **QuickTime 7.0.1 Reinstaller (p/ QT 7.0.3)** | `10.3.9` / `10.4.x` (PPC) | `http://www.apple.com/support/downloads/quicktime701reinstallerforquicktime703.html` | Filename/hash não indexados | Out/2005. Remove QT 7.0.3 e restaura QT 7.0.1. |
| **QuickTime 7.0.1 Reinstaller (p/ QT 7.0.4)** | `10.3.9` / `10.4.x` (PPC) | `http://www.apple.com/support/downloads/quicktime701reinstallerforquicktime704.html` | Filename/hash não indexados | Jan/2006. Famoso p/ contornar travamentos do QT 7.0.4 em Power Mac G5 Dual-Core. |
| **Apple ProRes QuickTime Decoder 1.0 (Mac)** | `10.4` / `10.5` (Univ./PPC) | Legado `http://www.apple.com/support/downloads/appleproresquicktimedecoder10formac.html` | Filename/hash não indexados (~369 KB no briefing; confirmar ao vivo) | `2008-08-28`. Excluir variante Windows. Não necessário se Final Cut Studio 2 já estiver instalado. |

---

## 2. Utilitário de Encoding, iPod Updaters e iWork '09 (9.0.1–9.0.4)

| Item | OS | Link Oficial / Mirror (Verbatim) | Arquivo, Tamanho & Hash | Notas / Alertas |
|---|---|---|---|---|
| **File Name Encoding Repair Utility v1.1** | `10.1`–`10.5` (Univ./PPC) | Histórico `https://support.apple.com/kb/DL355?locale=en_US` · terceiros: `https://rebyte.me/it/apple/40218/file-108175/` | `FileNameEncodingRepair.dmg` (**78,22 KB**), MD5 `7d99a523752703b140fd6a49e0376205` | **`DL355`**, atualizado em `2006-05-26` (página antiga da Apple exibia "v1.0"). Bundle ID `com.apple.FileNameEncodingRepair`. Sem mirror em `archive.org`/MG/MR. |
| **iPod Updater 2006-06-28 (Mac)** | `10.3.9`–`10.4.6` (PPC) | **`https://support.apple.com/en-us/106624`** (ativa, migrada 2024-03-08) | `ipod20060628.dmg` (**49 MB**) | **Final standalone antes do iTunes 7.** **Atenção:** não confundir com `https://support.apple.com/en-us/106471` (Windows). |
| **iPod Updater 2006-01-10** | `10.3.9+` (PPC) | **`https://support.apple.com/en-us/106553`** (ativa, migrada 2024-03-08) | `iPodUpdater2006-01-10` (**27 MB**) | Conferir localmente se o botão *Download* serve o `.dmg` Mac ou o instalador Windows. |
| **iPod Updater `2006-03-23`, `2005-11-17`, `2004-04-28`, `2.1`, `1.3.1`** | `10.1`–`10.4` (PPC) | Sem URL direta indexada | `iPodUpdater2006-03-23.dmg` (demais não indexados) | `2006-06-28` (`106624`) já inclui os mesmos firmwares de `2006-03-23` para quase todos os modelos (exceto 5G/nano/shuffle). |
| **iWork '09 9.0.1 (Update 1)** | `10.5.6+` (Univ./PPC) | **`https://support.apple.com/en-us/106639`** · `http://support.apple.com/downloads/DL806/iwork09update1.dmg` · `https://oldapplestuff.com/repo/Macintosh/Macintosh_Garden/apps/?page=256&per_page=100&hash=0` | `iwork09update1.dmg` (**42,75 MB**) | **`DL806`** (mar/2009). Universal Binary. |
| **iWork '09 9.0.2 (Update 2)** | `10.4.11` / `10.5.6+` (Univ./PPC) | Histórico `http://support.apple.com/downloads/iWork_09_9_0_2` · `https://oldapplestuff.com/repo/Macintosh/Macintosh_Garden/apps/?page=244&per_page=100&hash=1` | `iWork09Update2.dmg` (**42,75 MB**) | `2009-05-28` (Combo para `9.0` / `9.0.1`). |
| **iWork '09 9.0.3 (Update 3)** | `10.4.11` / `10.5.6+` (Univ./PPC) | `http://support.apple.com/downloads/DL833/en_US/iWork09_Update3.dmg` · **`https://www.macintoshrepository.org/13568-iwork-05-06-08-09-`** | `iWork09Update3.dmg` (**59,62 MiB** / 62,52 MB), SHA-1 `cf0559669d637cb407451bd14eab6a6006fe5683` | **`DL833`** (`2009-09-28`). MR também lista o DVD `691-6551-A` (`557,06 MiB`, SHA-1 `8be142682ed13711c6f61e412c9da637cc56659b`). |
| **iWork '09 9.0.4 (Update 4)** | `10.4.11` / `10.5.6+` (Univ./PPC) | **`https://www.macintoshrepository.org/13568-iwork-05-06-08-09-`** *(não usar `DL1097`!)* | `iWork09Update4.dmg` (**63,44 MiB** / 66,52 MB), SHA-1 `2bce877883d7f71902ffc2924dff48008b77ae99` | **Alerta:** a Apple reaproveitou `DL1097` para servir o **iWork 9.1** (`10.6.6+`). Excluir `9.1`/`9.3` do escopo PowerPC. |

---

## 3. Dev Tools, Xcode, CHUD Tools e SDKs Históricos (PPC / Universal)

| Item | OS | Mirror / URL Oficial (Verbatim) | Arquivo, Tamanho & Hash | Notas |
|---|---|---|---|---|
| **Mac OS X Developer Tools (March 2001)** | `10.0` (PPC) | **`https://archive.org/details/cdrom_Mac_OS_X_Developer_Tools_691-2963-A`** · `https://www.macintoshrepository.org/22916-mac-os-x-developer-tools-2001-03-cd-` | Part `691-2963-A` (**253,0 MB**, ISO) | Consultar API de metadados do Archive.org p/ URL direta do ISO. |
| **December 2001 Developer Tools** | `10.1` (PPC) | `https://www.macintoshrepository.org/34258-691-3169-mac-os-x-developer-tools-10-1` · `https://www.macintoshrepository.org/16963-mac-os-x-server-10-1` | `691-3169` / `691-3451-A` (`691-3451-Mac_OS_X_Server_10.1_Disc_2_-_Dev_Tools.iso`, **299,08 MiB**) | Inclui AppleScript 1.8 updates. |
| **December 2002 Developer Tools** | `10.2` (PPC) | **`https://archive.org/details/Apple_MacOS_X_Developer_tools_for_MacOS_X_10.2plus`** · `https://www.macintoshrepository.org/15977-mac-os-x-developer-tools-requires-osx-10-2-or-later-2002-december-cd-` | `691-4193-A` `.toast` (**647,58 MiB**), SHA-1 `a984a7748477abb0c1364bbf9b3b5853ae6a0365` | Item no Archive.org tem **340,8 MB**. |
| **August 2003 gcc 3.3 Updater** | `10.2` (G5 / PPC) | Sem mirror indexado | Stem `August2003gccUpdater` | Updater p/ Dec 2002 Dev Tools (exigia ADC `connect.apple.com`). |
| **Xcode 1.0** | `10.3` (PPC) | **`https://www.macintoshrepository.org/18793-apple-xcode`** | `7B85_Xcode_1.0_CD.dmg` (**584,06 MiB**), SHA-1 `819faddc921e8e396fce003100c67d8b4e675ab0` | Build `7B85`. (`Xcode 1.1` = `691-4888-A` listado no MR sem hash; `Xcode 1.2` sem mirror indexado.) |
| **Xcode 2.4.1** | `10.4` (Univ.) | `https://download.developer.apple.com/Developer_Tools/xcode_2.4.1/xcode_2.4.1_8m1910_6936315.dmg` · `https://www.macintoshrepository.org/18793-apple-xcode` | `xcode_2.4.1_8m1910_6936315.dmg` (**923,23 MiB**), SHA-1 `15204bc175c68c62045521c2b8df00760d1c4efc` | Build `8M1910` (`2006-10-30`). Link ADC exige sessão; usar MR. |
| **Xcode 3.0 & 3.1.2** | `10.5` (Univ.) | Xcode 3.1.2: `https://www.macintoshrepository.org/29825-xcode-3-1` · Arquivo `download.developer.apple.com`: **`https://www.macintoshrepository.org/44408-download-developer-apple-com-2022-09-09-archive-`** | `xcode_3.0.dmg` (MD5 `e6ce732e203511c9d3102b027a8d89a8`) · `xcode312_2621_developerdvd.dmg` (**995,85 MiB**, SHA-1 `12a4d23266db2c4c9e3891a9c07b280cefa576b3`, MD5 `4ba3bb25396cf5c3172ac2342f90cc32`) | Builds `9A581` (`3.0`) e `9M2621` (`3.1.2`). `Xcode 3.1.3` (`9M2736`) sem mirror indexado. *(Excluídos `3.2+` Intel-only.)* |
| **CHUD Tools 3.0.1** *(+ 3.0.0)* | `10.2`–`10.4` (PPC) | **`https://www.macintoshrepository.org/33054-chud-tools-3-5-2`** | `CHUD_3.0.1.dmg` (**22,3 MiB**), SHA-1 `c27bbef767dbc9ad0ca1500399c57015df7c637f` | Mesma página tem `CHUD_3.0.0.dmg` (**19,06 MiB**, SHA-1 `7b0a05337dc2aab319fc32eb40649dcacf077125`). `4.5.0`: `chud_4.5.0.dmg`, MD5 `3f02477e0df2a3bc53d02fe0824c0015` (sem mirror ativo). `2.5.3`/`4.0.2`/`4.4.3`/`4.6.1` sem links. |
| **Apple FireWire SDK 26** | `10.4`–`10.5` (Univ.) | **`https://www.macintoshrepository.org/44408-download-developer-apple-com-2022-09-09-archive-`** · Archive.org ID `13572357-firewiresdk-26` | `firewiresdk26.dmg` (**29,03 MiB** / 30,44 MB), SHA-256 `d2e3f21543ca45307e41af51f6e68e1d30ad69ccb13897132259ca2f3877018c` | Último SDK oficial FireWire PPC (`AVCVideoServices-42`). (`SDK 24/25`, `Core Audio SDK 1.4.3` e `Dashcode Beta` sem mirrors indexados.) |

---

## 4. Próximos Passos para o Opus Validar ao Vivo na Máquina Local

1. Extrair a URL direta do CDN atrás do botão *Download* nas 4 páginas ativas da Apple:
   - `https://support.apple.com/en-us/106577` (**QuickTime Broadcaster 1.5.3** — `1,03 MB`)
   - `https://support.apple.com/en-us/106624` (**iPod Updater 2006-06-28 Mac** — `49 MB`; ignorar `106471` Windows)
   - `https://support.apple.com/en-us/106553` (**iPod Updater 2006-01-10** — `27 MB`; checar se serve Mac `.dmg` ou Windows)
   - `https://support.apple.com/en-us/106639` (**iWork '09 9.0.1** — `42,75 MB`)
2. Testar `curl -I` local em `DL806` (`iwork09update1.dmg`), `DL833` (`iWork09_Update3.dmg`) e nos links legados QuickTime / ProRes / `DL355` (e extrair os `href` de `https://www.digitalrebellion.com/blog/posts/list_of_quicktime_downloads`).
3. Consultar a API de metadados do Archive.org para `cdrom_Mac_OS_X_Developer_Tools_691-2963-A`, `Apple_MacOS_X_Developer_tools_for_MacOS_X_10.2plus` e `13572357-firewiresdk-26`.
4. Só após confirmar `HTTP 200` + binário real (anti-HTML) + tamanho exato, adicionar os registros nos YAMLs de `catalog/` e rodar `scripts/build_unified_catalog.py`, `unittest` e `app/baixador_macosx_ppc.py --dry-run`.
