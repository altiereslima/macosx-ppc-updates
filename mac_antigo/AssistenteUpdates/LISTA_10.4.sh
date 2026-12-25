#!/bin/sh
# INSTALAR_10.4_Tiger.command
# Gerado pelo Baixador de Updates do Mac OS X PowerPC em 2026-12-24 21:18.
# Instala os updates do Mac OS X 10.4 Tiger que estao nesta pasta, na ordem certa.
#
# COMO USAR, NO MAC ANTIGO:
#   1. Deixe este arquivo na mesma pasta dos instaladores (pode ser a pasta inteira copiada
#      do outro Mac, ou tudo baixado para a mesma pasta pelo Compartilhar na Rede).
#   2. De dois cliques neste arquivo. Se o Mac nao deixar abrir, abra o Terminal
#      (Aplicativos > Utilitarios), digite  sh  e um espaco, arraste este arquivo para a
#      janela do Terminal e aperte Enter.
#   3. Digite a senha de administrador quando ele pedir (uma vez so).
#
# Para so ver o que ele faria, sem instalar nada:  sh INSTALAR_10.4_Tiger.command --simular
# Registro: /Library/Logs/MacOSXUpdatesInstaller.log (abre no Console).

VERSAO_ALVO='10.4'
NOME_SISTEMA='Mac OS X 10.4 Tiger'
VERSAO_BASE='10.4'
VERSAO_FINAL='10.4.11'
MODO='silencioso'
LISTA_PRONTA=1

# fase  essencial  id  nome  arquivo (relativo a esta pasta)
lista() {
  passo combo 2 '10.4-sys-combo-10.4.11' 'Mac OS X 10.4.11 Combo Update (Client PPC)' '05_10.4_Tiger/01_Sistema_e_Combos/MacOSXUpdCombo10.4.11PPC.dmg' 'https://download.info.apple.com/Mac_OS_X/061-3461.20071114.8Uy45/MacOSXUpdCombo10.4.11PPC.dmg' '189552989' '3d403bfa769424c61a3cfac173f8527658f9d4af' '' '' '' '' '' '' '' '' '' ''
  passo depois 2 '10.4-swcdn-061-2071-java131and142release2' 'Java 1.3.1 and 1.4.2 Release 2 2.0' '05_10.4_Tiger/03_Java_e_Runtimes/Java131and142Release2.tar' 'http://swcdn.apple.com/content/downloads/46/63/061-2071/3bW2nCmk6h4ckp5WstM2Qbw5pZKW56j7hG/Java131and142Release2.tar' '47513600' '147281aa86a185374360d4f421300fb4098fcc84' 'Java131and142Release2.pkg' '' '' '' '' '' '1.0' '' '10.4-swcdn-061-2242-j2se50release4 10.4-rt-java-r5 10.4-rt-java-r6 10.4-rt-java-r7 10.4-rt-java-r9' ''
  passo depois 2 '10.4-swcdn-061-2242-j2se50release4' 'J2SE 5.0 Release 4' '05_10.4_Tiger/03_Java_e_Runtimes/J2SE50Release4.tar' 'http://swcdn.apple.com/content/downloads/06/24/061-2242/TLFnnWPZmjbXBjsx5zSPdRxxqH869Nfchv/J2SE50Release4.tar' '41226240' '5149af390846ec9682aaffbd324aa8bae40060de' 'J2SE50Release4.pkg' '' '' '' '' '' '4.0' '' '10.4-rt-java-r5 10.4-rt-java-r6 10.4-rt-java-r7 10.4-rt-java-r9' ''
  passo depois 2 '10.4-sys-x11-1.1.3' 'X11 Update 2006 (1.1.3)' '05_10.4_Tiger/01_Sistema_e_Combos/X11Update2006.tar' 'http://swcdn.apple.com/content/downloads/35/54/061-2900/Mcx8QYtWqgBfBKXYQsJYxzKJP66893vWdr/X11Update2006.tar' '53483520' '499f66d14b8cb50f63d0e72824eabe045ede6405' 'X11Update2006.pkg' '' '/Library/Receipts/X11User.pkg' '10' '' '1' '1.1.3' '' '10.4-sec-2009-005' ''
  passo depois 2 '10.4-rt-java-r5' 'Java for Mac OS X 10.4 Release 5' '05_10.4_Tiger/03_Java_e_Runtimes/JavaForMacOSX10.4Release5.tar' 'http://swcdn.apple.com/content/downloads/13/10/061-2828/rhxTG6vG9ZNgc3Bnc4nWJTyZ38q8YzgPgd/JavaForMacOSX10.4Release5.tar' '85125120' '9fb112413137737353702a89ee23e725d22b96b3' 'JavaForMacOSX10.4Release5.pkg' '' '' '' '' '' '5.0' '' '10.4-rt-java-r6 10.4-rt-java-r7 10.4-rt-java-r9' ''
  passo depois 2 '10.4-rt-java-r6' 'Java for Mac OS X 10.4 Release 6' '05_10.4_Tiger/03_Java_e_Runtimes/JavaForMacOSX10.4Release6.tar' 'http://swcdn.apple.com/content/downloads/46/14/061-4072/HF4h43Pg5Z3NXyhgfYZkQZrb3yw77SpPgr/JavaForMacOSX10.4Release6.tar' '84572160' '9eb57e5258163ee5ca080d69f2896acb97e3b725' 'JavaForMacOSX10.4Release6.pkg' '' '' '' '' '' '1.0' '' '10.4-rt-java-r7 10.4-rt-java-r9' ''
  passo depois 2 '10.4-rt-java-r7' 'Java for Mac OS X 10.4 Release 7' '05_10.4_Tiger/03_Java_e_Runtimes/JavaForMacOSX10.4Release7.tar' 'http://swcdn.apple.com/content/downloads/14/31/061-4471/hqHbzHLQ9cN25y6cx9CsXYqHXnB5cKSL8j/JavaForMacOSX10.4Release7.tar' '84561920' '118ca85368fa506640b057b62c283ab4a4cbfaae' 'JavaForMacOSX10.4Release7.pkg' '' '' '' '' '' '1.0' '' '10.4-rt-java-r9' ''
  passo depois 1 '10.4-rt-java-r8' 'Java for Mac OS X 10.4 Release 8' '05_10.4_Tiger/03_Java_e_Runtimes/JavaForMacOSX10.4Release8.tar' 'http://swcdn.apple.com/content/downloads/57/23/061-5907/HyzvXPKt4mRh4gd3N4TngbbJSmmDHCYXBX/JavaForMacOSX10.4Release8.tar' '2355200' '' 'JavaForMacOSX10.4Release8.pkg' '10.4-rt-java-r9' '' '' '' '' '1.0' '' '' ''
  passo depois 2 '10.4-rt-java-r9' 'Java for Mac OS X 10.4 Release 9' '05_10.4_Tiger/03_Java_e_Runtimes/JavaForMacOSX10.4Release9.tar' 'http://swcdn.apple.com/content/downloads/37/29/061-6615/Nqfgpx7f9T3Gs26LhBkcvHPNfNzcxKHK9w/JavaForMacOSX10.4Release9.tar' '85032960' 'f83aedd6facdea9c924806141945b58f2ed1ba92' 'JavaForMacOSX10.4Release9.pkg' '' '' '' '' '' '1.0' '' '' ''
  passo depois 2 '10.4-sec-2009-005' 'Security Update 2009-005 (10.4.11 Client PPC)' '05_10.4_Tiger/02_Seguranca/SecUpd2009-005PPC.tar' 'http://swcdn.apple.com/content/downloads/35/23/zz061-7099/WBngStTWccChjnKtWH75V3NLHMx7XSB5cx/SecUpd2009-005PPC.tar' '83650560' 'a2672c3293cc120ce742e765ee66e266fadf1121' 'SecUpd2009-005PPC.pkg' '' '' '' '' '' '1.0' '' '10.4-app-safari-4.1.3' ''
  passo depois 3 '10.4-sys-voices-1.0.1' 'GarageBand Jam Pack Voices Update 1.0.1' '05_10.4_Tiger/06_iLife_iWork_ProApps/Voices_101.tar' 'http://swcdn.apple.com/content/downloads/61/52/061-3843/7vxKNqTLKvPxv7jRfKQQ6p7WWBTCwr53m2/Voices_101.tar' '1044480' 'b395f6d8bb931ad8143da1071928f7a5f03b7977' 'Voices_101.pkg' '' '' '' '' '' '1.0.1' '' '' ''
  passo depois 3 '10.4-swcdn-061-1822-dvdplayerupdate' 'DVD Player 4.6' '05_10.4_Tiger/04_Aplicativos/DVDPlayerUpdate.tar' 'http://swcdn.apple.com/content/downloads/05/49/061-1822/f83GxHmwc5R6k7CJ7MThhnXpXHwpmqPQxQ/DVDPlayerUpdate.tar' '10321920' '08bd547420859640794f1af118c9be426f68aef5' 'DVDPlayerUpdate.pkg' '' '' '' '' '' '4.6' '' '' ''
  passo manual 0 '10.4-fw-imac-sleeplight-1.0' 'iMac G5 Sleep Light Update 1.0' '05_10.4_Tiger/05_Drivers_e_Firmwares/iMacSleepLightUpdateTiger.tar' 'http://swcdn.apple.com/content/downloads/28/13/061-1861/976Mmmn62JQpjFbx4SNvVyZmhdvyjY3sg8/iMacSleepLightUpdateTiger.tar' '880640' '' 'iMacSleepLightUpdateTiger.pkg' '' '' '' '' '' '1.0' '20050625165649' '' ''
  passo depois 3 '10.4-swcdn-061-2087-logicpro711updater' 'Logic Pro Update 7.1.1' '05_10.4_Tiger/06_iLife_iWork_ProApps/LogicPro711Updater.tar' 'http://swcdn.apple.com/content/downloads/50/01/061-2087/K2JMWHwBc7vJJjjfvb57CFgPz2jm2ghLg2/LogicPro711Updater.tar' '15779840' '3fd70bf35d0ed5dd8997502c2f1335cb1ef6eb6c' 'LogicPro711Updater.pkg' '' '/Applications/Logic Pro.app' '7' '7.1.1' '1' '7.1.1' '' '10.4-swcdn-061-2418-logicpro7.2.1 10.4-swcdn-061-2732-logicpro7.2.3 10.4-swcdn-022-3851-logicpro8.0.2update' ''
  passo depois 3 '10.4-swcdn-061-2089-logicexpress711updater' 'Logic Express Update 7.1.1' '05_10.4_Tiger/06_iLife_iWork_ProApps/LogicExpress711Updater.tar' 'http://swcdn.apple.com/content/downloads/08/54/061-2089/gDHcNvkJC42whwXm3j2j8zkskkXS6FSmRk/LogicExpress711Updater.tar' '6799360' 'e1b6d0c6b3d2a26816586829d8564ad0af2d9646' 'LogicExpress711Updater.pkg' '' '/Applications/Logic Express.app' '7' '7.1.1' '1' '7.1.1' '' '10.4-swcdn-061-2420-logicexpress7.2.1 10.4-swcdn-061-2734-logicexpress7.2.3 10.4-swcdn-022-3856-logicexpress8.0.2update' ''
  passo manual 0 '10.4-fw-pmg5-10.4' 'Power Mac G5 (Late 2004) System Firmware Update 1.1' '05_10.4_Tiger/05_Drivers_e_Firmwares/PMG5FirmwareUpdate10.4.tar' 'http://swcdn.apple.com/content/downloads/30/44/061-2377/kvNpKSdmNkShf9S7xSJ37KKxSKvPzRFjLc/PMG5FirmwareUpdate10.4.tar' '798720' '' 'PMG5FirmwareUpdate10.4.pkg' '' '' '' '' '' '1.1' '' '' ''
  passo depois 3 '10.4-swcdn-061-2386-garageband-302' 'GarageBand Update 3.0.2' '05_10.4_Tiger/06_iLife_iWork_ProApps/GarageBand_302.tar' 'http://swcdn.apple.com/content/downloads/32/58/061-2386/L5xDxHp7gk3vyJYS5gtXhGMRm5YYwq2Hvy/GarageBand_302.tar' '33802240' '1be117b1d3e00b254c1f6ab53db3a3c971f47dff' 'GarageBand_302.pkg' '' '/Applications/GarageBand.app' '3' '3.0.2' '1' '3.0.2' '' '10.4-swcdn-061-2753-garageband-304 10.4-swcdn-061-4088-garageband-411 10.4-swcdn-061-4293-garageband-412' ''
  passo depois 3 '10.4-swcdn-061-2508-keynote3.0.1v2' 'Keynote Update 3.0.1v2' '05_10.4_Tiger/06_iLife_iWork_ProApps/Keynote3.0.1v2.tar' 'http://swcdn.apple.com/content/downloads/23/15/061-2508/Yj7WgHcq5GZCtCvzjLxKsszt9SsFfB6DvD/Keynote3.0.1v2.tar' '42024960' '2d197ced54062420c90bc9f38eb495873bb93c9c' 'Keynote3.0.1v2.pkg' '' '/Applications/iWork '\''06/Keynote.app' '3' '3.0.1' '1' '1.0' '' '10.4-swcdn-061-2746-keynote3.0.2' ''
  passo depois 3 '10.4-swcdn-061-2510-pages2.0.1v2' 'Pages Update 2.0.1v2' '05_10.4_Tiger/06_iLife_iWork_ProApps/Pages2.0.1v2.tar' 'http://swcdn.apple.com/content/downloads/28/18/061-2510/tXrX8ZRspRydnLRT95Yn9kxqHXS3pTwg2n/Pages2.0.1v2.tar' '23070720' '752d2ce70a5ff7627a6a04786330e309bb454917' 'Pages2.0.1v2.pkg' '' '/Applications/iWork '\''06/Pages.app' '2' '2.0.1' '1' '1.0' '' '10.4-swcdn-061-2744-pages2.0.2' ''
  passo depois 0 '10.4-swcdn-061-2459-imovie-602' 'iMovie HD Update 6.0.2' '05_10.4_Tiger/06_iLife_iWork_ProApps/iMovie_602.tar' 'http://swcdn.apple.com/content/downloads/32/49/061-2459/8WQHfgTLzhZbGp6WQJSnmBz69Ddxbctk9K/iMovie_602.tar' '7352320' '' 'iMovie_602.pkg' '10.4-swcdn-061-2433-imovie-602combo' '/Applications/iMovie HD.app' '6' '6.0.2' '1' '6.0.2' '' '10.4-swcdn-061-2748-imovie-603' ''
  passo depois 3 '10.4-swcdn-061-2433-imovie-602combo' 'iMovie HD Combo Update 6.0.2' '05_10.4_Tiger/06_iLife_iWork_ProApps/iMovie_602Combo.tar' 'http://swcdn.apple.com/content/downloads/24/49/061-2433/yXqzBr67ZVg48bbvn9S9ftSx8Wxzb6RYcH/iMovie_602Combo.tar' '57231360' 'b0482e1e347e684c01e9aa64e12b7e4b30305da5' 'iMovie_602Combo.pkg' '' '/Applications/iMovie HD.app' '6' '6.0.2' '1' '6.0.2' '' '10.4-swcdn-061-2748-imovie-603' ''
  passo depois 3 '10.4-swcdn-061-2418-logicpro7.2.1' 'Logic Pro 7.2.1' '05_10.4_Tiger/06_iLife_iWork_ProApps/LogicPro7.2.1.tar' 'http://swcdn.apple.com/content/downloads/30/16/061-2418/psJDcXkQNwszFTJHmNFhmZ9XKgG7VBTJ4m/LogicPro7.2.1.tar' '31447040' '517231404107621d8f5be0fe61ef24e9a941ca30' 'LogicPro7.2.1.pkg' '' '/Applications/Logic Pro.app' '7' '7.2.1' '1' '1.0' '' '10.4-swcdn-061-2732-logicpro7.2.3 10.4-swcdn-022-3851-logicpro8.0.2update 10.4-swcdn-022-3851-logicnode8.0.2update' ''
  passo depois 3 '10.4-swcdn-061-2420-logicexpress7.2.1' 'Logic Express 7.2.1' '05_10.4_Tiger/06_iLife_iWork_ProApps/LogicExpress7.2.1.tar' 'http://swcdn.apple.com/content/downloads/32/43/061-2420/8w9Y4bY6H7pSnfYwYwWqCSBHRwSmyg26c9/LogicExpress7.2.1.tar' '18001920' '97b36a9c60012ad064062b390955e9a3a24419d2' 'LogicExpress7.2.1.pkg' '' '/Applications/Logic Express.app' '7' '7.2.1' '1' '7.2.1' '' '10.4-swcdn-061-2734-logicexpress7.2.3 10.4-swcdn-022-3856-logicexpress8.0.2update' ''
  passo depois 3 '10.4-swcdn-061-2549-iweb-111' 'iWeb Update 1.1.1' '05_10.4_Tiger/06_iLife_iWork_ProApps/iWeb_111.tar' 'http://swcdn.apple.com/content/downloads/41/04/061-2549/BC7M88gK4ZRQ6tZkX222X7kJnGGxH5gRGn/iWeb_111.tar' '99860480' 'bdf8be72082e158db815b5b9f206bb1024c14127' 'iWeb_111.pkg' '' '/Applications/iWeb.app' '1' '1.1.1' '1' '1.1.1' '' '10.4-swcdn-061-2577-iweb-112 10.4-swcdn-061-4285-iweb-203 10.4-swcdn-061-4806-iweb-204' ''
  passo depois 3 '10.4-swcdn-061-2518-fxplug' 'Pro Applications Update 2006-01 - FxPlug' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-2518_FxPlug.tar' 'http://swcdn.apple.com/content/downloads/03/58/061-2518/WvZd97ygcXbbfjTfLpZY5GvgNCQQV7F23q/FxPlug.tar' '686080' '6dfc9c814efd2c7b4bc1333b3b3c70a8c7e71064' 'FxPlug.pkg' '' '' '' '' '' '1.0.3' '' '10.4-swcdn-061-2638-compressorupdate2.3 10.4-swcdn-061-2640-qmasterupdate2.3 10.4-swcdn-061-2644-fxplug 10.4-swcdn-022-3271-pluginmanager 10.4-swcdn-061-3405-pluginmanager 10.4-swcdn-061-4424-pluginmanager' ''
  passo depois 3 '10.4-swcdn-061-2543-iphoto-604' 'iPhoto Update 6.0.4' '05_10.4_Tiger/06_iLife_iWork_ProApps/iPhoto_604.tar' 'http://swcdn.apple.com/content/downloads/02/19/061-2543/brcPHBc69Jtc9qVPKZZ4vFmBSsDqn9kP2N/iPhoto_604.tar' '38123520' '5bf2864ecbe112171b991a49348569a9549f02fd' 'iPhoto_604.pkg' '' '/Applications/iPhoto.app' '6' '6.0.4' '1' '6.0.4' '' '10.4-swcdn-061-2700-iphoto-605 10.4-swcdn-061-3866-iphoto-710 10.4-swcdn-061-4492-iphoto-714 10.4-swcdn-061-5569-iphoto-715' ''
  passo depois 3 '10.4-swcdn-061-2492-motionupdate2.1.2' 'Motion Update 2.1.2 - MotionUpdate2.1.2' '05_10.4_Tiger/06_iLife_iWork_ProApps/MotionUpdate2.1.2.tar' 'http://swcdn.apple.com/content/downloads/24/48/061-2492/GZXsPk6YMKQHHgj54kmp3m5K7pRhrDV7n3/MotionUpdate2.1.2.tar' '12513280' 'c53e46b50e355eba65fd90f2310474a5bfb4df54' 'MotionUpdate2.1.2.pkg' '' '/Applications/Motion.app' '2' '2.1.2' '1' '2.1.2' '' '10.4-swcdn-061-5825-proappseffects 10.4-swcdn-061-3606-motion302update' ''
  passo depois 3 '10.4-swcdn-061-2492-motionincentives' 'Motion Update 2.1.2 - MotionIncentives' '05_10.4_Tiger/06_iLife_iWork_ProApps/MotionIncentives.tar' 'http://swcdn.apple.com/content/downloads/24/48/061-2492/GZXsPk6YMKQHHgj54kmp3m5K7pRhrDV7n3/MotionIncentives.tar' '1863680' 'fb4077be236f346d132cf2bf657f8c6b94348a03' 'MotionIncentives.pkg' '' '/Applications/Motion.app' '2' '' '1' '2.1' '' '' ''
  passo depois 3 '10.4-swcdn-061-2644-helium' 'Pro Applications Update 2006-02 - Helium' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-2644_Helium.tar' 'http://swcdn.apple.com/content/downloads/58/20/061-2644/jpS6qV7ZB7wKg9VX9PfVtY7fV6dwcL9L8c/Helium.tar' '3368960' 'dcc50fe800c6b78c1e376ea3b0401c587fb76ad8' 'Helium.pkg' '' '' '' '' '' '2.0.5' '' '10.4-swcdn-061-5825-helium' ''
  passo depois 0 '10.4-swcdn-061-2518-uncompressed422' 'Pro Applications Update 2006-01 - Uncompressed422' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-2518_Uncompressed422.tar' 'http://swcdn.apple.com/content/downloads/03/58/061-2518/WvZd97ygcXbbfjTfLpZY5GvgNCQQV7F23q/Uncompressed422.tar' '563200' '' 'Uncompressed422.pkg' '10.4-swcdn-022-3271-uncompressed422' '' '' '' '' '1.4' '' '10.4-swcdn-061-5825-uncompressed422' ''
  passo depois 0 '10.4-swcdn-061-2644-uncompressed422' 'Pro Applications Update 2006-02 - Uncompressed422' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-2644_Uncompressed422.tar' 'http://swcdn.apple.com/content/downloads/58/20/061-2644/jpS6qV7ZB7wKg9VX9PfVtY7fV6dwcL9L8c/Uncompressed422.tar' '706560' '' 'Uncompressed422.pkg' '10.4-swcdn-022-3271-uncompressed422' '' '' '' '' '1.4' '' '10.4-swcdn-061-5825-uncompressed422' ''
  passo depois 3 '10.4-swcdn-022-3271-uncompressed422' 'Final Cut Pro Update 5.1.4 - Uncompressed422' '05_10.4_Tiger/06_iLife_iWork_ProApps/022-3271_Uncompressed422.tar' 'http://swcdn.apple.com/content/downloads/46/57/022-3271/rmqY4rJMxLgmYp8fMxJCfB22drKT5CMvxC/Uncompressed422.tar' '706560' '502ed69093f090af9c063a3cadc9ce45f581f7c3' 'Uncompressed422.pkg' '' '' '' '' '' '1.4' '' '10.4-swcdn-061-5825-uncompressed422' ''
  passo depois 3 '10.4-swcdn-061-2732-logicpro7.2.3' 'Logic Pro 7.2.3' '05_10.4_Tiger/06_iLife_iWork_ProApps/LogicPro7.2.3.tar' 'http://swcdn.apple.com/content/downloads/48/51/061-2732/N3BG3SJTBfmSZctK9BPZtqL6GCJwHbLddV/LogicPro7.2.3.tar' '25518080' '5db467ff1a527a361bc413fc1126accf4aefce18' 'LogicPro7.2.3.pkg' '' '/Applications/Logic Pro.app' '7' '7.2.3' '1' '7.2.3' '' '10.4-swcdn-022-3851-logicpro8.0.2update' ''
  passo depois 3 '10.4-swcdn-061-2734-logicexpress7.2.3' 'Logic Express 7.2.3' '05_10.4_Tiger/06_iLife_iWork_ProApps/LogicExpress7.2.3.tar' 'http://swcdn.apple.com/content/downloads/14/01/061-2734/vfxD97svYSXSmhdBJXzccGqvC6WWkB2fqy/LogicExpress7.2.3.tar' '15185920' 'b8f19142301fd8adbaf36d4f8b2a0c9c98513fb4' 'LogicExpress7.2.3.pkg' '' '/Applications/Logic Express.app' '7' '7.2.3' '1' '7.2.3' '' '10.4-swcdn-022-3856-logicexpress8.0.2update' ''
  passo depois 3 '10.4-swcdn-061-2748-imovie-603' 'iMovie HD Update 6.0.3' '05_10.4_Tiger/06_iLife_iWork_ProApps/iMovie_603.tar' 'http://swcdn.apple.com/content/downloads/03/38/061-2748/rBd6Lj2RWDkvXXBmmzP6X6yFt9vpnk2cvf/iMovie_603.tar' '7362560' 'e706effa0beaa4b84762a7657c10c518a1bfef2e' 'iMovie_603.pkg' '' '/Applications/iMovie HD.app' '6' '6.0.3' '1' '6.0.3' '' '' ''
  passo depois 3 '10.4-swcdn-061-2753-garageband-304' 'GarageBand Update 3.0.4' '05_10.4_Tiger/06_iLife_iWork_ProApps/GarageBand_304.tar' 'http://swcdn.apple.com/content/downloads/01/16/061-2753/yRyt7hRgzrwrCgrcyRzYXcBkCBgvdcCc4B/GarageBand_304.tar' '31938560' '50d676fa9cf5fd946f968454be7de173cb07307d' 'GarageBand_304.pkg' '' '/Applications/GarageBand.app' '3' '3.0.4' '1' '3.0.4' '' '10.4-swcdn-061-4088-garageband-411 10.4-swcdn-061-4293-garageband-412' ''
  passo depois 3 '10.4-swcdn-061-2700-iphoto-605' 'iPhoto Update 6.0.5' '05_10.4_Tiger/06_iLife_iWork_ProApps/iPhoto_605.tar' 'http://swcdn.apple.com/content/downloads/40/03/061-2700/nHDMySq3cmj3SrNp8QbjYPRNM4fN9t2wBF/iPhoto_605.tar' '60477440' '3757752561bf8ddf1c41c606307b1fe3275c6cb3' 'iPhoto_605.pkg' '' '/Applications/iPhoto.app' '6' '6.0.5' '1' '6.0.5' '' '10.4-swcdn-061-3866-iphoto-710 10.4-swcdn-061-4492-iphoto-714 10.4-swcdn-061-5569-iphoto-715' ''
  passo depois 3 '10.4-swcdn-061-2746-keynote3.0.2' 'Keynote Update 3.0.2' '05_10.4_Tiger/06_iLife_iWork_ProApps/Keynote3.0.2.tar' 'http://swcdn.apple.com/content/downloads/11/05/061-2746/4WPVsCyDX9xJswt72FYgKF7g4TYbNXqR5D/Keynote3.0.2.tar' '3420160' '1fd1a7cb2ee34c547271b5eceb1921430f149961' 'Keynote3.0.2.pkg' '' '/Applications/iWork '\''06/Keynote.app' '3' '3.0.2' '1' '1.0' '' '' ''
  passo depois 3 '10.4-swcdn-061-2744-pages2.0.2' 'Pages Update 2.0.2' '05_10.4_Tiger/06_iLife_iWork_ProApps/Pages2.0.2.tar' 'http://swcdn.apple.com/content/downloads/49/30/061-2744/W6g9YBSLpSMLCkmhybF6LRg6gQMqNtXtyD/Pages2.0.2.tar' '3543040' '1c6eebe0fbe3472f7868a33b7e0b0e9dea52c896' 'Pages2.0.2.pkg' '' '/Applications/iWork '\''06/Pages.app' '2' '2.0.2' '1' '1.0' '' '' ''
  passo depois 3 '10.4-swcdn-061-2577-iweb-112' 'iWeb Update 1.1.2' '05_10.4_Tiger/06_iLife_iWork_ProApps/iWeb_112.tar' 'http://swcdn.apple.com/content/downloads/17/18/061-2577/Y3xbmK3ZGTS79n5VphNbLVnZFF4y4sGctD/iWeb_112.tar' '25292800' 'db4ef1d9143102790d6fdc4b19a0f0ad225a2f45' 'iWeb_112.pkg' '' '/Applications/iWeb.app' '1' '1.1.2' '1' '1.1.2' '' '10.4-swcdn-061-4285-iweb-203 10.4-swcdn-061-4806-iweb-204' ''
  passo depois 3 '10.4-swcdn-022-3271-finalcutproupdate5.1.4' 'Final Cut Pro Update 5.1.4 - FinalCutProUpdate5.1.4' '05_10.4_Tiger/06_iLife_iWork_ProApps/FinalCutProUpdate5.1.4.tar' 'http://swcdn.apple.com/content/downloads/46/57/022-3271/rmqY4rJMxLgmYp8fMxJCfB22drKT5CMvxC/FinalCutProUpdate5.1.4.tar' '38256640' 'ac2a4b3aa884a1b00d9bf406271a4638d37a6db2' 'FinalCutProUpdate5.1.4.pkg' '' '/Applications/Final Cut Pro.app' '5' '5.1.4' '1' '5.1.4' '' '10.4-swcdn-061-3767-cinematoolsupdate4.0.1 10.4-swcdn-061-5825-finalcutpro6.0.5update' ''
  passo depois 3 '10.4-swcdn-061-5890-garagebandextracontent' 'GarageBand Instruments and Apple Loops' '05_10.4_Tiger/06_iLife_iWork_ProApps/GarageBandExtraContent.tar' 'http://swcdn.apple.com/content/downloads/43/39/061-5890/y2FxthySsyd2PSt3zfZ4mz3XkbqdGZPDZc/GarageBandExtraContent.tar' '1198376960' '97f0c5832e33abdff49d08ab9a7b04f4c70af60c' 'GarageBandExtraContent.pkg' '' '/Applications/GarageBand.app' '' '' '1' '5.0' '' '' ''
  passo depois 3 '10.4-swcdn-061-3508-frontrowupdate1.3.1' 'Front Row Update 1.3.1' '05_10.4_Tiger/04_Aplicativos/FrontRowUpdate1.3.1.tar' 'http://swcdn.apple.com/content/downloads/16/19/061-3508/LQHLx2HjZkYbPnvsTJZG9DFP5hLzRqmmG3/FrontRowUpdate1.3.1.tar' '5478400' '15b916970507ee68fd5ada156a713f70af25782f' 'FrontRowUpdate1.3.1.pkg' '' '/System/Library/CoreServices/Front Row.app' '1' '1.3.1' '1' '1.3.1' '' '' ''
  passo depois 3 '10.4-swcdn-061-3866-iphoto-710' 'iPhoto Update 7.1' '05_10.4_Tiger/06_iLife_iWork_ProApps/iPhoto_710.tar' 'http://swcdn.apple.com/content/downloads/56/01/061-3866/tM3vRn99ymsCMZ44MxRSzWCYZGfZvTQnqS/iPhoto_710.tar' '64778240' 'b9859a2f1fe866da4c9015817564e378f5c975fc' 'iPhoto_710.pkg' '' '/Applications/iPhoto.app' '7' '7.1.0' '1' '7.1' '' '10.4-swcdn-061-4492-iphoto-714 10.4-swcdn-061-5569-iphoto-715' ''
  passo depois 3 '10.4-swcdn-061-3845-imovie-710' 'iMovie Update 7.1' '05_10.4_Tiger/06_iLife_iWork_ProApps/iMovie_710.tar' 'http://swcdn.apple.com/content/downloads/27/23/061-3845/GC5pcBHZPrC449Qhb2RRZdrcg79hpvF46J/iMovie_710.tar' '48384000' 'c943162f2d338f2e0f01f19db2b07e2bd6918536' 'iMovie_710.pkg' '' '/Applications/iMovie.app' '7' '7.1.0' '1' '7.1' '' '10.4-swcdn-061-4953-imovie-714' ''
  passo depois 3 '10.4-swcdn-061-3759-idvd-604' 'iDVD Update 6.0.4' '05_10.4_Tiger/06_iLife_iWork_ProApps/iDVD_604.tar' 'http://swcdn.apple.com/content/downloads/46/10/061-3759/YWTBhKDZVNDNmsVqTbdN3NqF2rHHKbSs7w/iDVD_604.tar' '7618560' '3553ca18e0ce709a44ddcdfb7e16b1e969a93bb2' 'iDVD_604.pkg' '' '/Applications/iDVD.app' '6' '6.0.4' '1' '6.0.4' '' '10.4-swcdn-061-6152-idvd-704' ''
  passo depois 3 '10.4-swcdn-022-3732-aperture1.5.6update' 'Aperture Update 1.5.6 - Aperture1.5.6Update' '05_10.4_Tiger/06_iLife_iWork_ProApps/Aperture1.5.6Update.tar' 'http://swcdn.apple.com/content/downloads/06/37/022-3732/xYvfLRkrKBvbm5mpVRCPBpzn6BDjqghmFc/Aperture1.5.6Update.tar' '136857600' '88168d46c4703d9db2c15287a89a16d2074e0654' 'Aperture1.5.6Update.pkg' '' '/Applications/Aperture.app' '1' '1.5.6' '1' '1.5.6' '' '' ''
  passo depois 0 '10.4-swcdn-061-3405-helium' 'Pro Applications Update 2007-01 - Helium' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-3405_Helium.tar' 'http://swcdn.apple.com/content/downloads/00/34/061-3405/xJktnrcyw9JSFTKptGMrDSq7wyyjDpd96P/Helium.tar' '5847040' '' 'Helium.pkg' '10.4-swcdn-061-5825-helium' '' '' '' '' '2.1.1' '' '' ''
  passo depois 3 '10.4-swcdn-061-5825-helium' 'Pro Applications Update 2008-05 - Helium' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-5825_Helium.tar' 'http://swcdn.apple.com/content/downloads/30/03/061-5825/Qh4h6Fhgw6Q6njxKp6vSPvzt36g8V8Yvqb/Helium.tar' '5980160' 'b16717e433fe5cd21dabc6929f8b4f1affb9a7c3' 'Helium.pkg' '' '' '' '' '' '2.1.2' '' '' ''
  passo depois 0 '10.4-swcdn-061-2518-imxcodec' 'Pro Applications Update 2006-01 - IMXCodec' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-2518_IMXCodec.tar' 'http://swcdn.apple.com/content/downloads/03/58/061-2518/WvZd97ygcXbbfjTfLpZY5GvgNCQQV7F23q/IMXCodec.tar' '542720' '' 'IMXCodec.pkg' '10.4-swcdn-061-5825-imxcodec' '' '' '' '' '1.2' '' '' ''
  passo depois 0 '10.4-swcdn-061-2644-imxcodec' 'Pro Applications Update 2006-02 - IMXCodec' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-2644_IMXCodec.tar' 'http://swcdn.apple.com/content/downloads/58/20/061-2644/jpS6qV7ZB7wKg9VX9PfVtY7fV6dwcL9L8c/IMXCodec.tar' '727040' '' 'IMXCodec.pkg' '10.4-swcdn-061-5825-imxcodec' '' '' '' '' '1.2' '' '' ''
  passo depois 3 '10.4-swcdn-061-5825-imxcodec' 'Pro Applications Update 2008-05 - IMXCodec' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-5825_IMXCodec.tar' 'http://swcdn.apple.com/content/downloads/30/03/061-5825/Qh4h6Fhgw6Q6njxKp6vSPvzt36g8V8Yvqb/IMXCodec.tar' '737280' 'fd0729ffc2ecbd57fb8a08d707f071e0c12e280f' 'IMXCodec.pkg' '' '' '' '' '' '1.3.1' '' '' ''
  passo depois 0 '10.4-swcdn-061-3405-proappseffects' 'Pro Applications Update 2007-01 - ProAppsEffects' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-3405_ProAppsEffects.tar' 'http://swcdn.apple.com/content/downloads/00/34/061-3405/xJktnrcyw9JSFTKptGMrDSq7wyyjDpd96P/ProAppsEffects.tar' '1617920' '' 'ProAppsEffects.pkg' '10.4-swcdn-061-5825-proappseffects' '' '' '' '' '1.0.1' '' '' ''
  passo depois 3 '10.4-swcdn-061-5825-proappseffects' 'Pro Applications Update 2008-05 - ProAppsEffects' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-5825_ProAppsEffects.tar' 'http://swcdn.apple.com/content/downloads/30/03/061-5825/Qh4h6Fhgw6Q6njxKp6vSPvzt36g8V8Yvqb/ProAppsEffects.tar' '1689600' '713769cfa56348dc1f54c15a5e404071e60ab877' 'ProAppsEffects.pkg' '' '' '' '' '' '1.0.2' '' '' ''
  passo depois 0 '10.4-swcdn-061-3405-appleprores422' 'Pro Applications Update 2007-01 - AppleProRes422' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-3405_AppleProRes422.tar' 'http://swcdn.apple.com/content/downloads/00/34/061-3405/xJktnrcyw9JSFTKptGMrDSq7wyyjDpd96P/AppleProRes422.tar' '860160' '' 'AppleProRes422.pkg' '10.4-swcdn-061-5825-appleprores422' '' '' '' '' '1.0.1' '' '' ''
  passo depois 3 '10.4-swcdn-061-5825-appleprores422' 'Pro Applications Update 2008-05 - AppleProRes422' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-5825_AppleProRes422.tar' 'http://swcdn.apple.com/content/downloads/30/03/061-5825/Qh4h6Fhgw6Q6njxKp6vSPvzt36g8V8Yvqb/AppleProRes422.tar' '931840' 'a372c01fbd0ee556ee2b3723f825172ec4fc0289' 'AppleProRes422.pkg' '' '' '' '' '' '1.0.2' '' '' ''
  passo depois 3 '10.4-swcdn-061-4088-garageband-411' 'GarageBand Update 4.1.1' '05_10.4_Tiger/06_iLife_iWork_ProApps/GarageBand_411.tar' 'http://swcdn.apple.com/content/downloads/59/15/061-4088/8HwQP9P5j7dJGHgmc73FvCnbKTZqXJLgZH/GarageBand_411.tar' '51087360' 'b613a220c46dc21dfcc560f1ff1e1fb87e07bea9' 'GarageBand_411.pkg' '' '/Applications/GarageBand.app' '4' '4.1.1' '1' '4.1.1' '' '10.4-swcdn-061-4293-garageband-412 10.4-swcdn-022-3851-unitormididriver' ''
  passo depois 3 '10.4-swcdn-061-4006-mainstageupdate1.0.2' 'MainStage Update 1.0.2' '05_10.4_Tiger/06_iLife_iWork_ProApps/MainStageUpdate1.0.2.tar' 'http://swcdn.apple.com/content/downloads/46/58/061-4006/pHXjCxN9897ckkgGmSGqCCnfqWwNyCbmS9/MainStageUpdate1.0.2.tar' '60006400' '29cb4c276c3452362ea874b762c4e3bf5137fed3' 'MainStageUpdate1.0.2.pkg' '' '/Applications/MainStage.app' '1' '1.0.2' '1' '1.0.2' '' '' ''
  passo depois 3 '10.4-swcdn-061-4285-iweb-203' 'iWeb Update 2.0.3' '05_10.4_Tiger/06_iLife_iWork_ProApps/iWeb_203.tar' 'http://swcdn.apple.com/content/downloads/24/26/061-4285/bBmVXBVRPP3JbjJWXpYj2kVpVXyTMGhxRS/iWeb_203.tar' '19312640' 'b6865e55f4e147b35f30c390e8632e274d87e370' 'iWeb_203.pkg' '' '/Applications/iWeb.app' '2' '2.0.3' '1' '2.0.3' '' '10.4-swcdn-061-4806-iweb-204' ''
  passo depois 3 '10.4-swcdn-022-3851-logicstudio1contentupdate' 'Logic Pro 8.0.2 - LogicStudio1ContentUpdate' '05_10.4_Tiger/06_iLife_iWork_ProApps/LogicStudio1ContentUpdate.tar' 'http://swcdn.apple.com/content/downloads/22/32/022-3851/GdNgWvvRFv57MwPx7BF5SBjmhgjbrZ86DV/LogicStudio1ContentUpdate.tar' '389120' '1ee8a473bfea3b86d2b492c8302e6069a779aa97' 'LogicStudio1ContentUpdate.pkg' '' '/Applications/Logic Pro.app' '8' '' '1' '1.0' '' '' ''
  passo depois 3 '10.4-swcdn-022-3856-logicexpress8contentupdate' 'Logic Express 8.0.2 - LogicExpress8ContentUpdate' '05_10.4_Tiger/06_iLife_iWork_ProApps/LogicExpress8ContentUpdate.tar' 'http://swcdn.apple.com/content/downloads/54/18/022-3856/bmGRBLN8dBQ26qb9qkzmqwvmCQbVjJWK5n/LogicExpress8ContentUpdate.tar' '296960' '34552eec8ac9302bed7d3f81ffe269754902b181' 'LogicExpress8ContentUpdate.pkg' '' '/Applications/Logic Express.app' '8' '' '1' '1.0' '' '' ''
  passo depois 3 '10.4-swcdn-061-4293-garageband-412' 'GarageBand Update 4.1.2' '05_10.4_Tiger/06_iLife_iWork_ProApps/GarageBand_412.tar' 'http://swcdn.apple.com/content/downloads/11/29/061-4293/7yMZFBkHXyRh7FvyTbxh29TrKtqc3qW8pt/GarageBand_412.tar' '20910080' 'e56b3dfa0d9f70afe828e4f6804ac4b862206368' 'GarageBand_412.pkg' '' '/Applications/GarageBand.app' '4' '4.1.2' '1' '4.1.2' '' '10.4-swcdn-022-3851-unitormididriver' ''
  passo depois 3 '10.4-swcdn-061-5825-motion302presets' 'Pro Applications Update 2008-05 - Motion302Presets' '05_10.4_Tiger/06_iLife_iWork_ProApps/Motion302Presets.tar' 'http://swcdn.apple.com/content/downloads/30/03/061-5825/Qh4h6Fhgw6Q6njxKp6vSPvzt36g8V8Yvqb/Motion302Presets.tar' '204800' 'd237969203eedef60e4d96d4ae7046390dec3ecc' 'Motion302Presets.pkg' '' '/Applications/Motion.app' '3' '' '1' '1.0' '' '' ''
  passo depois 3 '10.4-swcdn-022-3851-impulseresponseutility' 'Logic Pro 8.0.2 - ImpulseResponseUtility' '05_10.4_Tiger/06_iLife_iWork_ProApps/ImpulseResponseUtility.tar' 'http://swcdn.apple.com/content/downloads/22/32/022-3851/GdNgWvvRFv57MwPx7BF5SBjmhgjbrZ86DV/ImpulseResponseUtility.tar' '5744640' '2830485731889b6378a584c348ed8e39f2651bbc' 'ImpulseResponseUtility.pkg' '' '' '' '' '' '8.0.2' '' '' ''
  passo depois 0 '10.4-swcdn-022-3856-unitormididriver' 'Logic Express 8.0.2 - UnitorMIDIDriver' '05_10.4_Tiger/06_iLife_iWork_ProApps/022-3856_UnitorMIDIDriver.tar' 'http://swcdn.apple.com/content/downloads/54/18/022-3856/bmGRBLN8dBQ26qb9qkzmqwvmCQbVjJWK5n/UnitorMIDIDriver.tar' '307200' '' 'UnitorMIDIDriver.pkg' '10.4-swcdn-022-3851-unitormididriver' '' '' '' '' '2.0' '' '' ''
  passo depois 3 '10.4-swcdn-022-3851-unitormididriver' 'Logic Pro 8.0.2 - UnitorMIDIDriver' '05_10.4_Tiger/06_iLife_iWork_ProApps/022-3851_UnitorMIDIDriver.tar' 'http://swcdn.apple.com/content/downloads/22/32/022-3851/GdNgWvvRFv57MwPx7BF5SBjmhgjbrZ86DV/UnitorMIDIDriver.tar' '307200' 'fe323b631d1555c1b23c391950a94009ef1a84c2' 'UnitorMIDIDriver.pkg' '' '' '' '' '' '2.0' '' '' ''
  passo depois 3 '10.4-swcdn-022-3851-logicpro8.0.2update' 'Logic Pro 8.0.2 - LogicPro8.0.2Update' '05_10.4_Tiger/06_iLife_iWork_ProApps/LogicPro8.0.2Update.tar' 'http://swcdn.apple.com/content/downloads/22/32/022-3851/GdNgWvvRFv57MwPx7BF5SBjmhgjbrZ86DV/LogicPro8.0.2Update.tar' '100771840' 'a59fdca9f9f531c6b7bc6cc4590bda0cc59e9e8a' 'LogicPro8.0.2Update.pkg' '' '/Applications/Logic Pro.app' '8' '8.0.2' '1' '8.0.2' '' '' ''
  passo depois 3 '10.4-swcdn-022-3856-logicexpress8.0.2update' 'Logic Express 8.0.2 - LogicExpress8.0.2Update' '05_10.4_Tiger/06_iLife_iWork_ProApps/LogicExpress8.0.2Update.tar' 'http://swcdn.apple.com/content/downloads/54/18/022-3856/bmGRBLN8dBQ26qb9qkzmqwvmCQbVjJWK5n/LogicExpress8.0.2Update.tar' '77813760' 'd653b9f4ec728c1f63c32a67b4af18b05e392987' 'LogicExpress8.0.2Update.pkg' '' '/Applications/Logic Express.app' '8' '8.0.2' '1' '8.0.2' '' '' ''
  passo depois 3 '10.4-swcdn-022-3851-logicnode8.0.2update' 'Logic Pro 8.0.2 - LogicNode8.0.2Update' '05_10.4_Tiger/06_iLife_iWork_ProApps/LogicNode8.0.2Update.tar' 'http://swcdn.apple.com/content/downloads/22/32/022-3851/GdNgWvvRFv57MwPx7BF5SBjmhgjbrZ86DV/LogicNode8.0.2Update.tar' '8222720' 'c0bffd437ed74e538590406be5bb9b3fc500a5da' 'LogicNode8.0.2Update.pkg' '' '/Applications/Logic Node.app' '8' '8.0.2' '1' '8.0.2' '' '' ''
  passo depois 3 '10.4-swcdn-022-3851-waveburner1.5.2update' 'Logic Pro 8.0.2 - WaveBurner1.5.2Update' '05_10.4_Tiger/06_iLife_iWork_ProApps/WaveBurner1.5.2Update.tar' 'http://swcdn.apple.com/content/downloads/22/32/022-3851/GdNgWvvRFv57MwPx7BF5SBjmhgjbrZ86DV/WaveBurner1.5.2Update.tar' '26296320' 'fe27e3239bd5241c492b5d9dfe817b64dde56eff' 'WaveBurner1.5.2Update.pkg' '' '/Applications/WaveBurner.app' '1' '1.5.2' '1' '1.5.2' '' '' ''
  passo depois 3 '10.4-drv-airport-5.3.2' 'AirPort Utility 5.3.2 (Tiger)' '05_10.4_Tiger/05_Drivers_e_Firmwares/AirPortUtility.dmg' 'https://download.info.apple.com/Mac_OS_X/061-4606.20080611.derfg/AirPortUtility.dmg' '9789278' '25fd82a1e498266ecef2fd29db1cfa403124db79' 'AirPortUtility.pkg' '' '' '' '' '' '5.3.2' '' '' ''
  passo depois 3 '10.4-swcdn-061-4806-iweb-204' 'iWeb Update 2.0.4' '05_10.4_Tiger/06_iLife_iWork_ProApps/iWeb_204.tar' 'http://swcdn.apple.com/content/downloads/20/40/061-4806/xwzkkwCCnT2hmLTQWqC8tCCFr8hTq4dmzd/iWeb_204.tar' '38072320' 'f6a13660cd33f236bf8491b110be636a0541a845' 'iWeb_204.pkg' '' '/Applications/iWeb.app' '2' '2.0.4' '1' '2.0.4' '' '' ''
  passo depois 3 '10.4-swcdn-061-5825-shake4.1.1update' 'Pro Applications Update 2008-05 - Shake4.1.1Update' '05_10.4_Tiger/06_iLife_iWork_ProApps/Shake4.1.1Update.tar' 'http://swcdn.apple.com/content/downloads/30/03/061-5825/Qh4h6Fhgw6Q6njxKp6vSPvzt36g8V8Yvqb/Shake4.1.1Update.tar' '808960' '861f6a2186a6cb5b0e71243e3b515a1b04358cd8' 'Shake4.1.1Update.pkg' '' '/Applications/Shake/shake.app' '4' '4.1.1' '1' '4.1.1' '' '' ''
  passo depois 3 '10.4-app-migration-1.1' 'Migration and DVD or CD Sharing Update 1.1' '05_10.4_Tiger/04_Aplicativos/MigrationDVDCDSharingTiger.tar' 'http://swcdn.apple.com/content/downloads/57/10/061-5622/XSm9KpfF4LM832hXpwGyBFzH5dks5NDcry/MigrationDVDCDSharingTiger.tar' '7239680' '92b780138bda5b93ff3890188c124bcd1e072e88' 'MigrationDVDCDSharingTiger.pkg' '' '' '' '' '' '1.0.1' '' '' ''
  passo depois 3 '10.4-swcdn-061-5597-imageio' 'iLife Support 8.3.1 - ImageIO' '05_10.4_Tiger/06_iLife_iWork_ProApps/ImageIO.tar' 'http://swcdn.apple.com/content/downloads/12/25/061-5597/2wBWRF22Lc4p4gKGhWfwv838kpHPgRvgM6/ImageIO.tar' '3123200' '39297c88d5d496bd696132459b49f65863361609' 'ImageIO.pkg' '' '' '' '' '' '1.0' '20081031234505' '' ''
  passo depois 3 '10.4-swcdn-061-5597-graphicsappsupport' 'iLife Support 8.3.1 - GraphicsAppSupport' '05_10.4_Tiger/06_iLife_iWork_ProApps/GraphicsAppSupport.tar' 'http://swcdn.apple.com/content/downloads/12/25/061-5597/2wBWRF22Lc4p4gKGhWfwv838kpHPgRvgM6/GraphicsAppSupport.tar' '1392640' '4d698e89dc242ffccc89673aadd6bb8f0d18951a' 'GraphicsAppSupport.pkg' '' '' '' '' '' '1.0' '20081031234502' '' ''
  passo depois 3 '10.4-swcdn-061-5597-quartzcomposerappsupport' 'iLife Support 8.3.1 - QuartzComposerAppSupport' '05_10.4_Tiger/06_iLife_iWork_ProApps/QuartzComposerAppSupport.tar' 'http://swcdn.apple.com/content/downloads/12/25/061-5597/2wBWRF22Lc4p4gKGhWfwv838kpHPgRvgM6/QuartzComposerAppSupport.tar' '3297280' 'a00712411717226a853a24ce97024ce36a6c3226' 'QuartzComposerAppSupport.pkg' '' '' '' '' '' '2.0' '' '' ''
  passo depois 3 '10.4-swcdn-061-5597-imagekit-tiger' 'iLife Support 8.3.1 - ImageKit_Tiger' '05_10.4_Tiger/06_iLife_iWork_ProApps/ImageKit_Tiger.tar' 'http://swcdn.apple.com/content/downloads/12/25/061-5597/2wBWRF22Lc4p4gKGhWfwv838kpHPgRvgM6/ImageKit_Tiger.tar' '2099200' '98162d539c3fa12b90de83d289fa131dc4087e46' 'ImageKit_Tiger.pkg' '' '' '' '' '' '1.0' '20081031234502' '' ''
  passo depois 3 '10.4-swcdn-061-5597-qcqtcomponentappsupport' 'iLife Support 8.3.1 - QCQTComponentAppSupport' '05_10.4_Tiger/06_iLife_iWork_ProApps/QCQTComponentAppSupport.tar' 'http://swcdn.apple.com/content/downloads/12/25/061-5597/2wBWRF22Lc4p4gKGhWfwv838kpHPgRvgM6/QCQTComponentAppSupport.tar' '1423360' '33cef9b33c1b0619feb767b86df0d9b6b82629d6' 'QCQTComponentAppSupport.pkg' '' '' '' '' '' '2.2' '' '' ''
  passo depois 3 '10.4-swcdn-061-5597-rawcamera' 'iLife Support 8.3.1 - RAWCamera' '05_10.4_Tiger/06_iLife_iWork_ProApps/RAWCamera.tar' 'http://swcdn.apple.com/content/downloads/12/25/061-5597/2wBWRF22Lc4p4gKGhWfwv838kpHPgRvgM6/RAWCamera.tar' '4454400' '0d61554620e354c252c65737bec2abccbd042417' 'RAWCamera.pkg' '' '' '' '' '' '2.3' '' '' ''
  passo depois 3 '10.4-swcdn-061-5597-ilifemediabrowser' 'iLife Support 8.3.1 - iLifeMediaBrowser' '05_10.4_Tiger/06_iLife_iWork_ProApps/iLifeMediaBrowser.tar' 'http://swcdn.apple.com/content/downloads/12/25/061-5597/2wBWRF22Lc4p4gKGhWfwv838kpHPgRvgM6/iLifeMediaBrowser.tar' '2836480' 'b6365abf66af25af38cba104357295e99d297acf' 'iLifeMediaBrowser.pkg' '' '' '' '' '' '1.0.10' '' '' ''
  passo depois 3 '10.4-swcdn-061-5825-proappsmetadatasupport' 'Pro Applications Update 2008-05 - ProAppsMetadataSupport' '05_10.4_Tiger/06_iLife_iWork_ProApps/ProAppsMetadataSupport.tar' 'http://swcdn.apple.com/content/downloads/30/03/061-5825/Qh4h6Fhgw6Q6njxKp6vSPvzt36g8V8Yvqb/ProAppsMetadataSupport.tar' '194560' 'e9d43dcf551e1fe2dab4f07b70fbb75688776766' 'ProAppsMetadataSupport.pkg' '' '' '' '' '' '1.1' '' '' ''
  passo depois 0 '10.4-swcdn-061-2518-applehdvcodec' 'Pro Applications Update 2006-01 - AppleHDVCodec' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-2518_AppleHDVCodec.tar' 'http://swcdn.apple.com/content/downloads/03/58/061-2518/WvZd97ygcXbbfjTfLpZY5GvgNCQQV7F23q/AppleHDVCodec.tar' '737280' '' 'AppleHDVCodec.pkg' '10.4-swcdn-061-5825-applehdvcodec' '' '' '' '' '1.2' '' '' ''
  passo depois 0 '10.4-swcdn-022-3271-applehdvcodec' 'Final Cut Pro Update 5.1.4 - AppleHDVCodec' '05_10.4_Tiger/06_iLife_iWork_ProApps/022-3271_AppleHDVCodec.tar' 'http://swcdn.apple.com/content/downloads/46/57/022-3271/rmqY4rJMxLgmYp8fMxJCfB22drKT5CMvxC/AppleHDVCodec.tar' '901120' '' 'AppleHDVCodec.pkg' '10.4-swcdn-061-5825-applehdvcodec' '' '' '' '' '1.2' '' '' ''
  passo depois 0 '10.4-swcdn-061-2644-applehdvcodec' 'Pro Applications Update 2006-02 - AppleHDVCodec' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-2644_AppleHDVCodec.tar' 'http://swcdn.apple.com/content/downloads/58/20/061-2644/jpS6qV7ZB7wKg9VX9PfVtY7fV6dwcL9L8c/AppleHDVCodec.tar' '901120' '' 'AppleHDVCodec.pkg' '10.4-swcdn-061-5825-applehdvcodec' '' '' '' '' '1.2' '' '' ''
  passo depois 0 '10.4-swcdn-061-3405-applehdvcodec' 'Pro Applications Update 2007-01 - AppleHDVCodec' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-3405_AppleHDVCodec.tar' 'http://swcdn.apple.com/content/downloads/00/34/061-3405/xJktnrcyw9JSFTKptGMrDSq7wyyjDpd96P/AppleHDVCodec.tar' '870400' '' 'AppleHDVCodec.pkg' '10.4-swcdn-061-5825-applehdvcodec' '' '' '' '' '1.3.1' '' '' ''
  passo depois 3 '10.4-swcdn-061-5825-applehdvcodec' 'Pro Applications Update 2008-05 - AppleHDVCodec' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-5825_AppleHDVCodec.tar' 'http://swcdn.apple.com/content/downloads/30/03/061-5825/Qh4h6Fhgw6Q6njxKp6vSPvzt36g8V8Yvqb/AppleHDVCodec.tar' '757760' 'a047a784d62f07084aae1cf13d344fb4c7fddf19' 'AppleHDVCodec.pkg' '' '' '' '' '' '1.4.1' '' '' ''
  passo depois 0 '10.4-swcdn-061-2518-livetypecomponent' 'Pro Applications Update 2006-01 - LiveTypecomponent' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-2518_LiveTypecomponent.tar' 'http://swcdn.apple.com/content/downloads/03/58/061-2518/WvZd97ygcXbbfjTfLpZY5GvgNCQQV7F23q/LiveTypecomponent.tar' '512000' '' 'LiveTypecomponent.pkg' '10.4-swcdn-061-5825-livetypesupport' '' '' '' '' '2.1.1' '' '' ''
  passo depois 0 '10.4-swcdn-061-2518-livetypeframework' 'Pro Applications Update 2006-01 - LiveTypeframework' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-2518_LiveTypeframework.tar' 'http://swcdn.apple.com/content/downloads/03/58/061-2518/WvZd97ygcXbbfjTfLpZY5GvgNCQQV7F23q/LiveTypeframework.tar' '1085440' '' 'LiveTypeframework.pkg' '10.4-swcdn-061-5825-livetypesupport' '' '' '' '' '2.1.1' '' '' ''
  passo depois 0 '10.4-swcdn-061-2644-livetypecomponent' 'Pro Applications Update 2006-02 - LiveTypecomponent' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-2644_LiveTypecomponent.tar' 'http://swcdn.apple.com/content/downloads/58/20/061-2644/jpS6qV7ZB7wKg9VX9PfVtY7fV6dwcL9L8c/LiveTypecomponent.tar' '645120' '' 'LiveTypecomponent.pkg' '10.4-swcdn-061-5825-livetypesupport' '' '' '' '' '2.1.2' '' '' ''
  passo depois 0 '10.4-swcdn-061-2644-livetypeframework' 'Pro Applications Update 2006-02 - LiveTypeframework' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-2644_LiveTypeframework.tar' 'http://swcdn.apple.com/content/downloads/58/20/061-2644/jpS6qV7ZB7wKg9VX9PfVtY7fV6dwcL9L8c/LiveTypeframework.tar' '1218560' '' 'LiveTypeframework.pkg' '10.4-swcdn-061-5825-livetypesupport' '' '' '' '' '2.1.2' '' '' ''
  passo depois 3 '10.4-swcdn-061-5825-livetypesupport' 'Pro Applications Update 2008-05 - LiveTypeSupport' '05_10.4_Tiger/06_iLife_iWork_ProApps/LiveTypeSupport.tar' 'http://swcdn.apple.com/content/downloads/30/03/061-5825/Qh4h6Fhgw6Q6njxKp6vSPvzt36g8V8Yvqb/LiveTypeSupport.tar' '849920' '505c1764ae9231868d856b1b92dee0d016bf8dfb' 'LiveTypeSupport.pkg' '' '' '' '' '' '2.1.3' '' '' ''
  passo depois 3 '10.4-swcdn-061-5825-uncompressed422' 'Pro Applications Update 2008-05 - Uncompressed422' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-5825_Uncompressed422.tar' 'http://swcdn.apple.com/content/downloads/30/03/061-5825/Qh4h6Fhgw6Q6njxKp6vSPvzt36g8V8Yvqb/Uncompressed422.tar' '716800' '1ca303cb727b6b74d778803fdba2f5d652dc1c1c' 'Uncompressed422.pkg' '' '' '' '' '' '1.5' '' '' ''
  passo depois 3 '10.4-swcdn-061-5825-color1.0.4update' 'Pro Applications Update 2008-05 - Color1.0.4Update' '05_10.4_Tiger/06_iLife_iWork_ProApps/Color1.0.4Update.tar' 'http://swcdn.apple.com/content/downloads/30/03/061-5825/Qh4h6Fhgw6Q6njxKp6vSPvzt36g8V8Yvqb/Color1.0.4Update.tar' '84490240' 'ab8bc52ccfd0c6204025370a0ab28f10f26c6d14' 'Color1.0.4Update.pkg' '' '/Applications/Color.app' '1' '1.0.4' '1' '1.0.4' '' '' ''
  passo depois 3 '10.4-swcdn-061-5110-keynote-404' 'Keynote Update 4.0.4' '05_10.4_Tiger/06_iLife_iWork_ProApps/Keynote_404.tar' 'http://swcdn.apple.com/content/downloads/02/54/061-5110/ptLMBxKc6xHqCFdc2g88VbR3rq8dGdL4Xf/Keynote_404.tar' '34088960' '6f1943bbd87c03e7709f89f8013db393f23e9cb7' 'Keynote_404.pkg' '' '/Applications/iWork '\''08/Keynote.app' '4' '4.0.4' '1' '4.0.4' '' '' ''
  passo depois 3 '10.4-swcdn-061-5112-pages-303' 'Pages Update 3.0.3' '05_10.4_Tiger/06_iLife_iWork_ProApps/Pages_303.tar' 'http://swcdn.apple.com/content/downloads/36/23/061-5112/RXrsT6yLSFrYkNZZQLhLCCyStjpkHxGjT6/Pages_303.tar' '29777920' 'ad183611f0683e968c75670985d52c68437303e4' 'Pages_303.pkg' '' '/Applications/iWork '\''08/Pages.app' '3' '3.0.3' '1' '3.0.3' '' '' ''
  passo depois 3 '10.4-app-qt-7.6.4' 'QuickTime 7.6.4 (Tiger)' '05_10.4_Tiger/04_Aplicativos/QuickTime764_Tiger.tar' 'http://swcdn.apple.com/content/downloads/21/36/061-6741/PkfyCN3R3Ph8hHBvyPFqX3St7mJ8h536ph/QuickTime764_Tiger.tar' '52572160' '7cc827c28e70557e61228ca2cc5cc53b6d80f8ff' 'QuickTime764_Tiger.pkg' '' '' '' '' '' '7.6.4' '' '' ''
  passo depois 3 '10.4-swcdn-061-2528-soundtrackpropresets' 'Soundtrack Pro Presets Update' '05_10.4_Tiger/06_iLife_iWork_ProApps/SoundtrackProPresets.tar' 'http://swcdn.apple.com/content/downloads/19/28/061-2528/bgm4VQhsyymvvMp7fWhPjypmz4L43s9cXv/SoundtrackProPresets.tar' '1146880' 'a8cbfca3fb428fcc987cc5ac1cf5be6e6d651ba3' 'SoundtrackProPresets.pkg' '' '/Applications/Soundtrack Pro.app' '1' '' '1' '1.0' '20060515213938' '' ''
  passo depois 3 '10.4-swcdn-061-2638-compressorupdate2.3' 'Compressor Update 2.3' '05_10.4_Tiger/06_iLife_iWork_ProApps/CompressorUpdate2.3.tar' 'http://swcdn.apple.com/content/downloads/46/09/061-2638/59gFQKr2KMDJgDrjP9S897YDGPX2NXcRgK/CompressorUpdate2.3.tar' '48629760' '286b09160f0d36a89e4a2823018df3b8cf0e6391' 'CompressorUpdate2.3.pkg' '' '/Applications/Compressor.app' '2' '2.3' '1' '2.3' '' '10.4-swcdn-061-2644-fxplug 10.4-swcdn-022-3271-pluginmanager 10.4-swcdn-061-3405-pluginmanager 10.4-swcdn-061-4424-pluginmanager 10.4-swcdn-061-5825-compressor3.0.5update' ''
  passo depois 3 '10.4-swcdn-061-2640-qmasterupdate2.3' 'Qmaster Update 2.3' '05_10.4_Tiger/06_iLife_iWork_ProApps/QmasterUpdate2.3.tar' 'http://swcdn.apple.com/content/downloads/24/50/061-2640/8fs795BHcbZzWDzL2X3BKjkzfR58qLmyzc/QmasterUpdate2.3.tar' '26910720' '6cac95c1a373628bed2cfb09d14ac5aa0a01b00c' 'QmasterUpdate2.3.pkg' '' '/Applications/Apple Qmaster.app' '2' '2.3' '1' '2.3' '' '10.4-swcdn-061-2644-fxplug 10.4-swcdn-022-3271-pluginmanager 10.4-swcdn-061-3405-pluginmanager 10.4-swcdn-061-4424-pluginmanager 10.4-swcdn-061-5825-compressor3.0.5update' ''
  passo depois 3 '10.4-swcdn-061-2559-cinematoolsupdate3.1.2' 'Cinema Tools Update 3.1.2' '05_10.4_Tiger/06_iLife_iWork_ProApps/CinemaToolsUpdate3.1.2.tar' 'http://swcdn.apple.com/content/downloads/38/32/061-2559/XhpC8FN232kgzM8YDCr2t7LVtcmxzzQWgF/CinemaToolsUpdate3.1.2.tar' '12544000' '65b0f4a18295f93799357b48efa62de3a7d37f6d' 'CinemaToolsUpdate3.1.2.pkg' '' '/Applications/Cinema Tools.app' '3' '3.1.2' '1' '3.1.2' '' '10.4-swcdn-061-3767-cinematoolsupdate4.0.1' ''
  passo depois 0 '10.4-swcdn-061-2644-dvcprohdcodec' 'Pro Applications Update 2006-02 - DVCPROHDCodec' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-2644_DVCPROHDCodec.tar' 'http://swcdn.apple.com/content/downloads/58/20/061-2644/jpS6qV7ZB7wKg9VX9PfVtY7fV6dwcL9L8c/DVCPROHDCodec.tar' '849920' '' 'DVCPROHDCodec.pkg' '10.4-swcdn-022-3271-dvcprohdcodec' '' '' '' '' '1.3' '' '' ''
  passo depois 3 '10.4-swcdn-022-3271-dvcprohdcodec' 'Final Cut Pro Update 5.1.4 - DVCPROHDCodec' '05_10.4_Tiger/06_iLife_iWork_ProApps/022-3271_DVCPROHDCodec.tar' 'http://swcdn.apple.com/content/downloads/46/57/022-3271/rmqY4rJMxLgmYp8fMxJCfB22drKT5CMvxC/DVCPROHDCodec.tar' '849920' 'f7883a2f2540183403bb4c1a86ed9b6e1106da3e' 'DVCPROHDCodec.pkg' '' '' '' '' '' '1.3' '' '' ''
  passo depois 3 '10.4-swcdn-061-2644-fxplug' 'Pro Applications Update 2006-02 - FxPlug' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-2644_FxPlug.tar' 'http://swcdn.apple.com/content/downloads/58/20/061-2644/jpS6qV7ZB7wKg9VX9PfVtY7fV6dwcL9L8c/FxPlug.tar' '819200' '2ac4a141619d64a17aec019343ab09d0ecd8242d' 'FxPlug.pkg' '' '' '' '' '' '1.1' '' '10.4-swcdn-022-3271-pluginmanager 10.4-swcdn-061-3405-pluginmanager 10.4-swcdn-061-4424-pluginmanager' ''
  passo depois 0 '10.4-swcdn-061-2644-fxplugwrapper' 'Pro Applications Update 2006-02 - FxPlugWrapper' '05_10.4_Tiger/06_iLife_iWork_ProApps/FxPlugWrapper.tar' 'http://swcdn.apple.com/content/downloads/58/20/061-2644/jpS6qV7ZB7wKg9VX9PfVtY7fV6dwcL9L8c/FxPlugWrapper.tar' '655360' '' 'FxPlugWrapper.pkg' '10.4-swcdn-022-3271-pluginmanager' '' '' '' '' '1.1' '' '10.4-swcdn-061-3405-pluginmanager 10.4-swcdn-061-4424-pluginmanager' ''
  passo depois 0 '10.4-swcdn-022-3732-pluginmanager' 'Aperture Update 1.5.6 - PluginManager' '05_10.4_Tiger/06_iLife_iWork_ProApps/022-3732_PluginManager.tar' 'http://swcdn.apple.com/content/downloads/06/37/022-3732/xYvfLRkrKBvbm5mpVRCPBpzn6BDjqghmFc/PluginManager.tar' '1433600' '' 'PluginManager.pkg' '10.4-swcdn-022-3271-pluginmanager' '' '' '' '' '1.6' '' '10.4-swcdn-061-3405-pluginmanager 10.4-swcdn-061-4424-pluginmanager' ''
  passo depois 0 '10.4-swcdn-061-2644-pluginmanager' 'Pro Applications Update 2006-02 - PluginManager' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-2644_PluginManager.tar' 'http://swcdn.apple.com/content/downloads/58/20/061-2644/jpS6qV7ZB7wKg9VX9PfVtY7fV6dwcL9L8c/PluginManager.tar' '1433600' '' 'PluginManager.pkg' '10.4-swcdn-022-3271-pluginmanager' '' '' '' '' '1.6' '' '10.4-swcdn-061-3405-pluginmanager 10.4-swcdn-061-4424-pluginmanager' ''
  passo depois 0 '10.4-swcdn-061-2644-profx' 'Pro Applications Update 2006-02 - ProFX' '05_10.4_Tiger/06_iLife_iWork_ProApps/ProFX.tar' 'http://swcdn.apple.com/content/downloads/58/20/061-2644/jpS6qV7ZB7wKg9VX9PfVtY7fV6dwcL9L8c/ProFX.tar' '1095680' '' 'ProFX.pkg' '10.4-swcdn-022-3271-pluginmanager' '' '' '' '' '1.1' '' '10.4-swcdn-061-3405-pluginmanager 10.4-swcdn-061-4424-pluginmanager' ''
  passo depois 3 '10.4-swcdn-022-3271-pluginmanager' 'Final Cut Pro Update 5.1.4 - PluginManager' '05_10.4_Tiger/06_iLife_iWork_ProApps/022-3271_PluginManager.tar' 'http://swcdn.apple.com/content/downloads/46/57/022-3271/rmqY4rJMxLgmYp8fMxJCfB22drKT5CMvxC/PluginManager.tar' '1361920' '8c67f0af3745601d88fc409a8e53e3ed741779f3' 'PluginManager.pkg' '' '' '' '' '' '1.6.2' '' '10.4-swcdn-061-3405-pluginmanager 10.4-swcdn-061-4424-pluginmanager' ''
  passo depois 3 '10.4-swcdn-061-2585-dvdstudiopro4.1.2update' 'DVD Studio Pro Update 4.1.2' '05_10.4_Tiger/06_iLife_iWork_ProApps/DVDStudioPro4.1.2Update.tar' 'http://swcdn.apple.com/content/downloads/02/37/061-2585/LZTrdD3pJrWfGqzv5ZsPFYkMP82nmnV6Nz/DVDStudioPro4.1.2Update.tar' '13373440' 'bdc3ea1e25f76a31b4c743afadfd91f1398c791f' 'DVDStudioPro4.1.2Update.pkg' '' '/Applications/DVD Studio Pro.app' '4' '4.1.2' '1' '4.1.2' '' '10.4-swcdn-061-3646-dvdstudiopro4.2.1update' ''
  passo depois 3 '10.4-swcdn-061-3405-pluginmanager' 'Pro Applications Update 2007-01 - PluginManager' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-3405_PluginManager.tar' 'http://swcdn.apple.com/content/downloads/00/34/061-3405/xJktnrcyw9JSFTKptGMrDSq7wyyjDpd96P/PluginManager.tar' '1341440' '600027c3eee033adc7be9ecbb17e6f5e0bdf81dd' 'PluginManager.pkg' '' '' '' '' '' '1.7.1' '' '10.4-swcdn-061-4424-pluginmanager' ''
  passo depois 3 '10.4-swcdn-061-3767-cinematoolsupdate4.0.1' 'Cinema Tools Update 4.0.1' '05_10.4_Tiger/06_iLife_iWork_ProApps/CinemaToolsUpdate4.0.1.tar' 'http://swcdn.apple.com/content/downloads/63/62/061-3767/swJZDhd67fxx4fY4PkkQHNvxhQvF6vgyqz/CinemaToolsUpdate4.0.1.tar' '11151360' '66bda3d60928f5ccbd1e28936a2435d77e0fe165' 'CinemaToolsUpdate4.0.1.pkg' '' '/Applications/Cinema Tools.app' '4' '4.0.1' '1' '4.0.1' '' '10.4-swcdn-061-5825-finalcutpro6.0.5update' ''
  passo depois 3 '10.4-swcdn-061-3646-dvdstudiopro4.2.1update' 'DVD Studio Pro Update 4.2.1' '05_10.4_Tiger/06_iLife_iWork_ProApps/DVDStudioPro4.2.1Update.tar' 'http://swcdn.apple.com/content/downloads/14/38/061-3646/PfT9rBjSYtgrRx462CG33BcX8TqBmyW9d2/DVDStudioPro4.2.1Update.tar' '13250560' '18f4e648d0c8651f6534fea858ff58f595aa846a' 'DVDStudioPro4.2.1Update.pkg' '' '/Applications/DVD Studio Pro.app' '4' '4.2.1' '1' '4.2.1' '' '' ''
  passo depois 3 '10.4-swcdn-061-3606-motion302update' 'Motion Update 3.0.2' '05_10.4_Tiger/06_iLife_iWork_ProApps/Motion302Update.tar' 'http://swcdn.apple.com/content/downloads/54/04/061-3606/g9JCG5vq3r9YK5hbqQ7sGqQsCNsNqfSVqk/Motion302Update.tar' '22876160' 'da352aef29f69c2455fdd376888f05cd5417a160' 'Motion302Update.pkg' '' '/Applications/Motion.app' '3' '3.0.2' '1' '3.0.2' '' '10.4-swcdn-061-5825-motionsupport' ''
  passo depois 3 '10.4-swcdn-061-3772-soundtrackpro202update' 'Soundtrack Pro Update 2.0.2' '05_10.4_Tiger/06_iLife_iWork_ProApps/SoundtrackPro202Update.tar' 'http://swcdn.apple.com/content/downloads/46/15/061-3772/kjhdKtDdbNQWmnX8hmSgSdyMNcvxf6LPp4/SoundtrackPro202Update.tar' '74772480' '328f7cfdd943f7f16d3dfc810a34cee9eb4941ca' 'SoundtrackPro202Update.pkg' '' '/Applications/Soundtrack Pro.app' '2' '2.0.2' '1' '2.0.2' '' '10.4-swcdn-061-5825-soundtrackprosupport' ''
  passo depois 0 '10.4-swcdn-061-5825-pluginmanager' 'Pro Applications Update 2008-05 - PluginManager' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-5825_PluginManager.tar' 'http://swcdn.apple.com/content/downloads/30/03/061-5825/Qh4h6Fhgw6Q6njxKp6vSPvzt36g8V8Yvqb/PluginManager.tar' '1413120' '' 'PluginManager.pkg' '10.4-swcdn-061-4424-pluginmanager' '' '' '' '' '1.7.3' '' '' ''
  passo depois 3 '10.4-swcdn-061-4424-pluginmanager' 'PluginManager Update 1.7.3' '05_10.4_Tiger/06_iLife_iWork_ProApps/061-4424_PluginManager.tar' 'http://swcdn.apple.com/content/downloads/52/39/061-4424/BB7jTPmzFHwrh3JyD7P5vd5rdbDfb5NmFT/PluginManager.tar' '1413120' '11d45926ef1da66a924fe10225fc82b218bf9da0' 'PluginManager.pkg' '' '' '' '' '' '1.7.3' '' '' ''
  passo depois 3 '10.4-swcdn-061-4953-imovie-714' 'iMovie Update 7.1.4' '05_10.4_Tiger/06_iLife_iWork_ProApps/iMovie_714.tar' 'http://swcdn.apple.com/content/downloads/57/29/061-4953/xpS92QFbX9v96WF9D9vYH7SzGRxKB4t7rL/iMovie_714.tar' '41768960' '10ed4a380c86c97170dd8b2372a947522b5fdde8' 'iMovie_714.pkg' '' '/Applications/iMovie.app' '7' '7.1.4' '1' '7.1.4' '' '' ''
  passo depois 3 '10.4-swcdn-061-4492-iphoto-714' 'iPhoto Update 7.1.4' '05_10.4_Tiger/06_iLife_iWork_ProApps/iPhoto_714.tar' 'http://swcdn.apple.com/content/downloads/12/47/061-4492/Mtdf6CdVTfvPJdBLmhMypfX4yhySrBPC44/iPhoto_714.tar' '80834560' 'ee5c8eb66cd033e5bee1edfed41882012f61b935' 'iPhoto_714.pkg' '' '/Applications/iPhoto.app' '7' '7.1.4' '1' '7.1.4' '' '10.4-swcdn-061-5569-iphoto-715' ''
  passo depois 3 '10.4-swcdn-061-5569-iphoto-715' 'iPhoto Update 7.1.5' '05_10.4_Tiger/06_iLife_iWork_ProApps/iPhoto_715.tar' 'http://swcdn.apple.com/content/downloads/52/58/061-5569/cHPS9sSK8xnNz96PP3kwLhx5r4rL53ZhKz/iPhoto_715.tar' '11448320' '111509dfaeafb79e2e0c6dc091c9e1f35d3cbbc7' 'iPhoto_715.pkg' '' '/Applications/iPhoto.app' '7' '7.1.5' '1' '7.1.5' '' '' ''
  passo depois 3 '10.4-swcdn-061-5825-fcpqtinstaller' 'Pro Applications Update 2008-05 - FCPQTInstaller' '05_10.4_Tiger/06_iLife_iWork_ProApps/FCPQTInstaller.tar' 'http://swcdn.apple.com/content/downloads/30/03/061-5825/Qh4h6Fhgw6Q6njxKp6vSPvzt36g8V8Yvqb/FCPQTInstaller.tar' '3461120' '921dc077a40b8338ec2a3eba9dc6ac9af343a9b0' 'FCPQTInstaller.pkg' '' '' '' '' '' '7.5.5' '' '' ''
  passo depois 3 '10.4-swcdn-061-5825-finalcutpro6.0.5update' 'Pro Applications Update 2008-05 - FinalCutPro6.0.5Update' '05_10.4_Tiger/06_iLife_iWork_ProApps/FinalCutPro6.0.5Update.tar' 'http://swcdn.apple.com/content/downloads/30/03/061-5825/Qh4h6Fhgw6Q6njxKp6vSPvzt36g8V8Yvqb/FinalCutPro6.0.5Update.tar' '36218880' 'bd3c80a91ef6a62b5464fc7bf90419db3c45fc65' 'FinalCutPro6.0.5Update.pkg' '' '/Applications/Final Cut Pro.app' '6' '6.0.5' '1' '6.0.5' '' '' ''
  passo depois 3 '10.4-swcdn-061-5825-motionsupport' 'Pro Applications Update 2008-05 - MotionSupport' '05_10.4_Tiger/06_iLife_iWork_ProApps/MotionSupport.tar' 'http://swcdn.apple.com/content/downloads/30/03/061-5825/Qh4h6Fhgw6Q6njxKp6vSPvzt36g8V8Yvqb/MotionSupport.tar' '399360' 'f1415392ab70566c2cdd1adb2754c019f145ab68' 'MotionSupport.pkg' '' '' '' '' '' '1.0' '20081213042154' '' ''
  passo depois 3 '10.4-swcdn-061-5825-compressor3.0.5update' 'Pro Applications Update 2008-05 - Compressor3.0.5Update' '05_10.4_Tiger/06_iLife_iWork_ProApps/Compressor3.0.5Update.tar' 'http://swcdn.apple.com/content/downloads/30/03/061-5825/Qh4h6Fhgw6Q6njxKp6vSPvzt36g8V8Yvqb/Compressor3.0.5Update.tar' '23910400' 'aa7fd319d249563e259405dc4423322f493a11b8' 'Compressor3.0.5Update.pkg' '' '/Applications/Compressor.app' '3' '3.0.5' '1' '3.0.5' '' '' ''
  passo depois 3 '10.4-swcdn-061-5825-soundtrackprosupport' 'Pro Applications Update 2008-05 - SoundtrackProSupport' '05_10.4_Tiger/06_iLife_iWork_ProApps/SoundtrackProSupport.tar' 'http://swcdn.apple.com/content/downloads/30/03/061-5825/Qh4h6Fhgw6Q6njxKp6vSPvzt36g8V8Yvqb/SoundtrackProSupport.tar' '450560' '28486756e18623f939c5dbd7672f305135699070' 'SoundtrackProSupport.pkg' '' '' '' '' '' '2.0.2' '' '' ''
  passo depois 3 '10.4-swcdn-061-6152-idvd-704' 'iDVD Update 7.0.4' '05_10.4_Tiger/06_iLife_iWork_ProApps/iDVD_704.tar' 'http://swcdn.apple.com/content/downloads/57/20/061-6152/xBbP2ts6vwmDfsfyBqHxL7hMx6WVhYkdjL/iDVD_704.tar' '30996480' '7cb1dd551b3a8bbe39bc1fc3eb916ab0f00635d2' 'iDVD_704.pkg' '' '/Applications/iDVD.app' '7' '7.0.4' '1' '7.0.4' '' '' ''
  passo depois 3 '10.4-app-itunes-9.2.1' 'iTunes 9.2.1 (G4/G5) / iTunes 9.1.1 (G3)' '05_10.4_Tiger/04_Aplicativos/iTunes9.2.1.dmg' 'http://appldnld.apple.com/iTunes9/061-8725.20100722.Bhnyt/iTunes9.2.1.dmg' '106754220' 'adc7ca871aace3361575dd78e0f69bcbeca186c8' 'iTunes.mpkg' '' '/Applications/iTunes.app' '' '9.2.1' '0' '9.2.1' '' '' ''
  passo depois 3 '10.4-app-safari-4.1.3' 'Safari 4.1.3 (Tiger)' '05_10.4_Tiger/04_Aplicativos/Safari4.1.3Tiger.tar' 'http://swcdn.apple.com/content/downloads/46/51/061-9486/GgtvXszGwSq4FYHjW7LbQjFwnxZ4tHB8y5/Safari4.1.3Tiger.tar' '33402880' '5260c4a1d05207e5d26e93cce88f6986bd9ad65d' 'Safari4.1.3Tiger.pkg' '' '' '' '' '' '1.0' '' '' ''
  passo depois 3 '10.4-app-voiceover-1.4' 'VoiceOver Kit for iPod 1.4 (PowerPC)' '05_10.4_Tiger/04_Aplicativos/VoiceOverMacPPC.tar' 'http://swcdn.apple.com/content/downloads/36/46/041-1242/jrxbg6KnzYJsWPSxjR7FrKwj4cPSrRTYHQ/VoiceOverMacPPC.tar' '32686080' '85a2c982e178ddb2ba3eac115beeddcc66c2afdf' 'VoiceOverMacPPC.pkg' '' '' '' '' '' '1.4.0' '' '' ''
  passo depois 3 '10.4-swcdn-041-85059-idvdextracontent' 'iDVD Extra Content' '05_10.4_Tiger/06_iLife_iWork_ProApps/iDVDExtraContent.pkg' 'http://swcdn.apple.com/content/downloads/16/38/041-85059-A_7LBMN17HSU/tr4jp5m4m4d9yiz46h05et13c3mhw96e6k/iDVDExtraContent.pkg' '543927193' '57419f764006080d1807c1a6808e7f85a5d37a3b' 'com.apple.pkg.iDVDExtraContent' '' '/Applications/iDVD.app' '' '' '1' '' '' '' ''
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
