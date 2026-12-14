# Technical evidence and constraints

The owner authorized reuse of the text conversation “LG TV 컨트리락 해제”. All 71 text turns were retrieved on 2026-12-13; image contents were not available in the text history. Original transcripts, endpoints, keys and device dumps are not part of this repository.

Observed owner-provided successful sequence:

```sh
luna-send -n 1 -f luna://com.webos.service.config/setConfigs '{"configs":{"tv.model.languageCountrySel":"KR"}}'
luna-send -n 1 -f luna://com.webos.service.sdx/setCountrySettingByManual '{"code2":"KR","code3":"KOR","type":"smart","uniqueIndex":"<request-id>"}'
```

Both calls returned `returnValue: true`. Subsequent reads showed Configd `tv.model.languageCountrySel=KR`, settings service `smartServiceCountryCode2=KR`, `smartServiceCountryCode3=KOR`, SDX `HOST=KR.lgtvsdp.com`, `X-Device-Country=KR`, `X-Device-Country-Group=KR`. `localeCountryGroup` still showed `langSelUS`; the program deliberately does not change it. The sample uniqueIndex in the original experiment was a request parameter; this implementation generates a fresh numeric request identifier. That variation remains to be verified on hardware.

Read methods: Configd `getConfigs`, settings service `getSystemSettings` with category `option`, and SDX `getHttpHeaderForServiceRequest`. The country table is read from `/usr/palm/sdx/country_codes_v5.xml`. Model/firmware reads use `com.webos.service.tv.systemproperty/getSystemInfo`; webOS reads `/etc/webos-release` with a strict version key, then `nyx-cmd OSInfo query webos_release` when needed. These automatic identity reads need physical-device validation; missing/unknown values cannot pass the write gate.

Earlier owner evidence showed SDX-only changes reverting to US7 and Configd-only changes leaving a stale SDX server. This motivates checking all three layers. The program never writes SettingsService country fields directly, patches LG executables, changes hardware options, edits Configd database files, or installs startup hooks.

Transactions use an atomic local JSON backup/journal. A journal is persisted before each write. Each write is issued at most once per transaction. An interrupted Configd call is resolved by reading the group before SDX; an interrupted SDX call advances to reads only. API rejection stops the transaction. Timeouts preserve the backup and require review. No automatic rollback is attempted because it would be another TV mutation requiring review.

Reconnects use the same endpoint and pinned server key. This avoids selecting another TV by model alone. DHCP address changes require manual reconnection. Three matching reads confirm only present state, not persistence across future power cycles. Host-key equality provides device binding under the assumption that the TV has a unique SSH host key; cloned SSH host keys weaken that binding.

Restoration reapplies the original effective group and country using the same APIs. It cannot recreate whether a Configd factory override originally existed. No API for safely deleting only that override was verified, so this limitation is explicit.
