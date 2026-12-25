#!/bin/sh
# INSTALAR_10.5_Leopard.command
# Gerado pelo Baixador de Updates do Mac OS X PowerPC em 2026-12-24 21:18.
# Instala os updates do Mac OS X 10.5 Leopard que estao nesta pasta, na ordem certa.
#
# COMO USAR, NO MAC ANTIGO:
#   1. Deixe este arquivo na mesma pasta dos instaladores (pode ser a pasta inteira copiada
#      do outro Mac, ou tudo baixado para a mesma pasta pelo Compartilhar na Rede).
#   2. De dois cliques neste arquivo. Se o Mac nao deixar abrir, abra o Terminal
#      (Aplicativos > Utilitarios), digite  sh  e um espaco, arraste este arquivo para a
#      janela do Terminal e aperte Enter.
#   3. Digite a senha de administrador quando ele pedir (uma vez so).
#
# Para so ver o que ele faria, sem instalar nada:  sh INSTALAR_10.5_Leopard.command --simular
# Registro: /Library/Logs/MacOSXUpdatesInstaller.log (abre no Console).

VERSAO_ALVO='10.5'
NOME_SISTEMA='Mac OS X 10.5 Leopard'
VERSAO_BASE='10.5'
VERSAO_FINAL='10.5.8'
MODO='silencioso'
LISTA_PRONTA=1

# fase  essencial  id  nome  arquivo (relativo a esta pasta)
lista() {
  passo combo 2 '10.5-sys-combo-10.5.8' 'Mac OS X 10.5.8 Combo Update (Client Universal)' '06_10.5_Leopard/01_Sistema_e_Combos/MacOSXUpdCombo10.5.8.pkg' 'http://swcdn.apple.com/content/downloads/57/15/041-88057-A_QUE2KJIVGK/avgg6l2va668ewzkpr6ldv5gq3m6cv21xm/MacOSXUpdCombo10.5.8.pkg' '805319878' '34f38e089eab7bb8291f7420f3708cb1887baf63' '' '' '' '' '' '' '' '' '' ''
  passo depois 2 '10.5-swcdn-041-85109-javaformacosx10.5update5' 'Java for Mac OS X 10.5 Update 5' '06_10.5_Leopard/03_Java_e_Runtimes/JavaForMacOSX10.5Update5.pkg' 'http://swcdn.apple.com/content/downloads/44/47/041-85109-A_IKBC059NG8/fuw68r90xvchcjh1yg7i36oaxu2fe2hzh2/JavaForMacOSX10.5Update5.pkg' '169391022' '170638e9944a5d6fc3e2b8fa6d3f7f2a16c85b6f' 'com.apple.pkg.JavaForMacOSX10.5Update5' '' '' '' '' '' '' '' '10.5-rt-java-u10' ''
  passo depois 2 '10.5-swcdn-041-94850-performanceupdate' 'Performance Update' '06_10.5_Leopard/01_Sistema_e_Combos/PerformanceUpdate.pkg' 'http://swcdn.apple.com/content/downloads/12/60/041-94850-A_VAYXU6CU9G/h5z9b4zkv5xy1ltfwz9obdbp7h8pemt7tb/PerformanceUpdate.pkg' '142540' '149657d110aeb9cc9e086ad4f3850b73f68b5565' 'com.apple.pkg.PerformanceUpdate' '' '' '' '' '' '' '' '' ''
  passo depois 2 '10.5-sys-raw-camera-2.7' 'Digital Camera RAW Compatibility Update 2.7' '06_10.5_Leopard/01_Sistema_e_Combos/RAWCameraUpdate.tar' 'http://swcdn.apple.com/content/downloads/57/46/061-7415/PX3rPH4M5WqP56KzVrQdLdzYMpbZNdMnCN/RAWCameraUpdate.tar' '7280640' '93ea812febb363179cd04d5513580b989f9f09e2' 'RAWCameraUpdate.pkg' '' '' '' '' '' '2.7' '' '10.5-sec-2011-004' ''
  passo depois 1 '10.5-swcdn-zzz041-87998-secupd2011-004' 'Security Update 2011-004' '06_10.5_Leopard/02_Seguranca/zzz041-87998_SecUpd2011-004.pkg' 'http://swcdn.apple.com/content/downloads/28/62/041-87998-A_NBPQ2OCMPU/f3hp18657ercp4dl8yxwv1s0e0n9zd7gfz/SecUpd2011-004.pkg' '258977779' '' 'com.apple.pkg.update.security.2011.004.leopard' '10.5-sec-2011-004' '' '' '' '' '' '' '10.5-drv-alkybd-2.0 10.5-drv-wireless-mouse-1.0' ''
  passo depois 2 '10.5-sec-2011-004' 'Security Update 2011-004 (10.5.8 Client)' '06_10.5_Leopard/02_Seguranca/SecUpd2011-004.pkg' 'http://swcdn.apple.com/content/downloads/40/13/041-87980-A_VHBMRI159B/agx0eli99or4hgi2jd4tjwhkzaf9wur62y/SecUpd2011-004.pkg' '258977784' '41b35d33942a43076cc175f1237af6891f49a227' 'com.apple.pkg.update.security.2011.004.leopard' '' '' '' '' '' '' '' '10.5-drv-alkybd-2.0 10.5-drv-wireless-mouse-1.0' ''
  passo depois 2 '10.5-rt-java-u10' 'Java for Mac OS X 10.5 Update 10' '06_10.5_Leopard/03_Java_e_Runtimes/JavaForMacOSX10.5Update10.pkg' 'http://swcdn.apple.com/content/downloads/53/38/041-85057-A_3GW9PC09JW/pv86xntmxno6sqpfg22l8jjot6ija2x7gr/JavaForMacOSX10.5Update10.pkg' '126389229' 'faab832c4685f94bd7e9cc973ea14a6c11901963' 'com.apple.pkg.JavaForMacOSX10.5Update10' '' '' '' '' '' '' '' '' ''
  passo depois 2 '10.5-sec-2012-003' 'Leopard Security Update 2012-003 (Flash Player)' '06_10.5_Leopard/02_Seguranca/SecUpd2012-003.pkg' 'http://swcdn.apple.com/content/downloads/37/18/041-87915-A_1DCV64D7EF/xuws4wouhi06pyw04ehz8v1wx6fc0ls7j9/SecUpd2012-003.pkg' '878862' '13ede51adc65e2c73e40506d7ea515de8127323a' 'com.apple.pkg.update.security.2012.003.leopard' '' '' '' '' '' '' '' '' ''
  passo depois 2 '10.5-sec-flashback-1.0' 'Flashback Malware Removal Tool 1.0' '06_10.5_Leopard/02_Seguranca/FlashbackRemovalUpdate.pkg' 'http://swcdn.apple.com/content/downloads/44/54/041-87912-A_RIG43N4AOC/6uzsr6wpongii6jn5pjzpiv2eib7vi6oyr/FlashbackRemovalUpdate.pkg' '1001303' 'e72da25b28fbb955ff0f514ffe2515cb44902ba7' 'com.apple.pkg.update.flashbackremoval.leopard' '' '' '' '' '' '' '' '' ''
  passo depois 3 '10.5-swcdn-061-3963-garageband-305' 'GarageBand Update 3.0.5' '06_10.5_Leopard/06_iLife_iWork_ProApps/GarageBand_305.tar' 'http://swcdn.apple.com/content/downloads/18/45/061-3963/7Dz9NvdKmCgGLqvdJvdtTCzWxsZ4vV32h2/GarageBand_305.tar' '15810560' 'be575d4d2db6ee9faafd8fc53df1e50d6f62f6c8' 'GarageBand_305.pkg' '' '/Applications/GarageBand.app' '3' '3.0.5' '1' '3.0.5' '' '10.5-swcdn-041-85061-garageband51' ''
  passo depois 3 '10.5-swcdn-041-85101-canon-inkjetprinterdrivers' 'Canon Printer Drivers Update 1.1 - Canon_InkjetPrinterDrivers' '06_10.5_Leopard/07_Impressoras/Canon_InkjetPrinterDrivers.pkg' 'http://swcdn.apple.com/content/downloads/57/24/041-85101-A_5I8D9Z1E0J/cae8aj0aztjnb2s4uv90beslcv5zrbrh5z/Canon_InkjetPrinterDrivers.pkg' '245209547' 'bcb4738d48711b41f7b9a1bb5e8415b2e87f5cde' 'com.apple.pkg.Canon_InkjetPrinterDrivers' '' '' '' '' '' '' '' '' ''
  passo depois 3 '10.5-swcdn-041-85101-canon-inkjetproseries' 'Canon Printer Drivers Update 1.1 - Canon_InkjetProSeries' '06_10.5_Leopard/07_Impressoras/Canon_InkjetProSeries.pkg' 'http://swcdn.apple.com/content/downloads/57/24/041-85101-A_5I8D9Z1E0J/cae8aj0aztjnb2s4uv90beslcv5zrbrh5z/Canon_InkjetProSeries.pkg' '12645363' '3bd931457f592dc7b9c3a93ed48cbbe611eef239' 'com.apple.pkg.Canon_InkjetProSeries' '' '' '' '' '' '' '' '' ''
  passo depois 3 '10.5-swcdn-041-85060-hp-aio' 'HP Printer Drivers Update 1.1.1 - HP_AiO' '06_10.5_Leopard/07_Impressoras/HP_AiO.pkg' 'http://swcdn.apple.com/content/downloads/47/25/041-85060-A_T5H2IWO6L2/f01n1klvqqr9jk0bksgqawey6k1pisgv6b/HP_AiO.pkg' '94398068' '8c219ea013947472a1b6af902d81c6a2fe9f9887' 'com.apple.pkg.HP_AiO' '' '' '' '' '' '' '' '' ''
  passo depois 3 '10.5-swcdn-041-85060-hp-deskjet' 'HP Printer Drivers Update 1.1.1 - HP_Deskjet' '06_10.5_Leopard/07_Impressoras/HP_Deskjet.pkg' 'http://swcdn.apple.com/content/downloads/47/25/041-85060-A_T5H2IWO6L2/f01n1klvqqr9jk0bksgqawey6k1pisgv6b/HP_Deskjet.pkg' '108676338' '9f48e94f9fa6211225c828d94e23ed75f8a17a7d' 'com.apple.pkg.HP_Deskjet' '' '' '' '' '' '' '' '' ''
  passo depois 3 '10.5-swcdn-041-85060-hp-photosmart' 'HP Printer Drivers Update 1.1.1 - HP_Photosmart' '06_10.5_Leopard/07_Impressoras/HP_Photosmart.pkg' 'http://swcdn.apple.com/content/downloads/47/25/041-85060-A_T5H2IWO6L2/f01n1klvqqr9jk0bksgqawey6k1pisgv6b/HP_Photosmart.pkg' '128866027' '8f4d0f88a1916522f825e0c713d6249feaa96c27' 'com.apple.pkg.HP_Photosmart' '' '' '' '' '' '' '' '' ''
  passo depois 3 '10.5-swcdn-041-85060-hp-businessjet' 'HP Printer Drivers Update 1.1.1 - HP_Businessjet' '06_10.5_Leopard/07_Impressoras/HP_Businessjet.pkg' 'http://swcdn.apple.com/content/downloads/47/25/041-85060-A_T5H2IWO6L2/f01n1klvqqr9jk0bksgqawey6k1pisgv6b/HP_Businessjet.pkg' '110470649' 'c3f3145376fd6c83110096352fef8e6df171e70f' 'com.apple.pkg.HP_Businessjet' '' '' '' '' '' '' '' '' ''
  passo depois 3 '10.5-swcdn-041-85060-hp-designjet' 'HP Printer Drivers Update 1.1.1 - HP_Designjet' '06_10.5_Leopard/07_Impressoras/HP_Designjet.pkg' 'http://swcdn.apple.com/content/downloads/47/25/041-85060-A_T5H2IWO6L2/f01n1klvqqr9jk0bksgqawey6k1pisgv6b/HP_Designjet.pkg' '192635968' 'bc3383d8d79e3b3b36e0de7c98340f9f895e0124' 'com.apple.pkg.HP_Designjet' '' '' '' '' '' '' '' '' ''
  passo depois 3 '10.5-swcdn-041-85060-hp-edgeline' 'HP Printer Drivers Update 1.1.1 - HP_Edgeline' '06_10.5_Leopard/07_Impressoras/HP_Edgeline.pkg' 'http://swcdn.apple.com/content/downloads/47/25/041-85060-A_T5H2IWO6L2/f01n1klvqqr9jk0bksgqawey6k1pisgv6b/HP_Edgeline.pkg' '41932976' 'a35d19da6770c6c00e37559dfd4ed675088384e5' 'com.apple.pkg.HP_Edgeline' '' '' '' '' '' '' '' '' ''
  passo depois 3 '10.5-swcdn-041-85060-hp-laserjet' 'HP Printer Drivers Update 1.1.1 - HP_Laserjet' '06_10.5_Leopard/07_Impressoras/HP_Laserjet.pkg' 'http://swcdn.apple.com/content/downloads/47/25/041-85060-A_T5H2IWO6L2/f01n1klvqqr9jk0bksgqawey6k1pisgv6b/HP_Laserjet.pkg' '54911939' '0f75f757e2ef90f91b0352d425d6e0e449b98f86' 'com.apple.pkg.HP_Laserjet' '' '' '' '' '' '' '' '' ''
  passo depois 3 '10.5-app-migration-1.1' 'DVD or CD Sharing / Migration Update 1.1 (Leopard)' '06_10.5_Leopard/04_Aplicativos/MigrationDVDCDSharingLeopard.pkg' 'http://swcdn.apple.com/content/downloads/07/61/041-85091-A_HIS9XAAY4Z/m36j8au6idig3ju3s79rfjnchzt4aayul2/MigrationDVDCDSharingLeopard.pkg' '11633091' '7e47f6957058d3c36c8746e70bf9a2f786cdf56c' 'com.apple.pkg.MigrationDVDCDSharingLeopard' '' '/Applications/Utilities/Migration Assistant.app' '' '1.2.3' '0' '' '' '10.5-app-migration-assistant-1.0' ''
  passo depois 3 '10.5-swcdn-061-5114-numbers-103' 'Numbers Update 1.0.3' '06_10.5_Leopard/06_iLife_iWork_ProApps/Numbers_103.tar' 'http://swcdn.apple.com/content/downloads/51/53/061-5114/Bsmt5MYcHbnbGDpMnGZvVFhfcs9vX7PhzB/Numbers_103.tar' '28620800' '45fda097e00748a9fe2c4f8b16155d531efac121' 'Numbers_103.pkg' '' '/Applications/iWork '\''08/Numbers.app' '1' '1.0.3' '1' '1.0.3' '' '' ''
  passo depois 3 '10.5-swcdn-041-85061-garageband51' 'GarageBand Update 5.1' '06_10.5_Leopard/06_iLife_iWork_ProApps/GarageBand51.pkg' 'http://swcdn.apple.com/content/downloads/56/28/041-85061-A_1NZC8IMCNQ/n6bgtrwef1r2hxeuw42yyt3f1t2x0q97da/GarageBand51.pkg' '145918486' 'ab59944ba07ec066b1212bb2c71dada95526eee0' 'com.apple.pkg.GarageBand51' '' '/Applications/GarageBand.app' '5' '5.1' '1' '' '' '10.5-swcdn-061-7651-unitormididriver' ''
  passo manual 0 '10.5-fw-bluetooth-2.0.1' 'Bluetooth Firmware Update 2.0.1' '06_10.5_Leopard/05_Drivers_e_Firmwares/BluetoothFirmwareUpdate2.0.1.pkg' 'http://swcdn.apple.com/content/downloads/35/36/041-85074-A_MOUDL4NHT5/x3thzouodq1tckv99fa2albrqjf0k2ns4y/BluetoothFirmwareUpdate2.0.1.pkg' '1671448' '' 'com.apple.pkg.BluetoothFirmwareUpdate2.0.1' '' '' '' '' '' '' '' '' ''
  passo depois 3 '10.5-swcdn-041-85069-iphoto-81' 'iPhoto Update 8.1' '06_10.5_Leopard/06_iLife_iWork_ProApps/iPhoto_81.pkg' 'http://swcdn.apple.com/content/downloads/12/43/041-85069-A_3LBXX0GX6A/sgx8yut2jgmi9kub09o950qypfhgpu5fsb/iPhoto_81.pkg' '169128427' 'b0434815787ac6fd3b55ee2b67f3c10c5680e0ac' 'com.apple.pkg.iPhoto_81' '' '/Applications/iPhoto.app' '8' '8.1' '1' '' '' '10.5-swcdn-041-85134-iphoto-812' ''
  passo depois 3 '10.5-swcdn-061-6334-aperture2.1.4update' 'Aperture Update 2.1.4' '06_10.5_Leopard/06_iLife_iWork_ProApps/Aperture2.1.4Update.tar' 'http://swcdn.apple.com/content/downloads/22/25/061-6334/r6zDxQxCRGzSsfDfdLNX4hJcGmS7ckVTrT/Aperture2.1.4Update.tar' '223744000' '8dd08898a82cbf0c659791913058ce89a457bcaf' 'Aperture2.1.4Update.pkg' '' '/Applications/Aperture.app' '2' '2.1.4' '1' '2.1.4' '' '' ''
  passo depois 3 '10.5-swcdn-061-7026-mainstage2.0.1update' 'MainStage 2.0.1' '06_10.5_Leopard/06_iLife_iWork_ProApps/MainStage2.0.1Update.tar' 'http://swcdn.apple.com/content/downloads/11/37/061-7026/2CcV3gkxKTC3tB6yqMYs6fRm3jDPw9kxMM/MainStage2.0.1Update.tar' '219064320' '41384c1b2d5e294ed285f128d82200cd0fe99bf6' 'MainStage2.0.1Update.pkg' '' '/Applications/MainStage.app' '2' '2.0.1' '1' '2.0.1' '' '' ''
  passo depois 3 '10.5-drv-alkybd-2.0' 'Aluminum Keyboard Software Update 2.0' '06_10.5_Leopard/05_Drivers_e_Firmwares/AlKybdSoftwareUpdate.pkg' 'http://swcdn.apple.com/content/downloads/25/51/041-85086-A_0O8GEX5RKH/c20e4b3bz7iq0rp0rgdreyuy4rr1yzpix8/AlKybdSoftwareUpdate.pkg' '11332239' '1718ebac6ea986e3cf2e66e4382cf628b3b9d1d5' 'com.apple.pkg.AlKybdSoftwareUpdate' '' '' '' '' '' '' '' '' ''
  passo depois 3 '10.5-drv-wireless-mouse-1.0' 'Wireless Mouse Software Update 1.0' '06_10.5_Leopard/05_Drivers_e_Firmwares/WirelessMouseSoftware.pkg' 'http://swcdn.apple.com/content/downloads/12/31/041-85087-A_RG7AE7E9M7/zgdai3d1bte8i0yvhf0392ltx0t875idaw/WirelessMouseSoftware.pkg' '37844559' '0dbe64b5de0d51d7a24e249ab4453732a04088df' 'com.apple.pkg.WirelessMouseSoftware' '' '' '' '' '' '' '' '' ''
  passo depois 3 '10.5-swcdn-061-7028-waveburner1.6.1update' 'WaveBurner 1.6.1' '06_10.5_Leopard/06_iLife_iWork_ProApps/WaveBurner1.6.1Update.tar' 'http://swcdn.apple.com/content/downloads/49/32/061-7028/67zpxv8dTrQJH53mHcrWMN2C3NT9TwhZ4g/WaveBurner1.6.1Update.tar' '94085120' 'c3f528c3e96b5bdfdc72f3c22846d4a4a1efe17c' 'WaveBurner1.6.1Update.pkg' '' '/Applications/WaveBurner.app' '1.6' '1.6.1' '1' '1.6.1' '' '' ''
  passo depois 3 '10.5-swcdn-061-7651-unitormididriver' 'Unitor Family Driver 2.5' '06_10.5_Leopard/06_iLife_iWork_ProApps/UnitorMIDIDriver.tar' 'http://swcdn.apple.com/content/downloads/36/52/061-7651/7gpdLjPvprYgzT78xWTXfrcRLVmXhRmp8Z/UnitorMIDIDriver.tar' '1003520' '0bf9189d37adbd159c0e2df4ce884b7c6ca0553d' 'UnitorMIDIDriver.pkg' '' '' '' '' '' '2.5' '' '' ''
  passo depois 3 '10.5-swcdn-041-88099-ilifeslideshow-11' 'iLife Support 9.0.4 - iLifeSlideshow_11' '06_10.5_Leopard/06_iLife_iWork_ProApps/iLifeSlideshow_11.pkg' 'http://swcdn.apple.com/content/downloads/29/34/041-88099-A_S1MAC4TY4L/ds3jxqea3w7o90jdvzkjhywvirr6dn4puc/iLifeSlideshow_11.pkg' '67411018' '9267fb4a78e0d1abcfcf0d68b7c076bef91b37b1' 'com.apple.pkg.iLifeSlideshow_11' '' '/Applications/iPhoto.app|/Applications/iMovie.app|/Applications/iWeb.app' '' '' '1' '' '' '' ''
  passo depois 3 '10.5-swcdn-041-88099-ilifemediabrowser-215' 'iLife Support 9.0.4 - iLifeMediaBrowser_215' '06_10.5_Leopard/06_iLife_iWork_ProApps/iLifeMediaBrowser_215.pkg' 'http://swcdn.apple.com/content/downloads/29/34/041-88099-A_S1MAC4TY4L/ds3jxqea3w7o90jdvzkjhywvirr6dn4puc/iLifeMediaBrowser_215.pkg' '2473507' '858049c90538a8463b2010f3fcb5716e01e6ae94' 'com.apple.pkg.iLifeMediaBrowser_215' '' '/Applications/iPhoto.app|/Applications/iMovie.app|/Applications/iWeb.app' '' '' '1' '' '' '' ''
  passo depois 3 '10.5-swcdn-041-85068-imovie-806' 'iMovie Update 8.0.6' '06_10.5_Leopard/06_iLife_iWork_ProApps/iMovie_806.pkg' 'http://swcdn.apple.com/content/downloads/03/07/041-85068-A_8WN3H3ROS2/ijk4j51iwvlg3i2kdm40kmta3jgaiyjyeg/iMovie_806.pkg' '37152508' '67b45ec5efb7158da2952bbd4c3b6e6347950cb3' 'com.apple.pkg.iMovie_806' '' '/Applications/iMovie.app' '8' '8.0.6' '1' '' '' '' ''
  passo depois 3 '10.5-swcdn-041-85134-iphoto-812' 'iPhoto Update 8.1.2' '06_10.5_Leopard/06_iLife_iWork_ProApps/iPhoto_812.pkg' 'http://swcdn.apple.com/content/downloads/63/07/041-85134-A_LOFT506JQK/5piymlwjkc90p5auwp8lqt6cp1lj7rywin/iPhoto_812.pkg' '13588377' '7d016d9cfa5d517b62034b43138475503e7b4781' 'com.apple.pkg.iPhoto_812' '' '/Applications/iPhoto.app' '8.1' '8.1.2' '1' '' '' '' ''
  passo depois 0 '10.5-app-iwork-9.0.3' 'iWork Update 3 (iWork 9.0.3)' '06_10.5_Leopard/06_iLife_iWork_ProApps/iWork09_Update3.dmg' 'http://archive.org/download/Macintosh_Garden_Applications_2021_I/iWork09_Update3.dmg' '62520395' '' 'iWork09_Update3.pkg' '10.5-app-iwork-9.0.5' '/Applications/iWork '\''09/Pages.app|/Applications/iWork '\''09/Keynote.app|/Applications/iWork '\''09/Numbers.app' '' '' '1' '9.0.3' '' '' ''
  passo depois 0 '10.5-app-iwork-9.0.4' 'iWork Update 4 (iWork 9.0.4)' '06_10.5_Leopard/06_iLife_iWork_ProApps/iWork_9.0.4_Update.dmg' 'http://archive.org/download/Macintosh_Garden_Applications_2021_I/iWork_9.0.4_Update.dmg' '66517712' '' 'iWork_9.0.4_Update.pkg' '10.5-app-iwork-9.0.5' '/Applications/iWork '\''09/Pages.app|/Applications/iWork '\''09/Keynote.app|/Applications/iWork '\''09/Numbers.app' '' '' '1' '9.0.4' '' '' ''
  passo depois 3 '10.5-app-iwork-9.0.5' 'iWork Update 5 (iWork 9.0.5)' '06_10.5_Leopard/06_iLife_iWork_ProApps/iWork9.0.5Update.dmg' 'http://archive.org/download/Macintosh_Garden_Applications_2021_I/iWork9.0.5Update.dmg' '69988282' 'c85dfb9219f8d15b789e5d0303e30bf9cd21ac62' 'iWork_9.0.5_Update.pkg' '' '/Applications/iWork '\''09/Pages.app|/Applications/iWork '\''09/Keynote.app|/Applications/iWork '\''09/Numbers.app' '' '' '1' '9.0.5' '' '' ''
  passo depois 3 '10.5-app-qt-7.7' 'QuickTime 7.7 (Leopard)' '06_10.5_Leopard/04_Aplicativos/QuickTime770Leopard.dmg' 'http://appldnld.apple.com/QuickTime/041-0741.20110803.fEi4R/QuickTime770Leopard.dmg' '72195463' '0deb99cc44015af7c396750d2c9dd4cbd59fb355' 'com.apple.pkg.QuickTime770_Leopard' '' '/Applications/QuickTime Player.app' '' '7.7' '0' '' '' '' ''
  passo depois 3 '10.5-swcdn-061-3887-compressorupdate2.3.1' 'Compressor Update 2.3.1' '06_10.5_Leopard/06_iLife_iWork_ProApps/CompressorUpdate2.3.1.tar' 'http://swcdn.apple.com/content/downloads/17/55/061-3887/zDLbx2Pk846TdqnXW7bfM4B2zy9pRHsRVC/CompressorUpdate2.3.1.tar' '65658880' '1cf7581250ca02c4cd65f992522dc7e715bcc96c' 'CompressorUpdate2.3.1.pkg' '' '/Applications/Compressor.app' '2' '2.3.1' '1' '2.3.1' '' '' ''
  passo depois 3 '10.5-swcdn-061-5990-frontrowupdate2.1.7' 'Front Row Update 2.1.7' '06_10.5_Leopard/04_Aplicativos/FrontRowUpdate2.1.7.tar' 'http://swcdn.apple.com/content/downloads/04/63/061-5990/RjHtRmQLR5Nz7XrtkkV3DSZHNQ8LzyxRgF/FrontRowUpdate2.1.7.tar' '13926400' 'd5890689557d219cfa89f5476bdf97428c31c4c7' 'FrontRowUpdate2.1.7.pkg' '' '/System/Library/CoreServices/Front Row.app' '2' '2.1.7' '1' '2.1.7' '' '' ''
  passo depois 3 '10.5-app-safari-5.0.6' 'Safari 5.0.6 (Leopard)' '06_10.5_Leopard/04_Aplicativos/Safari5.0.6Leopard.pkg' 'http://swcdn.apple.com/content/downloads/06/14/041-85126-A_LQFD9HSQU4/glkxuf5aewcdrfw2xj44np9xp7upuarutb/Safari5.0.6Leopard.pkg' '55106891' '2e1aae379bd6ad03e41235f2c8ce7e25eb9b6ce1' 'com.apple.pkg.Safari50Leopard' '' '/Applications/Safari.app' '' '5.0.6' '0' '' '' '' ''
  passo depois 3 '10.5-app-migration-assistant-1.0' 'Leopard Migration Assistant Update 1.0' '06_10.5_Leopard/04_Aplicativos/LeopardMigrationAssistant.pkg' 'http://swcdn.apple.com/content/downloads/16/18/041-87961-A_AVVZMGYKLX/ayy0qlne3d9lujmf4ahqj2pr1c9jzziqoj/LeopardMigrationAssistant.pkg' '4614202' 'a4c6b8ce5dd0e60e557ea8f5a9847b69ab457bf4' 'com.apple.pkg.update.migrationassistant.2011.leopard' '' '/Applications/Utilities/Migration Assistant.app' '' '1.2.4' '0' '' '' '' ''
  passo depois 3 '10.5-swcdn-zzzz041-88055-corefp1' 'iTunes 10.6.3 - CoreFP1' '06_10.5_Leopard/04_Aplicativos/CoreFP1.pkg' 'http://swcdn.apple.com/content/downloads/10/06/041-88055-A_0XDTF2FW5A/wxhqcpxiq7z3v1fabxbvrvvtq2pbbqkude/CoreFP1.pkg' '32414964' '416bc092353af0b368c5e5139f3aa9b4376afbc3' 'com.apple.pkg.CoreFP1' '' '/Applications/iTunes.app' '' '10.6.3' '0' '' '' '' '10.5-app-itunes-10.6.3'
  passo depois 3 '10.5-swcdn-zzzz041-88055-corefp' 'iTunes 10.6.3 - CoreFP' '06_10.5_Leopard/04_Aplicativos/CoreFP.pkg' 'http://swcdn.apple.com/content/downloads/10/06/041-88055-A_0XDTF2FW5A/wxhqcpxiq7z3v1fabxbvrvvtq2pbbqkude/CoreFP.pkg' '8381418' '31b41a3415872f4c9b89b2ee2ce75833a9bf9c53' 'com.apple.pkg.CoreFP' '' '/Applications/iTunes.app' '' '10.6.3' '0' '' '' '' '10.5-app-itunes-10.6.3'
  passo depois 0 '10.5-drv-airport-5.3.2' 'AirPort Utility 5.3.2 (Leopard)' '06_10.5_Leopard/05_Drivers_e_Firmwares/AirPortUtility_Leopard.dmg' 'https://download.info.apple.com/Mac_OS_X/061-4614.20080611.vbh98/AirPortUtility_Leopard.dmg' '9211880' '' 'AirPortUtility_Leopard.pkg' '10.5-drv-airport-5.6.1' '/Applications/Utilities/AirPort Utility.app' '' '5.3.2' '0' '5.3.2' '' '' ''
  passo depois 0 '10.5-swcdn-041-84870-airmacutility' 'AirPort Utility 5.6.1' '06_10.5_Leopard/04_Aplicativos/AirMacUtility.pkg' 'http://swcdn.apple.com/content/downloads/53/44/041-84870-A_PGTTC3Z0QY/33xssx640jlv2p2btuxycwdiqi3un88czx/AirMacUtility.pkg' '10151236' '' 'com.apple.pkg.AirMacUtility' '10.5-drv-airport-5.6.1' '' '' '' '' '' '' '' ''
  passo depois 3 '10.5-drv-airport-5.6.1' 'AirPort Utility 5.6.1' '06_10.5_Leopard/05_Drivers_e_Firmwares/AirPortUtility.pkg' 'http://swcdn.apple.com/content/downloads/30/14/041-84850-A_JMXR0OFDCV/touza9d6zsrqzky1182jmeb2b7l617w9ty/AirPortUtility.pkg' '10151209' '7121e5d2888d2c1fd92d2b6a9db9ad5d51c62ad7' 'com.apple.pkg.AirPortUtility' '' '/Applications/Utilities/AirPort Utility.app' '' '5.6.1' '0' '' '' '' ''
  passo depois 3 '10.5-swcdn-zzzz041-88055-applemobiledevicesupport' 'iTunes 10.6.3 - AppleMobileDeviceSupport' '06_10.5_Leopard/04_Aplicativos/AppleMobileDeviceSupport.pkg' 'http://swcdn.apple.com/content/downloads/10/06/041-88055-A_0XDTF2FW5A/wxhqcpxiq7z3v1fabxbvrvvtq2pbbqkude/AppleMobileDeviceSupport.pkg' '6352062' 'b58580e3e495f49b379756e934c79ee95d9f0b98' 'com.apple.pkg.AppleMobileDeviceSupport' '' '/Applications/iTunes.app' '' '10.6.3' '0' '' '' '' '10.5-app-itunes-10.6.3'
  passo depois 3 '10.5-swcdn-zzzz041-88055-ituneslibrary' 'iTunes 10.6.3 - iTunesLibrary' '06_10.5_Leopard/04_Aplicativos/iTunesLibrary.pkg' 'http://swcdn.apple.com/content/downloads/10/06/041-88055-A_0XDTF2FW5A/wxhqcpxiq7z3v1fabxbvrvvtq2pbbqkude/iTunesLibrary.pkg' '987044' '9f91a3306f290ee2b5631747f0afc876d8386b70' 'com.apple.pkg.iTunesLibrary' '' '/Applications/iTunes.app' '' '10.6.3' '0' '' '' '' '10.5-app-itunes-10.6.3'
  passo depois 3 '10.5-swcdn-zzzz041-88055-itunesaccess' 'iTunes 10.6.3 - iTunesAccess' '06_10.5_Leopard/04_Aplicativos/iTunesAccess.pkg' 'http://swcdn.apple.com/content/downloads/10/06/041-88055-A_0XDTF2FW5A/wxhqcpxiq7z3v1fabxbvrvvtq2pbbqkude/iTunesAccess.pkg' '985775' 'e8315790d285020b5907186673b407af05e6eae4' 'com.apple.pkg.iTunesAccess' '' '/Applications/iTunes.app' '' '10.6.3' '0' '' '' '' '10.5-app-itunes-10.6.3'
  passo depois 3 '10.5-app-itunes-10.6.3' 'iTunes 10.6.3' '06_10.5_Leopard/04_Aplicativos/iTunesX.pkg' 'http://swcdn.apple.com/content/downloads/10/06/041-88055-A_0XDTF2FW5A/wxhqcpxiq7z3v1fabxbvrvvtq2pbbqkude/iTunesX.pkg' '127831546' '4393c3c1e011827b6bddc3b9a1502519c8c92a28' 'com.apple.pkg.iTunesX' '' '/Applications/iTunes.app' '' '10.6.3' '0' '' '' '' ''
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
