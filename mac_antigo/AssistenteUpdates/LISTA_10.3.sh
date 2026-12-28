#!/bin/sh
# INSTALAR_10.3_Panther.command
# Gerado pelo Baixador de Updates do Mac OS X PowerPC em 2026-12-24 21:17.
# Instala os updates do Mac OS X 10.3 Panther que estao nesta pasta, na ordem certa.
#
# COMO USAR, NO MAC ANTIGO:
#   1. Deixe este arquivo na mesma pasta dos instaladores (pode ser a pasta inteira copiada
#      do outro Mac, ou tudo baixado para a mesma pasta pelo Compartilhar na Rede).
#   2. De dois cliques neste arquivo. Se o Mac nao deixar abrir, abra o Terminal
#      (Aplicativos > Utilitarios), digite  sh  e um espaco, arraste este arquivo para a
#      janela do Terminal e aperte Enter.
#   3. Digite a senha de administrador quando ele pedir (uma vez so).
#
# Para so ver o que ele faria, sem instalar nada:  sh INSTALAR_10.3_Panther.command --simular
# Registro: /Library/Logs/MacOSXUpdatesInstaller.log (abre no Console).

VERSAO_ALVO='10.3'
NOME_SISTEMA='Mac OS X 10.3 Panther'
VERSAO_BASE='10.3'
VERSAO_FINAL='10.3.9'
MODO='silencioso'
LISTA_PRONTA=1

# fase  essencial  id  nome  arquivo (relativo a esta pasta)
lista() {
  passo combo 2 '10.3-sys-combo-10.3.9' 'Mac OS X 10.3.9 Combo Update (Client PPC)' '04_10.3_Panther/01_Sistema_e_Combos/MacOSXUpdateCombo10.3.9.dmg' 'https://download.info.apple.com/Mac_OS_X/061-1570.20050415.39CbC/MacOSXUpdateCombo10.3.9.dmg' '118917398' 'f74f7e76e7a04ec623046934980edbba8c4798c4' '' '' '' '' '' '' '' '' '' ''
  passo manual 0 '10.3-dev-xcode-1.5' 'Xcode Tools 1.5' '04_10.3_Panther/04_Aplicativos/xcode_tools_1.5_cd.dmg.bin' 'http://archive.org/download/xcode_tools_1.5_cd.dmg/xcode_tools_1.5_cd.dmg.bin' '390483712' '' '' '' '' '' '' '' '' '' '' ''
  passo depois 3 '10.3-app-ical-1.5.5' 'iCal 1.5.5' '04_10.3_Panther/04_Aplicativos/iCal155.dmg' 'https://download.info.apple.com/Mac_OS_X/061-1576.20041210.Cal55/iCal155.dmg' '6253851' '2aea7ec3bcd6a46644d7ac22ff6291862f3a713f' 'iCal155.pkg' '' '/Applications/iCal.app' '' '1.5.5' '0' '1.5.5' '' '' ''
  passo depois 3 '10.3-app-isync-1.5' 'iSync 1.5' '04_10.3_Panther/04_Aplicativos/iSync1.5.dmg' 'https://download.info.apple.com/Mac_OS_X/061-1196.20040721.snc5y/iSync1.5.dmg' '5939490' '5c288b6e3c1fa49e4875d3071667a69a0594a4f2' 'iSync.pkg' '' '/Applications/iSync.app' '' '1.5' '0' '1.5' '' '10.3-sec-2005-004' ''
  passo depois 3 '10.3-drv-airport-4.2' 'AirPort 4.2 Update' '04_10.3_Panther/05_Drivers_e_Firmwares/AirPortSW42.dmg' 'https://download.info.apple.com/Mac_OS_X/061-1599.20050713.Aprt42/AirPortSW42.dmg' '13753019' 'bf2876b1873392e64b2e1061b835d35bfb67c3a6' 'AirPortSW.pkg' '' '/Applications/Utilities/AirPort Admin Utility.app' '' '4.2' '0' '4.2' '' '10.3-sec-2006-005 10.3-sec-2007-005 10.3-sec-2007-008' ''
  passo depois 2 '10.3-rt-java-10.3.9-fix' 'Java Update for Mac OS X 10.3.9' '04_10.3_Panther/03_Java_e_Runtimes/JavaUpdateMacOSXv10.3.9.dmg' 'https://download.info.apple.com/Mac_OS_X/061-1775.20050421.JvOS39/JavaUpdateMacOSXv10.3.9.dmg' '206840' '7644a909f3a9a13f80dbcd0300a41471d7ac2635' 'PantherJavaStartup.pkg' '' '' '' '' '' '1.0' '20050420235130' '' ''
  passo depois 2 '10.3-rt-java-1.4.1-u1' 'Java 1.4.1 Update (Panther)' '04_10.3_Panther/03_Java_e_Runtimes/JavaPantherUpdate.dmg' 'http://archive.org/download/osx-panther-updates/JavaPantherUpdate.dmg' '42987320' '897678bb85df18b7e7feec8c2aac1aef88bad90c' 'JavaPantherUpdate.pkg' '' '' '' '' '' '1.4.1' '' '10.3-sec-2005-002-java 10.3-rt-java-security-update-4.0 10.3-sec-2006-006 10.3-rt-java-10.3-u5 10.3-sec-2007-005 10.3-sec-2007-008 10.3-app-qt-7.5' ''
  passo depois 2 '10.3-sec-2005-002-java' 'Security Update 2005-002 (Java 1.4.2)' '04_10.3_Panther/02_Seguranca/SecUpd2005-002Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-1656.20050222.sup2n/SecUpd2005-002Pan.dmg' '16959006' 'a97552dcd6ad73c573154e2a310f09595db4fb4c' 'SecUpd2005-002Pan.pkg' '' '' '' '' '' '2.0' '' '10.3-rt-java-security-update-4.0 10.3-sec-2006-006 10.3-rt-java-10.3-u5 10.3-sec-2007-005 10.3-sec-2007-008' ''
  passo depois 2 '10.3-sec-2005-004' 'Security Update 2005-004 (iSync 1.5 / 10.3.9)' '04_10.3_Panther/02_Seguranca/SecUpd2005-004Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-1748.20050419.SyNcU/SecUpd2005-004Pan.dmg' '678531' '5ef91d98b43ff8d139b2b18782487fc5d13eb21a' 'SecUpd2005-004Pan.pkg' '' '' '' '' '' '1.0' '' '' ''
  passo depois 2 '10.3-rt-java-security-update-4.0' 'Java Security Update (4.0) - 2005-09-13' '04_10.3_Panther/03_Java_e_Runtimes/JavaSecurityUpdate4.dmg' 'http://archive.org/download/osx-panther-updates/JavaSecurityUpdate4.dmg' '42998016' 'b6babb98a98c20bdc7d2ca9b14c56b93ff3813a7' 'JavaSecurityUpdate4.pkg' '' '' '' '' '' '4.0' '' '10.3-rt-java-10.3-u5' ''
  passo depois 1 '10.3-sec-2005-005' 'Security Update 2005-005 (10.3.9 Client)' '04_10.3_Panther/02_Seguranca/SecUpd2005-005Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-1784.20050503.Scr5t/SecUpd2005-005Pan.dmg' '6144419' '' 'SecUpd2005-005Pan.pkg' '10.3-sec-2006-006' '' '' '' '' '1.0' '' '10.3-sec-2007-005 10.3-sec-2007-008' ''
  passo depois 1 '10.3-sec-2005-006' 'Security Update 2005-006 (10.3.9 Client)' '04_10.3_Panther/02_Seguranca/SecUpd2005-006Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-1872.20050602.SCRT6/SecUpd2005-006Pan.dmg' '3667408' '' 'SecUpd2005-006Pan.pkg' '10.3-sec-2006-006' '' '' '' '' '1.0' '' '10.3-sec-2007-005 10.3-sec-2007-008' ''
  passo depois 1 '10.3-sec-2005-007' 'Security Update 2005-007 (10.3.9 Client)' '04_10.3_Panther/02_Seguranca/SecUpd2005-007Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-1967.20050815.Ce39U/SecUpd2005-007Pan.dmg' '13911906' '' 'SecUpd2005-007Pan.pkg' '10.3-sec-2006-006' '' '' '' '' '1.0' '' '10.3-sec-2007-005 10.3-sec-2007-008' ''
  passo depois 0 '10.3-app-safari-1.3.1' 'Safari 1.3.1 Update (10.3.9)' '04_10.3_Panther/04_Aplicativos/SafariUpdate1.3.1.dmg' 'https://download.info.apple.com/Mac_OS_X/061-2039.20050829.SAfPth/SafariUpdate1.3.1.dmg' '3937377' '' 'SafariUpdate1.3.1.pkg' '10.3-sec-2006-006' '/Applications/Safari.app' '' '1.3.1' '0' '1.3.1' '' '10.3-sec-2007-005 10.3-sec-2007-008' ''
  passo depois 1 '10.3-sec-2005-008' 'Security Update 2005-008 (10.3.9 Client)' '04_10.3_Panther/02_Seguranca/SecUpd2005-008Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-2058.20050921.sUPo8/SecUpd2005-008Pan.dmg' '7431897' '' 'SecUpd2005-008Pan.pkg' '10.3-sec-2006-006' '' '' '' '' '1.0' '' '10.3-sec-2007-005 10.3-sec-2007-008 10.3-app-qt-7.5' ''
  passo depois 1 '10.3-sec-2005-009' 'Security Update 2005-009 (10.3.9 Client)' '04_10.3_Panther/02_Seguranca/SecUpd2005-009Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-2205.20051115.PcsU09/SecUpd2005-009Pan.dmg' '21076925' '' 'SecUpd2005-009Pan.pkg' '10.3-sec-2006-006' '' '' '' '' '1.0' '' '10.3-sec-2007-005 10.3-sec-2007-008' ''
  passo depois 0 '10.3-app-safari-1.3.2' 'Safari 1.3.2 Update' '04_10.3_Panther/04_Aplicativos/SafariUpdate1.3.2.dmg' 'https://download.info.apple.com/Mac_OS_X/061-2246.20060111.SfrPnt/SafariUpdate1.3.2.dmg' '3868424' '' 'SafariUpdate1.3.2.pkg' '10.3-sec-2006-006' '/Applications/Safari.app' '' '1.3.2' '0' '1.3.2' '' '10.3-sec-2007-005 10.3-sec-2007-008' ''
  passo depois 1 '10.3-sec-2006-001' 'Security Update 2006-001 (10.3.9 Client)' '04_10.3_Panther/02_Seguranca/SecUpd2006-001Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-2285.20060301.pnCSec/SecUpd2006-001Pan.dmg' '25956167' '' 'SecUpd2006-001Pan.pkg' '10.3-sec-2006-006' '' '' '' '' '1.0' '' '10.3-sec-2007-005 10.3-sec-2007-008 10.3-app-qt-7.5' ''
  passo depois 1 '10.3-sec-2006-002' 'Security Update 2006-002 (10.3.9 Client)' '04_10.3_Panther/02_Seguranca/SecUpd2006-002Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-2405.20060313.pN2SCP/SecUpd2006-002Pan.dmg' '25957140' '' 'SecUpd2006-002Pan.pkg' '10.3-sec-2006-006' '' '' '' '' '1.0' '' '10.3-sec-2007-005 10.3-sec-2007-008 10.3-app-qt-7.5' ''
  passo depois 1 '10.3-sec-2006-003' 'Security Update 2006-003 (10.3.9 Client)' '04_10.3_Panther/02_Seguranca/SecUpd2006-003Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-2464.20060511.Tgrcry/SecUpd2006-003Pan.dmg' '28720151' '' 'SecUpd2006-003Pan.pkg' '10.3-sec-2006-006' '' '' '' '' '1.0' '' '10.3-sec-2007-005 10.3-sec-2007-008 10.3-app-qt-7.5' ''
  passo depois 1 '10.3-sec-2006-004' 'Security Update 2006-004 (10.3.9 Client)' '04_10.3_Panther/02_Seguranca/SecUpd2006-004Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-2671.20060801.Sepc4/SecUpd2006-004Pan.dmg' '29839666' '' 'SecUpd2006-004Pan.pkg' '10.3-sec-2006-006' '' '' '' '' '1.0' '' '10.3-sec-2007-005 10.3-sec-2007-008 10.3-app-qt-7.5' ''
  passo depois 1 '10.3-sec-2006-007' 'Security Update 2006-007 (10.3.9 Client)' '04_10.3_Panther/02_Seguranca/SecUpd2006-007Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-2837.20061128.meixY/SecUpd2006-007Pan.dmg' '33867182' '' 'SecUpd2006-007Pan.pkg' '10.3-sec-2007-005 10.3-sec-2007-002 10.3-sec-2006-006' '' '' '' '' '1.0' '' '10.3-sec-2007-008 10.3-app-qt-7.5' ''
  passo depois 1 '10.3-sec-2007-003' 'Security Update 2007-003 (10.3.9 Client)' '04_10.3_Panther/02_Seguranca/SecUpd2007-003Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-2992.20070307.kjUi8/SecUpd2007-003Pan.dmg' '37662924' '' 'SecUpd2007-003Pan.pkg' '10.3-sec-2007-005 10.3-sec-2007-002 10.3-sec-2006-006' '' '' '' '' '1.0' '' '10.3-sec-2007-008 10.3-app-qt-7.5' ''
  passo depois 2 '10.3-sec-2006-006' 'Security Update 2006-006 (10.3.9 Client)' '04_10.3_Panther/02_Seguranca/SecUpd2006-006Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-2704.20060929.sXpn6/SecUpd2006-006Pan.dmg' '30382030' 'fddff89d465bd850bb32573857a1dcc66b415a01' 'SecUpd2006-006Pan.pkg' '' '' '' '' '' '1.0' '' '10.3-sec-2007-005 10.3-sec-2007-008 10.3-app-qt-7.5' ''
  passo depois 2 '10.3-sec-2006-005' 'Security Update 2006-005 (10.3.9 Client)' '04_10.3_Panther/02_Seguranca/SecUpd2006-005Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-2714.20060921.PnxpR/SecUpd2006-005Pan.dmg' '543601' 'e382c31989061772a7fae7bdab55efdebfdc8e1b' 'SecUpd2006-005Pan.pkg' '' '' '' '' '' '1.0' '' '' ''
  passo depois 2 '10.3-sec-2007-001' 'Security Update 2007-001 (QuickTime 7.1.3)' '04_10.3_Panther/02_Seguranca/SecUpd2007-001Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-3021.20070123.C7Io2/SecUpd2007-001Pan.dmg' '2512861' '237af082b203f0f7f4bee49b055fb533058db993' 'SecUpd2007-001Pan.pkg' '' '' '' '' '' '1.0' '' '10.3-app-qt-7.5' ''
  passo depois 2 '10.3-sys-dst-2007' 'Daylight Saving Time Update (Panther)' '04_10.3_Panther/01_Sistema_e_Combos/DSTUpdatePan-001.dmg' 'https://download.info.apple.com/Mac_OS_X/061-3040.20070215.qwU93/DSTUpdatePan-001.dmg' '4416623' 'cf388fac3cf506355a11b0c9ca65506c0c4fd633' 'DSTUpdatePan-001.pkg' '' '' '' '' '' '1.0' '' '' ''
  passo depois 2 '10.3-sec-2007-002' 'Security Update 2007-002 (10.3.9 Client)' '04_10.3_Panther/02_Seguranca/SecUpd2007-002Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-3036.20070215.MNuy7/SecUpd2007-002Pan.dmg' '1476119' '81199248bf7218d8788663153131ab51d31320a1' 'SecUpd2007-002Pan.pkg' '' '' '' '' '' '1.0' '' '' ''
  passo depois 2 '10.3-rt-java-10.3-u5' 'Java for Mac OS X 10.3, Update 5' '04_10.3_Panther/03_Java_e_Runtimes/JavaForMacOSX10.3Update5.dmg' 'https://download.info.apple.com/Mac_OS_X/061-2512.20070215.jAu5P/JavaForMacOSX10.3Update5.dmg' '38129988' '8508d500348cf2a6e2ca34e8aaffcb0185c776b1' 'JavaForMacOSX10.3Update5.pkg' '' '' '' '' '' '5.0' '' '' ''
  passo depois 2 '10.3-sec-2007-005' 'Security Update 2007-005 (10.3.9 Client)' '04_10.3_Panther/02_Seguranca/SecUpd2007-005Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-3444.20070524.mqnc6/SecUpd2007-005Pan.dmg' '44594856' '2dfb56137a47a9e1b335efc7aa5bf405cc8e046e' 'SecUpd2007-005Pan.pkg' '' '' '' '' '' '1.1' '' '10.3-sec-2007-008 10.3-app-qt-7.5' ''
  passo depois 1 '10.3-sec-2007-006' 'Security Update 2007-006 (10.3.9 Client)' '04_10.3_Panther/02_Seguranca/SecUpd2007-006Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-3519.20070622.U87yh/SecUpd2007-006Pan.dmg' '2283177' '' 'SecUpd2007-006Pan.pkg' '10.3-sec-2007-008' '' '' '' '' '1.0' '' '' ''
  passo depois 1 '10.3-sec-2007-007' 'Security Update 2007-007 (10.3.9 Client)' '04_10.3_Panther/02_Seguranca/SecUpd2007-007Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-3585.20070731.1c5G6/SecUpd2007-007Pan.dmg' '51047375' '' 'SecUpd2007-007Pan.pkg' '10.3-sec-2007-008' '' '' '' '' '1.0' '' '10.3-app-qt-7.5' ''
  passo depois 2 '10.3-sec-2007-008' 'Security Update 2007-008 (10.3.9 Client)' '04_10.3_Panther/02_Seguranca/SecUpd2007-008Pan.dmg' 'https://download.info.apple.com/Mac_OS_X/061-3785.20071114.HH6gr/SecUpd2007-008Pan.dmg' '51123366' '7049852014bb8d31fe8a3b2706e59c1e7d3aebcd' 'SecUpd2007-008Pan.pkg' '' '' '' '' '' '1.0' '' '10.3-app-qt-7.5' ''
  passo depois 3 '10.3-swcdn-061-1733-compressorupdate1.2.1' 'Compressor 1.2.1' '04_10.3_Panther/06_iLife_iWork_ProApps/CompressorUpdate1.2.1.tar' 'http://swcdn.apple.com/content/downloads/53/55/061-1733/pt4fL3fP8RwmQyhZm9NKTxSwkPH2NJGBBJ/CompressorUpdate1.2.1.tar' '38389760' '95e8a4503ae624b6e478322cb76c59ad786c918d' 'CompressorUpdate1.2.1.mpkg' '' '/Applications/Compressor.app' '1' '1.2.1' '1' '1.2.1' '' '' ''
  passo manual 0 '10.3-fw-pmg5-5.1.4' 'Power Mac G5 Firmware Update 5.1.4' '04_10.3_Panther/05_Drivers_e_Firmwares/G5FirmwareUpdate.dmg' 'https://download.info.apple.com/Mac_OS_X/061-0869.20031215.5g5G3/G5FirmwareUpdate.dmg' '1941554' '' 'FirmwareUpdate.pkg' '' '' '' '' '' '5.1.4' '' '' ''
  passo depois 3 '10.3-swcdn-061-1684-jampackupdate-101' 'GarageBand Jam Pack Update 1.0.1' '04_10.3_Panther/06_iLife_iWork_ProApps/JamPackUpdate_101.tar' 'http://swcdn.apple.com/content/downloads/44/42/061-1684/MwN6pwRVq2B7LmfDDmvjjKCfNvYXVpgrk5/JamPackUpdate_101.tar' '727040' '2313672388f898175153bebc04e1cdf8e2263956' 'JamPackUpdate_101.pkg' '' '/Library/Receipts/GarageBand_Jam_Pack.pkg' '' '' '1' '1.0.1' '' '' ''
  passo depois 3 '10.3-swcdn-061-1787-qmastersrvcsupdate1.2.1' 'Shake Qmaster Services Tools 1.2.1' '04_10.3_Panther/06_iLife_iWork_ProApps/QmasterSrvcsUpdate1.2.1.tar' 'http://swcdn.apple.com/content/downloads/08/19/061-1787/h4VK7V4xZB75B7q4FZj3KWfmTDd885Rq8w/QmasterSrvcsUpdate1.2.1.tar' '4495360' '6e0c2d6e715299311d22e0969a500344524fb395' 'QmasterSrvcsUpdate1.2.1.pkg' '' '/Applications/Shake Qmaster.app|/Applications/Compressor.app|/Applications/DVD Studio Pro.app' '1' '' '1' '1.2.1' '' '' ''
  passo manual 0 '10.3-fw-pmg5uni-5.2.2f2' 'Power Mac G5 Uniprocessor Firmware Update 5.1.5f2' '04_10.3_Panther/05_Drivers_e_Firmwares/PMG5UniFirmwareUpdate.tar' 'http://swcdn.apple.com/content/downloads/20/33/061-1744/2bGpK4k4tkFPd6rwMSnjxztXFKTLTHbTtr/PMG5UniFirmwareUpdate.tar' '1669120' '' 'PMG5UniFirmwareUpdate.pkg' '' '' '' '' '' '1.1' '' '' ''
  passo depois 3 '10.3-swcdn-061-1726-dvdstudiopro3.0.2update' 'DVD Studio Pro 3.0.2' '04_10.3_Panther/06_iLife_iWork_ProApps/DVDStudioPro3.0.2Update.tar' 'http://swcdn.apple.com/content/downloads/28/26/061-1726/tPFZMFh24CVHFyfg2bsvYxLPDPXsCV96tP/DVDStudioPro3.0.2Update.tar' '5754880' '08eb4d874604fed3c20a5764b3cce57ae589ac05' 'DVDStudioPro3.0.2Update.pkg' '' '/Applications/DVD Studio Pro.app' '3' '3.0.2' '1' '3.0.2' '' '10.3-swcdn-061-2027-dvdstudiopro4.0.3update' ''
  passo manual 0 '10.3-fw-pmg5-5.1.8f7' 'Power Mac G5 Firmware Update 5.1.8f7' '04_10.3_Panther/05_Drivers_e_Firmwares/PMG5FirmwareUpdate.tar' 'http://swcdn.apple.com/content/downloads/35/12/061-1746/ks9rqzphnxkr2CVtsSJHcsMVC9ZGQw79nG/PMG5FirmwareUpdate.tar' '1720320' '' 'PMG5FirmwareUpdate.pkg' '' '' '' '' '' '1.0' '' '' ''
  passo depois 3 '10.3-swcdn-061-1689-logicexpress701updater' 'Logic Express Update 7.0.1' '04_10.3_Panther/06_iLife_iWork_ProApps/LogicExpress701Updater.tar' 'http://swcdn.apple.com/content/downloads/11/52/061-1689/PtTyWG9mzNNZ62SwgVxcCC9fJ4zMH8Zg25/LogicExpress701Updater.tar' '8734720' '6894eeb196e3f646b2aee5bbc316426b07b4c073' 'LogicExpress701Updater.pkg' '' '/Applications/Logic Express.app' '7' '7.0.1' '1' '7.0.1' '' '' ''
  passo depois 3 '10.3-swcdn-061-1690-logicpro701updater' 'Logic Pro Update 7.0.1' '04_10.3_Panther/06_iLife_iWork_ProApps/LogicPro701Updater.tar' 'http://swcdn.apple.com/content/downloads/60/51/061-1690/KpBCkGYcmBFkFcZhdsqf42xgFWT7tL4D8F/LogicPro701Updater.tar' '16762880' '2b887169c00a83b22fa137237ddfea4b5f3649e8' 'LogicPro701Updater.pkg' '' '/Applications/Logic Pro.app' '7' '7.0.1' '1' '7.0.1' '' '' ''
  passo depois 3 '10.3-swcdn-061-1704-imoviehd502' 'iMovie HD Update 5.0.2' '04_10.3_Panther/06_iLife_iWork_ProApps/iMovieHD502.tar' 'http://swcdn.apple.com/content/downloads/38/14/061-1704/hPCyKVdcTMBj3CFW7sNf7JTBbmJBMKG5jR/iMovieHD502.tar' '4096000' 'a81097a95163b7efafb74267ad113fe6bb3695d9' 'iMovieHD502.pkg' '' '/Applications/iMovie HD.app' '5' '5.0.2' '1' '5.0.2' '' '' ''
  passo depois 3 '10.3-swcdn-061-1702-idvd501update' 'iDVD Update 5.0.1' '04_10.3_Panther/06_iLife_iWork_ProApps/iDVD501Update.tar' 'http://swcdn.apple.com/content/downloads/03/32/061-1702/h6zX8TBNG6QDVPwBQhxCDHPZnZFjCjztqy/iDVD501Update.tar' '3870720' 'd73dc7069d5655455129984816d7c1b7e16c4034' 'iDVD501Update.pkg' '' '/Applications/iDVD.app' '5' '5.0.1' '1' '5.0.1' '' '' ''
  passo manual 0 '10.3-fw-hlds-1.0' 'SuperDrive HL-DT-ST Firmware Update 1.0' '04_10.3_Panther/05_Drivers_e_Firmwares/HLDSFWUpdater.tar' 'http://swcdn.apple.com/content/downloads/45/61/061-1807/h4tBSmzXQ6sWTF9k73hYKz5hZcnJQNv7Rp/HLDSFWUpdater.tar' '1761280' '' 'HLDSFWUpdater.pkg' '' '' '' '' '' '1.0' '20050428212057' '' ''
  passo depois 3 '10.3-swcdn-061-1739-pages1.0.2' 'Pages Update 1.0.2' '04_10.3_Panther/06_iLife_iWork_ProApps/Pages1.0.2.tar' 'http://swcdn.apple.com/content/downloads/62/29/061-1739/XLv5JNNjRz4v37y6D8WwTb3N2d2j3nFZ78/Pages1.0.2.tar' '30126080' 'f92cab95d7d9eb8d3eb210d601ae7d210808f839' 'Pages1.0.2.pkg' '' '/Applications/iWork/Pages.app' '1' '1.0.2' '1' '1.0.2' '' '' ''
  passo depois 3 '10.3-swcdn-061-1820-keynote2.0.2' 'Keynote Update 2.0.2' '04_10.3_Panther/06_iLife_iWork_ProApps/Keynote2.0.2.tar' 'http://swcdn.apple.com/content/downloads/17/35/061-1820/m8n9YPWxTKR5cKS45446BRjL56vPccjPmV/Keynote2.0.2.tar' '22968320' '99b45f88123b0f7877d27f954fbc7b16c1179ed8' 'Keynote2.0.2.pkg' '' '/Applications/iWork/Keynote.app' '2' '2.0.2' '1' '2.0.2' '' '' ''
  passo depois 3 '10.3-swcdn-061-2412-proappsupdate2005-01' 'Pro Applications Update 2005-01 1.1' '04_10.3_Panther/06_iLife_iWork_ProApps/ProAppsUpdate2005-01.tar' 'http://swcdn.apple.com/content/downloads/15/13/061-2412/R4mbk8qfQHc6JD7gfQyKj8q5GRqvfVT6YG/ProAppsUpdate2005-01.tar' '2273280' '66275e612e2577918c586b415537d3ac028f0c58' 'ProAppsUpdate2005-01.pkg' '' '/Library/QuickTime/LiveType.component|/System/Library/PrivateFrameworks/LiveType.framework|/Applications/Motion.app|/Library/QuickTime/DVCPROHDCodec.component|/System/Library/PrivateFrameworks/Helium.framework|/Library/QuickTime/FCP Uncompressed 422.component|/Library/Receipts/FxPlugSDK.pkg' '' '' '1' '1.0' '' '10.3-swcdn-061-2052-proappsupdate2005-02' ''
  passo depois 3 '10.3-swcdn-061-1859-qmaster2.0.1' 'Apple Qmaster Update 2.0.1' '04_10.3_Panther/06_iLife_iWork_ProApps/Qmaster2.0.1.tar' 'http://swcdn.apple.com/content/downloads/09/36/061-1859/Qdkh5w7LRbrXxStc7qvkWb5HxLhFxZYNDJ/Qmaster2.0.1.tar' '30248960' '22206ee3d142df811707545f11b9b66d0b7da4e4' 'Qmaster2.0.1.mpkg' '' '/Applications/Apple Qmaster.app|/Applications/Apple Qadministrator.app' '2' '2.0.1' '1' '2.0.1' '' '' ''
  passo depois 3 '10.3-swcdn-061-1904-garageband-202' 'GarageBand Update 2.0.2' '04_10.3_Panther/06_iLife_iWork_ProApps/GarageBand_202.tar' 'http://swcdn.apple.com/content/downloads/41/37/061-1904/9BRsZ9YRwK6FWDL5YhBSFQXwdj4GfsRp3t/GarageBand_202.tar' '15257600' 'd1280a2575eef373f9145307deb2819c23512ea4' 'GarageBand_202.pkg' '' '/Applications/GarageBand.app' '2' '2.0.2' '1' '2.0.2' '' '' ''
  passo depois 3 '10.3-swcdn-061-1994-iphoto504' 'iPhoto Update 5.0.4' '04_10.3_Panther/06_iLife_iWork_ProApps/iPhoto504.tar' 'http://swcdn.apple.com/content/downloads/59/25/061-1994/R8WpkTby2PHhH8XdckkNHRhyq2jPpdkFmG/iPhoto504.tar' '42987520' 'c5a512f6c5bd9d9062a99c84ed829f3bf322836c' 'iPhoto504.pkg' '' '/Applications/iPhoto.app' '5' '5.0.4' '1' '5.0.4' '' '10.3-app-iphoto-6.0.6' ''
  passo depois 3 '10.3-swcdn-061-2102-cinematools3.0.3update' 'Cinema Tools Update 3.0.3' '04_10.3_Panther/06_iLife_iWork_ProApps/CinemaTools3.0.3Update.tar' 'http://swcdn.apple.com/content/downloads/57/63/061-2102/GqMSWhbv7ZvGqkKyqnbdSktBNZtMR9xhzJ/CinemaTools3.0.3Update.tar' '3768320' 'e27bb3086d20f98c6a96cec97ff1bb320eebae47' 'CinemaTools3.0.3Update.pkg' '' '/Applications/Cinema Tools.app' '3' '3.0.3' '1' '3.0.3' '' '' ''
  passo depois 3 '10.3-swcdn-061-2139-waveburner112' 'WaveBurner Update 1.1.2' '04_10.3_Panther/06_iLife_iWork_ProApps/WaveBurner112.tar' 'http://swcdn.apple.com/content/downloads/12/23/061-2139/9s2FRRxsG3GN2Tw867xrnDhgQXMj6QwGJw/WaveBurner112.tar' '5898240' 'b80dc540b6e918924894ca96074ee5ff4e4e8f88' 'WaveBurner112.pkg' '' '/Applications/WaveBurner.app' '1.1' '1.1.2' '1' '1.1.2' '' '' ''
  passo manual 0 '10.3-fw-pmg5-late2004-1.0' 'Power Mac G5 (Late 2004) Firmware Update 1.0 (10.3.9)' '04_10.3_Panther/05_Drivers_e_Firmwares/PMG5FirmwareUpdate10.3.dmg' 'https://download.info.apple.com/Mac_OS_X/061-2212.20051114.pmg539/PMG5FirmwareUpdate10.3.dmg' '656192' '' 'PMG5FirmwareUpdate10.3.pkg' '' '' '' '' '' '1.0' '' '' ''
  passo depois 3 '10.3-swcdn-061-2027-dvdstudiopro4.0.3update' 'DVD Studio Pro Update 4.0.3' '04_10.3_Panther/06_iLife_iWork_ProApps/DVDStudioPro4.0.3Update.tar' 'http://swcdn.apple.com/content/downloads/40/26/061-2027/c5dMQd7XQVdGDMYRB3dtt2qr86CyrhJTnw/DVDStudioPro4.0.3Update.tar' '7116800' 'fb93d8b8719048b66899b7dd3549481971f6b125' 'DVDStudioPro4.0.3Update.pkg' '' '/Applications/DVD Studio Pro.app' '4' '4.0.3' '1' '1.0' '' '' ''
  passo depois 3 '10.3-app-iphoto-6.0.6' 'iPhoto 6.0.6 Update' '04_10.3_Panther/06_iLife_iWork_ProApps/iPhoto_606.tar' 'http://swcdn.apple.com/content/downloads/63/01/061-3056/KFz3Z7f8JMVMKJ6W2ySGvzKn34ff4JXMXW/iPhoto_606.tar' '7700480' '5945487f09e619db1de2de090f1d2e17bd81df55' 'iPhoto_606.pkg' '' '/Applications/iPhoto.app' '6.0.5' '6.0.6' '1' '6.0.6' '' '' ''
  passo depois 0 '10.3-app-qt-7.4.5' 'QuickTime 7.4.5 (Panther)' '04_10.3_Panther/04_Aplicativos/QuickTime745Panther.dmg' 'http://appldnld.apple.com/QuickTime/061-4330.20080402.bgt5W/QuickTime745Panther.dmg' '54364081' '' 'QuickTime745_Panther.pkg' '10.3-app-qt-7.5' '/Applications/QuickTime Player.app' '' '7.4.5' '0' '7.4.5' '' '' ''
  passo depois 3 '10.3-app-qt-7.5' 'QuickTime 7.5 (Panther)' '04_10.3_Panther/04_Aplicativos/QuickTime75_Panther.dmg' 'http://appldnld.apple.com/QuickTime/061-4450.20080609.Vftr4/QuickTime75_Panther.dmg' '53882647' '92dd692563e685ae535b9272c1ef4f3c5bdd0eef' 'QuickTime75_Panther.pkg' '' '/Applications/QuickTime Player.app' '' '7.5' '0' '7.5' '' '' ''
  passo depois 3 '10.3-swcdn-061-1857-compressorupdate2.0.1' 'Compressor Update 2.0.1' '04_10.3_Panther/06_iLife_iWork_ProApps/CompressorUpdate2.0.1.tar' 'http://swcdn.apple.com/content/downloads/05/31/061-1857/6JDCcfpTDkw6N4wHnRsrjqCQ48zbVDvbV8/CompressorUpdate2.0.1.tar' '49274880' 'a4122a95ece2539b35efe0d08d94262c7c33221c' 'CompressorUpdate2.0.1.mpkg' '' '/Applications/Compressor.app' '2' '2.0.1' '1' '2.0.1' '' '' ''
  passo depois 3 '10.3-swcdn-061-1788-qmasterappsupdate1.2.1' 'Shake Qmaster Applications 1.2.1' '04_10.3_Panther/06_iLife_iWork_ProApps/QmasterAppsUpdate1.2.1.tar' 'http://swcdn.apple.com/content/downloads/01/36/061-1788/LYfpcCc42jr589V2zms8kgnkndRyYtdvRJ/QmasterAppsUpdate1.2.1.tar' '6840320' 'ae93c60f5cd07b640b420e34bf6cdcdc1b0c2896' 'QmasterAppsUpdate1.2.1.pkg' '' '/Applications/Shake Qmaster.app' '1' '1.2.1' '1' '1.2.1' '' '' ''
  passo depois 3 '10.3-swcdn-061-1692-motionregextras' 'Motion Content Extras Update 1.0.1' '04_10.3_Panther/06_iLife_iWork_ProApps/MotionRegExtras.tar' 'http://swcdn.apple.com/content/downloads/05/27/061-1692/wVcxk5Q9dp4JfZh9YdFGJ74Z8Xy6wpZsKC/MotionRegExtras.tar' '1628160' '4f8bc6a752ec6573a11be92eb25a21f6d23fc2b8' 'MotionRegExtras.pkg' '' '/Applications/Motion.app' '1' '' '1' '1.0.1' '' '10.3-swcdn-061-2165-motion2.0.1' ''
  passo depois 3 '10.3-swcdn-061-1691-motionupdate1.0.1' 'Motion 1.0.1' '04_10.3_Panther/06_iLife_iWork_ProApps/MotionUpdate1.0.1.tar' 'http://swcdn.apple.com/content/downloads/53/52/061-1691/vSYXf72FRSQZPtdsWQTzx5gdtpH2TPxPrV/MotionUpdate1.0.1.tar' '5826560' '57752ecf54142cb39e6cb910d6f73cf281129728' 'MotionUpdate1.0.1.pkg' '' '/Applications/Motion.app' '1' '1.0.1' '1' '1.0.1' '' '10.3-swcdn-061-2165-motion2.0.1' ''
  passo depois 3 '10.3-swcdn-061-1774-appleintermediatecodec' 'Apple Intermediate Codec 1.0.1' '04_10.3_Panther/06_iLife_iWork_ProApps/AppleIntermediateCodec.tar' 'http://swcdn.apple.com/content/downloads/53/37/061-1774/DTwHtp4pjSzQpqTcX5T7SWspDm7GCv6PP2/AppleIntermediateCodec.tar' '757760' '8b5b082f8f8a43a86fb20fd5d8b887bbd276bc2d' 'AppleIntermediateCodec.pkg' '' '/Library/QuickTime/AppleIntermediateCodec.component' '1' '' '1' '1.0.1' '' '' ''
  passo depois 3 '10.3-swcdn-061-1826-livetype2.0.2update' 'LiveType Update 2.0.2' '04_10.3_Panther/06_iLife_iWork_ProApps/LiveType2.0.2Update.tar' 'http://swcdn.apple.com/content/downloads/16/63/061-1826/FKmvdvqnbV2bKYwk3rQ3tVhphVpDMmCZ6x/LiveType2.0.2Update.tar' '20582400' '6efdecb4fd17d65711b482bb44b2a0b15e8d3c3a' 'LiveType2.0.2Update.pkg' '' '/Applications/LiveType.app' '2' '2.0.2' '1' '2.0.2' '' '' ''
  passo depois 0 '10.3-drv-desktop-video-1.2.1' 'Desktop Video Out Update 1.2.1' '04_10.3_Panther/05_Drivers_e_Firmwares/DesktopVideoOutUpdate.tar' 'http://swcdn.apple.com/content/downloads/41/25/061-1865/LXZFrVmTDGJ945Lr3yWDs5nBcSqX6YfQ6G/DesktopVideoOutUpdate.tar' '512000' '' 'DesktopVideoOutUpdate.pkg' '10.3-swcdn-061-2052-proappsupdate2005-02' '/Library/Receipts/FinalCutExpress.pkg|/Library/Receipts/FinalCutProHD4.5.pkg|/Library/Receipts/FinalCutProHDUpdate4.5.pkg|/Library/Receipts/FinalCutPro.pkg' '' '' '1' '1.2.1' '' '' ''
  passo depois 3 '10.3-swcdn-061-2052-proappsupdate2005-02' 'Pro Applications Update 2005-02' '04_10.3_Panther/06_iLife_iWork_ProApps/ProAppsUpdate2005-02.tar' 'http://swcdn.apple.com/content/downloads/36/46/061-2052/SFXSb7rZ73BqHJNsYbRSnKm7mVZjyDCRSk/ProAppsUpdate2005-02.tar' '1361920' '905ba41022eff3d9218863d7c49fd67bc358962c' 'ProAppsUpdate2005-02.pkg' '' '/Library/Receipts/ProAppsUpdate2005-01.pkg|/Applications/Final Cut Express HD.app|/Library/QuickTime/LiveType.component|/System/Library/PrivateFrameworks/LiveType.framework|/Applications/Motion.app|/System/Library/PrivateFrameworks/Helium.framework' '' '' '1' '1.0' '' '' ''
  passo depois 3 '10.3-swcdn-061-2165-motion2.0.1' 'Motion 2.0.1 Update' '04_10.3_Panther/06_iLife_iWork_ProApps/Motion2.0.1.tar' 'http://swcdn.apple.com/content/downloads/63/12/061-2165/q7qZ8wbPgkyMmspK5pC96MvC8fPkgfXVmN/Motion2.0.1.tar' '12421120' 'f143c4b3b4c4b5366bf6173957cd42e4c42710a9' 'Motion2.0.1.pkg' '' '/Applications/Motion.app' '2' '2.0.1' '1' '1.0' '' '' ''
  passo depois 3 '10.3-swcdn-061-2293-soundtrackpro103update' 'Soundtrack Pro Update 1.0.3' '04_10.3_Panther/06_iLife_iWork_ProApps/SoundtrackPro103Update.tar' 'http://swcdn.apple.com/content/downloads/02/62/061-2293/pmWqCWBfzXT94mCcYrFtrVjkdybqSY2GLX/SoundtrackPro103Update.tar' '44206080' '34895ce0f363c681518779bfc2094375f627d28e' 'SoundtrackPro103Update.pkg' '' '/Applications/Soundtrack Pro.app' '1' '' '1' '1.0.3' '' '' ''
  passo depois 3 '10.3-app-itunes-7.7.1' 'iTunes 7.7.1' '04_10.3_Panther/04_Aplicativos/061-5123_iTunes.dmg' 'http://archive.org/download/osx-panther-updates/iTunes7.7.1.dmg' '50702145' '3fdaf990a103799255112dccb0e0c01f28d64937' 'iTunes.mpkg' '' '/Applications/iTunes.app' '' '7.7.1' '0' '7.7.1' '' '' ''
  :
}

SIMULAR=0; LISTA=0; AUTO=0; COM_OPC=0; PASTA_OUTRA=''; ESCOLHIDOS=''
for o_arg in "$@"; do
  case "$o_arg" in
    --simular) SIMULAR=1 ;;
    --lista) LISTA=1 ;;            # lista para o Assistente (janela): uma linha por item
    --automatico) AUTO=1 ;;        # sem perguntas, com marcas @@ para o Assistente
    --com-opcionais) COM_OPC=1 ;;  # no --automatico, instala tambem os opcionais
    --escolhidos=*) ESCOLHIDOS=`echo "$o_arg" | sed 's/^--escolhidos=//'` ;;  # so estes: id,id,id
    --pasta=*) PASTA_OUTRA=`echo "$o_arg" | sed 's/^--pasta=//'` ;;  # onde estao os updates
  esac
done

SCRIPT="$0"
case "$SCRIPT" in /*) ;; *) SCRIPT="`pwd`/$SCRIPT" ;; esac
PASTA=`dirname "$SCRIPT"`
if [ -n "$PASTA_OUTRA" ]; then PASTA="$PASTA_OUTRA"; fi
cd "$PASTA" || exit 1
PASTA=`pwd`

if [ $SIMULAR = 1 ]; then
  DIR_LOG="${TMPDIR:-/tmp}"
elif [ "$MODO" = guiado ]; then
  DIR_LOG="$HOME/Library/Logs"
  mkdir -p "$DIR_LOG" 2>/dev/null
else
  DIR_LOG=/Library/Logs
fi
LOG="$DIR_LOG/MacOSXUpdatesInstaller.log"
ESTADO="$DIR_LOG/MacOSXUpdatesInstaller-$VERSAO_ALVO.feitos"
if [ -n "$ARQUIVO_ESTADO" ] && { [ $SIMULAR = 1 ] || [ -n "$TESTE_INSTALLER" ]; }; then
  ESTADO="$ARQUIVO_ESTADO"; LOG="$ARQUIVO_ESTADO.log"
fi
TRAB="/tmp/mac_updater_work.$$"
VOLUME=''
# Para os testes automaticos: um "installer" de mentira no lugar do verdadeiro.
INSTALLER=/usr/sbin/installer
if [ -n "$TESTE_INSTALLER" ]; then INSTALLER="$TESTE_INSTALLER"; fi
RECIBOS=/Library/Receipts
if [ -n "$TESTE_RECIBOS" ] && [ -n "$TESTE_INSTALLER" ]; then RECIBOS="$TESTE_RECIBOS"; fi
RAIZ=''
if [ -n "$TESTE_RAIZ" ] && [ -n "$TESTE_INSTALLER" ]; then RAIZ="$TESTE_RAIZ"; fi

diga() {
  echo "$*"
  echo "`date '+%Y-%m-%d %H:%M:%S'` $*" >> "$LOG" 2>/dev/null
}

# pergunta "texto" resposta_no_automatico(s/n)
pergunta() {
  printf '%s ' "$1"
  if [ $AUTO = 1 ]; then
    echo "$2"
    p_resp="$2"
  else
    read p_resp
  fi
  case "$p_resp" in s|S|sim|Sim|SIM|y|Y|yes) return 0 ;; esac
  return 1
}

# Marcas para o Assistente (so no --automatico): @@ITEM n total nome, @@OK id, @@FALHOU id,
# @@FIM codigo mensagem. Codigos: 0 concluido, 1 erro, 2 nada a fazer, 3 Combo instalado
# (reiniciar e abrir de novo), 4 falta o Combo, 5 nao consegui baixar, 6 sem espaco. Ao baixar:
# @@BAIXANDO n total nome e @@PROGRESSO bytes total.
marca() {
  if [ $AUTO = 1 ]; then
    m_tipo=$1; shift
    printf '@@%s' "$m_tipo"
    for m_x in "$@"; do printf '\t%s' "$m_x"; done
    printf '\n'
  fi
}

terminar() {
  marca FIM "$1" "$2"
  exit "$1"
}

versao_sistema() {
  if [ -n "$VERSAO_DE_TESTE" ] && { [ $SIMULAR = 1 ] || [ -n "$TESTE_INSTALLER" ]; }; then
    echo "$VERSAO_DE_TESTE"; return
  fi
  v_v=`sw_vers -productVersion 2>/dev/null`
  if [ -z "$v_v" ]; then
    v_v=`sed -n '/<key>ProductVersion<\/key>/{n;s/.*<string>\(.*\)<\/string>.*/\1/p;}' /System/Library/CoreServices/SystemVersion.plist 2>/dev/null`
  fi
  echo "$v_v"
}

# O texto da chave $1 no arquivo de propriedades $2.
valor_do_plist() {
  sed -n "/<key>$1<\\/key>/{n;s/.*<[a-z]*>\\(.*\\)<\\/[a-z]*>.*/\\1/p;}" "$2" 2>/dev/null
}

# A versao do programa em $1 (vazio se nao da para saber). O GarageBand 1 escreve
# "GarageBand 1.1.0 (26)": vale so o numero.
versao_do_programa() {
  p_v=`valor_do_plist CFBundleShortVersionString "$1/Contents/Info.plist"`
  if [ -z "$p_v" ]; then
    p_v=`defaults read "$1/Contents/Info" CFBundleShortVersionString 2>/dev/null`
  fi
  if [ -z "$p_v" ]; then
    p_v=`valor_do_plist CFBundleVersion "$1/Contents/Info.plist"`
  fi
  echo "$p_v" | sed -e 's/^[^0-9]*//' -e 's/[^0-9.].*$//'
}

# A versao $1 e igual ou mais nova que a $2?
versao_serve() {
  echo "$1 $2" | awk '{ split($1, a, "."); split($2, b, ".")
    for (i = 1; i <= 4; i++) { if (a[i] + 0 > b[i] + 0) exit 0; if (a[i] + 0 < b[i] + 0) exit 1 }
    exit 0 }'
}

# O programa que este update atualiza esta neste Mac? Na mesma familia: o update do iPhoto 7 nao
# serve no 6, e o iPhoto 6.0.6 pede ao menos o 6.0.5 (familia "6.0.5"). Varios caminhos separados
# por | : basta um. (O proprio instalador do iTunes traz o programa inteiro: s_exige=0.)
programa_serve() {
  if [ -z "$s_prog" ] || [ "$s_exige" != 1 ]; then return 0; fi
  p_resto="$s_prog"
  while [ -n "$p_resto" ]; do
    p_um=${p_resto%%|*}
    case "$p_resto" in *"|"*) p_resto=${p_resto#*|} ;; *) p_resto='' ;; esac
    if [ ! -d "$RAIZ$p_um" ]; then continue; fi
    if [ -z "$s_familia" ]; then return 0; fi
    p_f=`versao_do_programa "$RAIZ$p_um"`
    if [ -z "$p_f" ]; then return 0; fi
    if [ "${p_f%%.*}" = "${s_familia%%.*}" ] && versao_serve "$p_f" "$s_familia"; then return 0; fi
  done
  return 1
}

# O registro que o Instalador da Apple deixou ($1) e deste pacote ou de um mais novo?
# Mesma versao com data mais antiga (varios pacotes se dizem "1.0") nao serve.
registro_serve() {
  case "$1" in
    com.apple.*)  # pacote do 10.5 em arquivo unico: o registro fica no banco do pkgutil
      if [ -n "$TESTE_RECIBOS" ] && [ -n "$TESTE_INSTALLER" ]; then test -f "$RECIBOS/$1"; return $?; fi
      /usr/sbin/pkgutil --pkg-info "$1" > /dev/null 2>&1; return $? ;;
  esac
  if [ -z "$1" ] || [ ! -d "$RECIBOS/$1" ]; then return 1; fi
  if [ -z "$2" ]; then return 0; fi
  r_v=`versao_do_programa "$RECIBOS/$1"`
  if [ -z "$r_v" ]; then
    # Registro sem versao legivel: o nome so basta quando traz numeros (SecUpd2004-09-07Jag.pkg).
    case "$1" in *[0-9]*) return 0 ;; esac
    return 1
  fi
  versao_serve "$r_v" "$2" || return 1
  if versao_serve "$2" "$r_v" && [ -n "$3" ]; then
    r_d=`valor_do_plist IFPkgBuildDate "$RECIBOS/$1/Contents/Info.plist" | sed 's/[^0-9]//g' | cut -c1-14`
    if [ -n "$r_d" ]; then versao_serve "$r_d" "$3"; return $?; fi
  fi
  return 0
}

ja_feito() {
  # Com programa conhecido, quem manda e a versao que esta no disco: o DVD do iLife, por
  # exemplo, poe um iTunes antigo por cima do novo.
  if [ -n "$s_final" ]; then
    f_v=`versao_do_programa "$RAIZ$s_prog"`
    if [ -n "$f_v" ]; then versao_serve "$f_v" "$s_final"; return $?; fi
    if [ ! -d "$RAIZ$s_prog" ]; then return 1; fi
  fi
  # O recibo que o Instalador da Apple deixa tambem vale (update feito antes, por outro meio).
  if registro_serve "$s_rec" "$s_rver" "$s_rdata"; then return 0; fi
  grep -x "$1" "$ESTADO" > /dev/null 2>&1
}

# Os que o pacote recusou: a janela mostra isso, em vez de oferecer de novo como se nada fosse.
falhou_antes() {
  grep -x "$1" "$ESTADO.falhas" > /dev/null 2>&1
}

marcar_falha() {
  falhou_antes "$1" || echo "$1" >> "$ESTADO.falhas" 2>/dev/null
}

marcar_feito() {
  echo "$1" >> "$ESTADO" 2>/dev/null
}

soma() {
  expr "$1" + 1
}

limpar() {
  if [ -n "$VOLUME" ]; then
    hdiutil detach "$VOLUME" > /dev/null 2>&1 || hdiutil detach "$VOLUME" -force > /dev/null 2>&1
    VOLUME=''
  fi
  rm -rf "$TRAB" 2>/dev/null
}
limpar_tudo() {
  limpar
  if [ -n "$INDICE" ]; then rm -rf "$TRAB.idx" 2>/dev/null; fi
}
INDICE=''
trap limpar_tudo 0
trap 'limpar_tudo; exit 1' 1 2 15

# ---- Lista pronta (LISTA_PRONTA=1): a lista vem com o Assistente e a pasta e a que a pessoa
# escolheu, com os arquivos em qualquer lugar dela. Opcional que nao esta na pasta nao aparece;
# o que o catalogo manda sempre instalar (Combo e seguranca), se faltar, e baixado; o opcional que
# da para baixar e oferecido, e so vem se a pessoa marcar.
# ACHADOS guarda os ids que estao na pasta; JA_ESTAVAM, os que ja estavam instalados no comeco.
ACHADOS=' '; JA_ESTAVAM=' '; REFAZER=' '

tamanho_de() {
  ls -ln "$1" 2>/dev/null | awk 'NR == 1 { print $5 }'
}

fazer_indice() {
  mkdir "$TRAB.idx" || exit 1
  INDICE="$TRAB.idx/arquivos"
  find "$PASTA/" -maxdepth 5 \( -name '*.pkg' -o -name '*.mpkg' \) -prune -print -o \( -name '*.tar' -o -name '*.dmg' \) -print 2>/dev/null > "$INDICE"
}

# O arquivo do passo atual: com o nome da lista ou o nome original da Apple, inteiro (mesmo
# tamanho) ou ja aberto pelo Mac (X.tar -> X.pkg.tar, 10240 bytes menor, ou X.pkg).
achar_no_indice() {
  n_a=${s_arq##*/}; n_b=${s_url##*/}
  n_c=${n_a%.tar}; n_d=${n_b%.tar}
  awk -F/ -v l="$n_a/$n_b/$n_c.pkg.tar/$n_d.pkg.tar/$n_c.mpkg.tar/$n_d.mpkg.tar/$n_c.dmg/$n_d.dmg/$n_c.pkg/$n_d.pkg/$n_c.mpkg/$n_d.mpkg" '
    BEGIN { n = split(l, v, "/") }
    { for (i = 1; i <= n; i++) if (v[i] != "" && $NF == v[i]) { print; break } }' "$INDICE" > "$INDICE.1"
  while read n_x; do
    case "$n_x" in
      */.pkg|*/.mpkg|*/.dmg|*/.tar) continue ;;
      *.pkg.tar|*.mpkg.tar) n_t=`expr "$s_tam" - 10240` ;;
      */"$n_a"|*/"$n_b") n_t=$s_tam ;;
      */"$n_c.dmg"|*/"$n_d.dmg") if [ $s_ess$s_baixa != 11 ]; then continue; fi; n_t='' ;;
      *) n_t='' ;;
    esac
    if [ -z "$s_tam" ] || [ -z "$n_t" ] || [ "`tamanho_de "$n_x"`" = "$n_t" ]; then
      echo "$n_x"; return 0
    fi
  done < "$INDICE.1"
  return 1
}

esta_na_pasta() {
  case "$ACHADOS" in *" $1 "*) return 0 ;; esac
  return 1
}

ja_estava() {
  case "$JA_ESTAVAM" in *" $1 "*) return 0 ;; esac
  return 1
}

# Este ja estava instalado, mas um que entrou agora trouxe arquivos mais antigos por cima?
precisa_refazer() {
  case "$REFAZER" in *" $1 "*) return 0 ;; esac
  return 1
}

# Falta e da para baixar? (no sistema final o Combo nao faz mais falta)
vai_baixar() {
  if [ $LISTA_PRONTA != 1 ] || [ $s_baixa != 1 ]; then return 1; fi
  if [ "$s_fase" = manual ] || esta_na_pasta "$s_id" || ja_feito "$s_id"; then return 1; fi
  if [ "$s_fase" != depois ] && [ "$ATUAL" = "$VERSAO_FINAL" ]; then return 1; fi
  return 0
}

megas() {
  expr \( "${1:-0}" + 500000 \) / 1000000
}

sha1_de() {
  if [ -x /usr/bin/openssl ]; then
    /usr/bin/openssl sha1 "$1" | sed 's/^.*= *//'
  else
    shasum "$1" 2>/dev/null | awk '{ print $1 }'
  fi
}

# Quantos MB livres ha no disco da pasta (vazio se nao da para saber).
megas_livres() {
  df -k "$PASTA" 2>/dev/null | tail -1 | awk '{
    for (i = NF; i > 1; i--) if ($i ~ /^[0-9]+%$/) { printf "%d\n", $(i - 1) / 1000; exit } }'
}

# O endereco do passo atual, na tentativa $1. O archive.org as vezes manda para um servidor que so
# fala o https de hoje: pergunta a ele quais guardam o arquivo (d1 e d2) e vai direto num deles.
endereco() {
  case "$s_url" in
    http://archive.org/download/*)
      e_resto=${s_url#http://archive.org/download/}
      e_item=${e_resto%%/*}
      e_pasta=`resposta_do_archive "$e_item/dir"`
      if [ "$1" = 2 ]; then e_no=`resposta_do_archive "$e_item/d2"`; else e_no=`resposta_do_archive "$e_item/d1"`; fi
      if [ -n "$e_pasta" ] && [ -n "$e_no" ]; then
        echo "http://$e_no$e_pasta/${e_resto#*/}"; return
      fi ;;
  esac
  echo "$s_url"
}

resposta_do_archive() {
  curl -f -s "http://archive.org/metadata/$1" 2>> "$LOG" | sed -e 's/\\//g' -e 's/.*"result" *: *"//' -e 's/".*//' | head -1
}

# Baixa o arquivo do passo atual para a pasta escolhida. A conexao do Mac antigo nao garante quem
# esta do outro lado, por isso so vale se o tamanho e o SHA-1 forem os da lista.
baixar_um() {
  b_opc=''
  case "$s_url" in
    https:*)
      # O servidor de downloads da Apple ainda fala a criptografia do 10.2, mas o Mac antigo nao
      # conhece os certificados de hoje: -k nao os confere. Quem garante o arquivo e o SHA-1.
      if curl --help 2>&1 | grep insecure > /dev/null; then b_opc=-k; fi ;;
  esac
  b_dest="$PASTA/${s_arq##*/}"
  b_parte="$b_dest.baixando"
  marca BAIXANDO "$BAIXAR_N" "$BAIXAR_TOTAL" "$s_nome"
  diga "Baixando $BAIXAR_N de $BAIXAR_TOTAL: $s_nome (`megas "$s_tam"` MB)"
  if touch "$b_parte" 2>/dev/null; then :; else
    diga "   Nao consigo gravar na pasta $PASTA. Escolha uma pasta do disco deste Mac."
    return 1
  fi
  for b_vez in 1 2 3; do
    b_tem=`tamanho_de "$b_parte"`
    if [ "${b_tem:-0}" -gt "$s_tam" ]; then rm -f "$b_parte"; b_tem=0; fi
    if [ "${b_tem:-0}" -lt "$s_tam" ]; then
      b_url=`endereco $b_vez`
      curl $b_opc -f -s -S -L -C "${b_tem:-0}" -o "$b_parte" "$b_url" 2>> "$LOG" &
      b_pid=$!
      while kill -0 $b_pid 2>/dev/null; do
        sleep 2
        b_tem=`tamanho_de "$b_parte"`
        marca PROGRESSO "${b_tem:-0}" "$s_tam"
        if [ $AUTO != 1 ]; then printf '\r   %s de %s MB ' "`megas "$b_tem"`" "`megas "$s_tam"`"; fi
      done
      wait $b_pid
      if [ $AUTO != 1 ]; then echo ""; fi
    fi
    if [ "`tamanho_de "$b_parte"`" = "$s_tam" ]; then
      if [ "`sha1_de "$b_parte"`" = "$s_sha" ]; then
        mv "$b_parte" "$b_dest" || return 1
        b_dono=`ls -ldn "$PASTA" | awk '{ print $3 }'`
        chown "$b_dono" "$b_dest" 2>/dev/null
        echo "$b_dest" >> "$INDICE"
        ACHADOS="$ACHADOS$s_id "
        diga "   Baixado e conferido (SHA-1 certo)."
        return 0
      fi
      diga "   O arquivo veio diferente do original da Apple. Apaguei e vou baixar de novo."
      rm -f "$b_parte"
    fi
  done
  diga "   Nao consegui baixar. Confira se este Mac esta na internet e tente de novo: ele"
  diga "   continua de onde parou."
  return 1
}

# Acha o arquivo: no caminho original, ou pelo nome em qualquer subpasta (copias "achatadas"),
# ou ja aberto pelo Mac (X.tar -> X.pkg.tar, X.pkg ou X.mpkg).
achar_arquivo() {
  if [ $LISTA_PRONTA = 1 ]; then achar_no_indice; return $?; fi
  if [ -e "$PASTA/$1" ]; then echo "$PASTA/$1"; return 0; fi
  a_b=`basename "$1"`
  a_s=`echo "$a_b" | sed 's/\.tar$//'`
  for a_n in "$a_b" "$a_s.pkg.tar" "$a_s.pkg" "$a_s.mpkg"; do
    for a_c in "$PASTA/$a_n" "$PASTA"/*/"$a_n" "$PASTA"/*/*/"$a_n" "$PASTA"/*/*/*/"$a_n"; do
      if [ -e "$a_c" ]; then echo "$a_c"; return 0; fi
    done
  done
  return 1
}

# O pacote principal de um volume ou pasta: .mpkg antes de .pkg, no topo ou numa subpasta.
achar_pacote() {
  for k_c in "$1"/*.mpkg "$1"/*.pkg "$1"/*/*.mpkg "$1"/*/*.pkg; do
    if [ -e "$k_c" ]; then echo "$k_c"; return 0; fi
  done
  return 1
}

# Monta o .dmg. Nao redireciona a saida: se a imagem tiver contrato de licenca, ele aparece
# aqui e quem aceita (Y) e voce. O volume novo e o que aparece em /Volumes depois do attach.
montar() {
  VOLUME=''
  mkdir -p "$TRAB"
  ls -1 /Volumes > "$TRAB/antes" 2>/dev/null
  if hdiutil help 2>&1 | grep -- -nobrowse > /dev/null; then m_opc=-nobrowse; else m_opc=''; fi
  if [ $AUTO = 1 ]; then
    # O usuario ja aceitou os contratos na janela do Assistente; aqui so os confirma.
    yes | hdiutil attach "$1" $m_opc >> "$LOG" 2>&1 || return 1
  else
    hdiutil attach "$1" $m_opc || return 1
  fi
  ls -1 /Volumes > "$TRAB/depois" 2>/dev/null
  comm -13 "$TRAB/antes" "$TRAB/depois" > "$TRAB/novos"
  while read m_v; do
    if [ -z "$VOLUME" ]; then VOLUME="/Volumes/$m_v"; fi
    if achar_pacote "/Volumes/$m_v" > /dev/null; then VOLUME="/Volumes/$m_v"; fi
  done < "$TRAB/novos"
  if [ -z "$VOLUME" ]; then
    diga "   A imagem ja estava aberta. Ejete-a no Finder e rode este arquivo de novo."
    return 1
  fi
  return 0
}

# Abre o arquivo e deixa em PACOTE o .pkg/.mpkg a instalar.
preparar() {
  PACOTE=''
  case "$1" in
    *.dmg)
      montar "$1" || return 1
      PACOTE=`achar_pacote "$VOLUME"` ;;
    *.tar|*.tgz|*.tar.gz)
      rm -rf "$TRAB/tar"
      mkdir -p "$TRAB/tar"
      case "$1" in
        *.tar) (cd "$TRAB/tar" && tar -xf "$1") || return 1 ;;
        *) (cd "$TRAB/tar" && tar -xzf "$1") || return 1 ;;
      esac
      PACOTE=`achar_pacote "$TRAB/tar"`
      if [ -z "$PACOTE" ]; then
        for t_t in "$TRAB/tar"/*.tar "$TRAB/tar"/*/*.tar; do
          if [ -e "$t_t" ]; then (cd "`dirname "$t_t"`" && tar -xf "$t_t") || return 1; fi
        done
        PACOTE=`achar_pacote "$TRAB/tar"`
      fi ;;
    *.pkg|*.mpkg)
      PACOTE="$1" ;;
  esac
  if [ -z "$PACOTE" ]; then
    diga "   Nao achei o pacote de instalacao dentro de `basename "$1"`."
    return 1
  fi
  return 0
}

# Instala um item. Devolve 0 se instalou, 1 se falhou.
instalar() {
  i_arq=`achar_arquivo "$3"`
  if [ -z "$i_arq" ] && [ $SIMULAR = 1 ] && vai_baixar; then
    diga "   (simulado) baixaria e instalaria: $s_url"
    return 0
  fi
  if [ -z "$i_arq" ]; then
    diga "   Arquivo nao encontrado nesta pasta: $3"
    return 1
  fi
  if [ $SIMULAR = 1 ]; then
    diga "   (simulado) abriria `basename "$i_arq"` e rodaria: installer -pkg <pacote> -target /"
    return 0
  fi
  preparar "$i_arq" || { limpar; return 1; }
  diga "   Pacote: `basename "$PACOTE"` (pode levar alguns minutos)"
  echo "----- $2: installer -pkg $PACOTE -target /" >> "$LOG"
  "$INSTALLER" -pkg "$PACOTE" -target / >> "$LOG" 2>&1
  i_ok=$?
  limpar
  return $i_ok
}

# Modo guiado (10.0 e 10.1): abre o arquivo no Finder/Instalador e espera.
abrir_guiado() {
  g_arq=`achar_arquivo "$3"`
  if [ -z "$g_arq" ]; then
    diga "   Arquivo nao encontrado nesta pasta: $3"
    return 1
  fi
  if [ $SIMULAR = 1 ]; then
    diga "   (simulado) abriria `basename "$g_arq"`"
  else
    open "$g_arq"
  fi
  echo "   Abri `basename "$g_arq"`. Se abrir uma janela com o pacote, de dois cliques nele."
  echo "   Siga o Instalador ate o fim. Se ele obrigar a reiniciar, reinicie e abra este"
  echo "   arquivo de novo; no pacote que voce ja instalou, aperte so Enter para pular."
  pergunta "   Terminou? Digite s e Enter (ou so Enter para pular este):" n
}

# Com --escolhidos (as caixas marcadas no Assistente), so entra o que esta nela.
foi_escolhido() {
  if [ -z "$ESCOLHIDOS" ]; then return 0; fi
  case ",$ESCOLHIDOS," in *",$1,"*) return 0 ;; esac
  return 1
}

# A lista e percorrida varias vezes; ACAO diz o que fazer com cada passo.
N_ANTES=0; N_COMBO=0; N_ESS=0; N_OPC=0; N_MANUAL=0; N_PEND=0
FEITOS=0; FALHAS=0; PULADOS=0; ATUAL_N=0; TOTAL_N=0; QUER_OPC=0; PAROU=0; PAROU_EM=''
passo() {
  s_fase=$1; s_ess=$2; s_id=$3; s_nome=$4; s_arq=$5; s_url=$6; s_tam=$7; s_sha=$8; s_rec=$9
  # Na lista pronta: 1 = essencial, 2 = essencial que o app baixa se faltar, 0 = opcional,
  # 3 = opcional que da para baixar. O ${10} (se_falta) sao os pacotes mais
  # novos que trazem tudo o que este traz: com eles na pasta, este nao precisa.
  # ${11} a ${14}: o programa que ele atualiza, a familia, a versao em que fica e se o exige.
  # ${15} e ${16}: a versao e a data do pacote, para comparar com o registro da Apple ($9).
  # ${17}: os que vem depois e trazem versoes mais novas dos mesmos arquivos.
  s_prog=${11}; s_familia=${12}; s_final=${13}; s_exige=${14}; s_rver=${15}; s_rdata=${16}
  # ${18}: de quem ele e so um pedaco (os do iTunes no 10.5): vai junto, sem aparecer na lista.
  s_depois=${17}; s_junto=${18}; s_baixa=0
  case "$s_ess" in
    2) s_ess=1; s_baixa=1 ;;
    3) s_ess=0; s_baixa=1 ;;
  esac
  if [ "$ACAO" = indexar ]; then
    if [ $LISTA_PRONTA = 1 ] && achar_no_indice > /dev/null; then ACHADOS="$ACHADOS$s_id "; fi
    if ja_feito "$s_id"; then JA_ESTAVAM="$JA_ESTAVAM$s_id "; fi
    return 0
  fi
  if [ $LISTA_PRONTA = 1 ]; then
    if esta_na_pasta "$s_id"; then
      :
    elif [ $s_baixa = 1 ]; then
      # Opcional so e baixado se a pessoa marcou; sem marcar, so aparece na lista.
      if [ "$s_ess" != 1 ] && [ -z "$ESCOLHIDOS" ]; then
        case "$ACAO" in lista_maquina) ;; *) return 0 ;; esac
      fi
    else
      return 0
    fi
    if [ -n "${10}" ]; then
      s_dispensa=1
      for s_x in ${10}; do esta_na_pasta "$s_x" || ja_estava "$s_x" || s_dispensa=0; done
      if [ $s_dispensa = 1 ]; then return 0; fi
    fi
    if programa_serve; then :; else
      case "$ACAO" in
        listar) echo "   - [fora     ] $s_nome (o programa dele nao esta neste Mac)" ;;
        lista_maquina) printf 'FORA\t%s\t%s\t%s\n' "$s_id" "$s_nome" "$s_prog" ;;
      esac
      return 0
    fi
  fi
  if [ "$ACAO" = lista_maquina ]; then
    if [ -n "$s_junto" ]; then return 0; fi
  else
    foi_escolhido "${s_junto:-$s_id}" || precisa_refazer "$s_id" || return 0
  fi
  case "$ACAO" in
    contar_baixar)
      if vai_baixar; then
        BAIXAR_TOTAL=`soma $BAIXAR_TOTAL`
        s_mb=`megas "$s_tam"`
        BAIXAR_MB=`expr $BAIXAR_MB + $s_mb + 1`
      fi ;;
    baixar)
      if [ -z "$PAROU_EM" ] && vai_baixar; then
        BAIXAR_N=`soma $BAIXAR_N`
        if baixar_um; then :
        elif [ "$s_ess" = 1 ]; then PAROU_EM="$s_nome"
        else diga "   E opcional: sigo sem ele."; fi
      fi ;;
    contar)
      if [ "$s_fase" != manual ]; then
        if ja_feito "$s_id"; then
          :
        elif [ "$s_fase" = depois ] || [ "$ATUAL" != "$VERSAO_FINAL" ]; then
          N_PEND=`soma $N_PEND`
        fi
      fi
      case "$s_fase" in
        antes) N_ANTES=`soma $N_ANTES` ;;
        combo) N_COMBO=`soma $N_COMBO` ;;
        manual) N_MANUAL=`soma $N_MANUAL` ;;
        depois) if [ "$s_ess" = 1 ]; then N_ESS=`soma $N_ESS`; else N_OPC=`soma $N_OPC`; fi ;;
      esac ;;
    listar)
      if [ "$s_fase" = manual ]; then return 0; fi
      if [ "$s_ess" = 1 ]; then s_tipo='essencial'; else s_tipo='opcional '; fi
      if ja_feito "$s_id"; then s_tipo='ja feito '; fi
      if [ "$s_fase" != depois ] && [ "$ATUAL" = "$VERSAO_FINAL" ]; then s_tipo='ja feito '; fi
      if vai_baixar; then
        echo "   - [$s_tipo] $s_nome (vai baixar, `megas "$s_tam"` MB)"
      else
        echo "   - [$s_tipo] $s_nome"
      fi ;;
    listar_manual)
      if [ "$s_fase" = manual ]; then echo "   - $s_nome ($s_arq)"; fi ;;
    lista_maquina)
      s_feito=0
      if ja_feito "$s_id"; then s_feito=1; fi
      if [ "$s_fase" != depois ] && [ "$s_fase" != manual ] && [ "$ATUAL" = "$VERSAO_FINAL" ]; then s_feito=1; fi
      if [ $s_feito = 0 ] && falhou_antes "$s_id"; then s_feito=2; fi
      s_achado=`achar_arquivo "$s_arq"`
      s_falta=''
      if vai_baixar; then s_falta=$s_tam; fi
      printf 'ITEM\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$s_fase" "$s_ess" "$s_id" "$s_nome" "$s_arq" "$s_achado" "$s_feito" "$s_falta" ;;
    antes|combo|depois)
      if [ "$s_fase" != "$ACAO" ]; then return 0; fi
      if [ $PAROU = 1 ]; then return 0; fi
      if precisa_refazer "$s_id"; then
        if achar_arquivo "$s_arq" > /dev/null; then :; else
          diga "   ATENCAO: instale de novo o $s_nome, que nao esta nesta pasta: um dos que entraram"
          diga "   agora trouxe arquivos mais antigos que os dele."
          return 0
        fi
        TOTAL_N=`soma $TOTAL_N`
        diga ""
        diga "O proximo ja estava instalado. Vai de novo, para as versoes mais novas ficarem por cima."
      else
        if [ "$s_ess" != 1 ] && [ $QUER_OPC != 1 ]; then return 0; fi
        if ja_feito "$s_id"; then return 0; fi
      fi
      ATUAL_N=`soma $ATUAL_N`
      diga ""
      marca ITEM "$ATUAL_N" "$TOTAL_N" "$s_nome"
      diga "Instalando $ATUAL_N de $TOTAL_N: $s_nome"
      if [ "$MODO" = guiado ]; then
        if abrir_guiado "$s_fase" "$s_nome" "$s_arq"; then
          marcar_feito "$s_id"; FEITOS=`soma $FEITOS`
        else
          PULADOS=`soma $PULADOS`
        fi
        return 0
      fi
      if instalar "$s_fase" "$s_nome" "$s_arq"; then
        diga "   Concluido."
        marcar_feito "$s_id"; FEITOS=`soma $FEITOS`
        for s_x in $s_depois; do
          if ja_estava "$s_x"; then REFAZER="$REFAZER$s_x "; fi
        done
        marca OK "$s_id"
      elif [ "$s_ess" = 1 ] && [ "$s_fase" != antes ] && [ $LISTA_PRONTA$s_baixa != 10 ]; then
        diga "   ERRO: nao consegui instalar $s_nome."
        diga "   Veja o motivo no registro: $LOG"
        diga "   Depois de resolver, rode este arquivo de novo: ele continua deste ponto."
        marcar_falha "$s_id"
        FALHAS=`soma $FALHAS`; PAROU=1; PAROU_EM="$s_nome"
        marca FALHOU "$s_id"
      else
        diga "   Nao instalou (talvez nao sirva para este Mac, ou o programa nao esteja instalado). Sigo com os proximos."
        marcar_falha "$s_id"
        FALHAS=`soma $FALHAS`
        marca FALHOU "$s_id"
      fi ;;
  esac
}

reiniciar() {
  if [ $SIMULAR = 1 ]; then diga "(simulado) reiniciaria o Mac agora"; return 0; fi
  if [ "$MODO" = guiado ]; then
    echo "Reinicie pelo menu Apple > Reiniciar."
    return 0
  fi
  diga "Reiniciando..."
  /sbin/shutdown -r now
}

# ---------------------------------------------------------------- inicio
ATUAL=`versao_sistema`
echo ""
echo "=== Instalador de updates do $NOME_SISTEMA ==="
echo "Este Mac: Mac OS X ${ATUAL:-desconhecido}. Pasta: $PASTA"
if [ $SIMULAR = 1 ]; then echo "(SIMULACAO: nada sera instalado)"; fi
case "$ATUAL" in
  "$VERSAO_ALVO"|"$VERSAO_ALVO".*) ;;
  *)
    echo "Este instalador e para o $NOME_SISTEMA. Use o arquivo INSTALAR_ da versao deste Mac."
    if [ $LISTA = 1 ]; then printf 'ERRO\tversao\t%s\t%s\n' "$ATUAL" "$VERSAO_ALVO"; fi
    terminar 1 "versao errada" ;;
esac

if [ $LISTA = 1 ]; then
  if [ $LISTA_PRONTA = 1 ]; then fazer_indice; ACAO=indexar; lista; fi
  # "escolher": este script aceita --escolhidos (os gravados ate a versao 1.7 do app, nao).
  printf 'SISTEMA\t%s\t%s\t%s\t%s\tescolher\n' "$ATUAL" "$VERSAO_ALVO" "$VERSAO_FINAL" "$MODO"
  ACAO=lista_maquina; lista
  exit 0
fi

if [ $AUTO = 1 ] && [ "$MODO" = guiado ]; then
  echo "No Mac OS X $ATUAL nao ha instalacao automatica: use este arquivo no Terminal."
  terminar 1 "sem instalacao automatica no $ATUAL"
fi

if [ "$MODO" = silencioso ] && [ $SIMULAR = 0 ] && [ -z "$TESTE_INSTALLER" ] && [ "`id -u`" != 0 ]; then
  if [ $AUTO = 1 ]; then terminar 1 "precisa rodar como administrador"; fi
  echo ""
  echo "Ele precisa da senha de administrador deste Mac (pede uma vez so)."
  exec sudo /bin/sh "$SCRIPT" "$@"
  exit 1
fi
if [ $AUTO = 1 ] && [ $COM_OPC = 1 ]; then QUER_OPC=1; fi
if [ -n "$ESCOLHIDOS" ]; then QUER_OPC=1; fi

if [ $LISTA_PRONTA = 1 ]; then fazer_indice; fi
ACAO=indexar; lista
ACAO=contar; lista
diga "Inicio: Mac OS X $ATUAL, modo $MODO"
echo ""
echo "Na pasta ha, na ordem de instalacao:"
ACAO=listar; lista
if [ $N_MANUAL -gt 0 ]; then
  echo ""
  echo "Ficam de fora (faca a mao, seguindo as instrucoes da Apple):"
  ACAO=listar_manual; lista
fi
echo ""
if [ $N_PEND = 0 ]; then
  diga "Tudo desta lista ja foi instalado neste Mac. Nada a fazer."
  terminar 2 "nada a fazer"
fi
if [ "$MODO" = guiado ]; then
  echo "O Mac OS X $ATUAL nao tem instalacao automatica (o comando installer so existe a"
  echo "partir do 10.2). Vou abrir cada pacote na ordem; instale cada um no Instalador da"
  echo "Apple e volte para esta janela."
else
  echo "Os pacotes serao instalados sem abrir o Instalador e sem reiniciar no meio. Ao"
  echo "continuar, voce aceita os contratos de licenca da Apple de cada pacote (o instalador"
  echo "automatico nao os mostra)."
fi
pergunta "Comecar? Digite s e Enter:" s || { echo "Nada foi instalado."; terminar 2 "cancelado"; }

# Lista pronta: baixa primeiro tudo o que falta; so depois comeca a instalar.
BAIXAR_N=0; BAIXAR_TOTAL=0; BAIXAR_MB=0
ACAO=contar_baixar; lista
if [ $BAIXAR_TOTAL -gt 0 ] && [ $SIMULAR = 0 ]; then
  LIVRES=`megas_livres`
  if [ -n "$LIVRES" ] && [ "$LIVRES" -lt "$BAIXAR_MB" ]; then
    diga "Faltam uns $BAIXAR_MB MB para baixar, e o disco desta pasta so tem $LIVRES MB livres."
    terminar 6 "$BAIXAR_MB MB (livres: $LIVRES MB)"
  fi
  ACAO=baixar; lista
  if [ -n "$PAROU_EM" ]; then terminar 5 "$PAROU_EM"; fi
fi

# Etapa 1: o Combo (e o que so instala antes dele), se o sistema ainda nao esta no final.
if [ "$ATUAL" != "$VERSAO_FINAL" ]; then
  if [ $N_COMBO -gt 0 ]; then
    TOTAL_N=`expr $N_ANTES + $N_COMBO`
    QUER_OPC=1
    ACAO=antes; lista
    ACAO=combo; lista
    if [ $PAROU = 1 ]; then terminar 1 "$PAROU_EM"; fi
    diga ""
    diga "O sistema foi atualizado para o $VERSAO_FINAL. O Mac precisa reiniciar 1 vez agora."
    diga "Depois de reiniciar, de dois cliques de novo neste arquivo para instalar o resto."
    if pergunta "Reiniciar agora? Digite s e Enter:" n; then reiniciar; fi
    terminar 3 "$VERSAO_FINAL"
  fi
  echo ""
  echo "ATENCAO: o Combo do $VERSAO_FINAL nao esta nesta pasta, e este Mac esta no $ATUAL."
  echo "Varios updates so instalam no $VERSAO_FINAL: o certo e baixar o Combo e rodar de novo."
  pergunta "Continuar mesmo assim? Digite s e Enter:" n || terminar 4 "$VERSAO_FINAL"
fi

# Etapa 2: todo o resto, em sequencia.
if [ $N_OPC -gt 0 ]; then
  echo ""
  if [ $AUTO = 1 ] || [ -n "$ESCOLHIDOS" ]; then
    :
  elif pergunta "Instalar tambem os opcionais da lista ($N_OPC: programas e drivers, so servem se voce os usa)? Digite s e Enter:" n; then
    QUER_OPC=1
  fi
fi
TOTAL_N=$N_ESS
if [ $QUER_OPC = 1 ]; then TOTAL_N=`expr $N_ESS + $N_OPC`; fi
ATUAL_N=0
ACAO=depois; lista
if [ $PAROU = 1 ]; then terminar 1 "$PAROU_EM"; fi

if [ "$VERSAO_ALVO" = 10.5 ] && [ "$MODO" = silencioso ] && [ -x /usr/bin/update_dyld_shared_cache ]; then
  diga "Atualizando o cache do sistema (deixa a inicializacao mais rapida)..."
  if [ $SIMULAR = 1 ]; then diga "(simulado) update_dyld_shared_cache -force"; else /usr/bin/update_dyld_shared_cache -force >> "$LOG" 2>&1; fi
fi

diga ""
diga "Pronto: $FEITOS instalado(s), $FALHAS com problema, $PULADOS pulado(s)."
if [ $N_MANUAL -gt 0 ]; then
  diga "Lembre de fazer a mao, se servirem para este Mac:"
  ACAO=listar_manual; lista
fi
if [ $FEITOS -gt 0 ]; then
  if pergunta "Reiniciar agora? Digite s e Enter (ou so Enter para reiniciar depois):" n; then reiniciar; fi
fi
terminar 0 "$FEITOS instalado(s), $FALHAS com problema"
