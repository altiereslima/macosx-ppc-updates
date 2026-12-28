# Mac OS X PowerPC: AirPort Utility em discos originais

Verificado em 28/12/2026. As duas versões são Universal (PowerPC de 32 bits e Intel i386). São instaladores históricos em imagens de discos originais da Apple preservadas no Internet Archive, não downloads Apple ainda ativos. Use como referências manuais; não entram na rota de atualização automática.

| Versão | Disco e download direto | Tamanho da ISO | SHA-256 da ISO |
|---|---|---:|---|
| AirPort Utility 5.2 (520.16) | [AirPort, 2Z691-6024-A (2007)](https://archive.org/download/air-port_202608/AirPort.iso) | 121.839.616 bytes | `3b128d1c0901c19f83307d3eeca3e36e86f040620287245c624b2c4f6f3dd7f5` |
| AirPort Utility 5.3 (530.22) | [Time Capsule, 22691-6079-A (2008)](https://archive.org/download/Time_Capsule_802.11n_Wi-Fi_Hard_Drive_Version_1.0_22691-6079-A_2008/Time%20Capsule%20802.11n%20Wi-Fi%20Hard%20Drive%20Version%201.0%20%2822691-6079-A%29%282008%29.iso) | 79.529.984 bytes | `867d2a7b41958b8a80f618428e14c2b14bd017c7b8470a8b543339934cb64a94` |

- **5.2:** o instalador `com.apple.mpkg.AirPort` contém `com.apple.airport.airportutility` 5.2 (520.16) e AirPort Disk Utility/Agent 1.2 (120.16). A verificação principal aceita Mac OS X 10.4.x e 10.5.x. A exigência de 10.4.8 pertence a um componente Intel opcional, não ao utilitário principal.
- **5.3:** o disco Time Capsule 1.0 contém pacotes separados para Tiger e Leopard. Ambos carregam o mesmo build 530.22. A seleção do instalador encaminha 10.4.x ao pacote Tiger e 10.5.x ao pacote Leopard.
- Cada ISO foi baixada integralmente duas vezes com hashes iguais e comparada com o SHA-1 do Internet Archive. Os metadados internos e cabeçalhos dos binários foram inspecionados sem instalar nem executar. As versões 5.2.1, 5.3.1 e 5.3.2 já catalogadas são distintas.
