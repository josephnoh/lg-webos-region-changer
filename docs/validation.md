# Validation status — 2026-12-14

This is a preview build. On 2026-12-13, the owner authorized discovery and read-only connection testing. SSDP found one LG TV and its public UPnP description identified model 65SK9000PUA. Root SSH refused the connection, so authenticated identity, version, UID and country reads remain unverified. The original owner-reported commands are evidence for the API sequence, not end-to-end validation of this application.

| Requirement | Implementation and evidence | Remaining work |
|---|---|---|
| Standalone macOS GUI | PySide6 app bundles for arm64 and x86_64; no user Python install | Apple Developer ID signing/notarization |
| Apple Silicon | Native Cocoa simulator launch and rendering | Authenticated TV inspection (SSH currently refused) |
| Intel | x86_64 Cocoa launch under Rosetta; tests pass under x86_64 Python | Physical Intel Mac validation |
| Windows | Portable GUI/SSH core and manual CI preview workflow | No Windows GUI package offered; core tests only |
| TV IP discovery | Bounded SSDP search successfully found the real TV; public UPnP description confirmed its model; manual fallback available | Packaged GUI LAN-permission flow remains untested |
| Model/webOS/firmware | Read APIs, release file and nyx fallback; unknown values block writes | Validate returned formats on TV |
| Root status | Authenticated UID check | First real connection |
| Root tool integration | Existing Homebrew SSH interoperability and localized unknown/missing/installed guidance; documentation links open only on click | First-time RootMyTV/SlopBro execution is **not implemented** |
| SSH keys | Unique RSA3072, 0600 private file, approved root registration, fresh key login check | Verify actual server key path and legacy RSA on hardware |
| Country change | KR-only gate; TV XML membership; Configd→read→SDX | Real application transaction; generated uniqueIndex compatibility |
| Backup/restore | Atomic local country snapshot and write-ahead journal; device binding; simulator recovery | Physical restore and Configd override provenance restoration (unavailable) |
| Reconnect | Same-IP, same-fingerprint retry; ambiguous writes not repeated | Physical reboot and DHCP change handling |
| Verification | Configd + SettingsService + SDX country/group/host; three reads | Long-term persistence, cold boot, app availability and playback |
| Korean/English | Switchable GUI and two READMEs; simulator UI workflow passed | Some technical error/log strings remain English |
| Privacy | No transcript, keys or personal endpoints in source; allowlisted anonymous export | Review any future device test evidence before publication |
| Public source | CC0-dedicated own code, third-party notices, tests, build and manual CI scripts | Physical-device validation before a stable release |
| APP/DMG | Ad-hoc signed bundles; DMGs, app ZIPs, SHA256 manifest | Gatekeeper behavior with an internet-downloaded release and notarization |

## Automated evidence

- The original 27 tests passed on local arm64 and Rosetta x86_64. The 0.1.1 public preparation added an invalid SSDP sender regression and a separately scoped legacy backend; 52 tests passed on local Python 3.13, including 24 mocked legacy-OpenSSH boundary tests.
- Tests cover unsupported firmware/root denial, explicit confirmation, country/XML validation, backup-before-write, write ordering, reboot interruption, no mutation replay, rejected calls, SDX mismatch, restore identity/target checks, SSH host-key mismatch, private-key reuse/permissions, Luna method allowlist, and anonymous export fields.
- Homebrew onboarding covers 18 Korean/English app-installation and Root-state combinations. Unknown/existing Root blocks Developer Mode installation links. State selection triggers no browser/TV action; only fixed documentation links open on click.
- Simulator GUI workflow passed: Korean/English, backup, KR transition, original-country restoration, diagnostic export.
- Both packaged apps launched using the native Cocoa platform in simulator mode and produced window screenshots.
- Ad-hoc signatures were verified on clean staging copies. Source workspace is a file-provider folder that can add Finder metadata to APP directories, so use the DMG or app ZIP for installation.
- DMG checksums were verified; SHA256 hashes are supplied separately.

## First physical-device test — read-only result

- Owner approved discovery and read-only connection tests on 2026-12-13.
- SSDP discovered one TV. Public UPnP XML returned `manufacturer=LG Electronics`, `modelName=65SK9000PUA`.
- TCP connections to Root SSH (22), developer SSH (9922) and developer key server (9991) were refused. webOS control ports 3000 and 3001 accepted TCP connections.
- An existing TV SSH key file and known_hosts file were present locally; no private key contents were printed or copied. Because the SSH handshake could not start, the server fingerprint was not verified and no authentication attempt was made.
- No `id`, Luna getter/setter, key registration, backup, country change, restoration or reboot command was sent to the TV. No client registration or TV pairing prompt was requested.
- webOS version, firmware, Root status and current country/SDX settings therefore remain unverified.
- The owner was using the TV and could not inspect Homebrew Channel's SSH status. Further connection attempts stopped. Resume with a status check when convenient; enabling SSH or changing any setting requires separate authorization.
- Personal IPs, unique device identifiers, raw XML and SSH credentials are excluded from this record.

For a later authorized test, start with **Connect & inspect** using the owner's existing root key and an independently verified server fingerprint. Do not generate/register new keys, change country, restore, or reboot in a read-only test. A TV already configured for KR can be validated read-only; there is no need to return it to US.

The 0.1.0 local installers used Python 3.10.4 and are excluded from public release assets. Version 0.1.1 public macOS previews are built with maintained Python 3.13 on GitHub runners. Source publication was authorized on 2026-12-14; the workflow and release pages record exact build results and runtime versions.

During public preparation the dependency audit found issues in the earlier Paramiko/cryptography pins. They were upgraded to Paramiko 5.0.0 and cryptography 51.0.1; the new runtime requirement audit reported no known vulnerabilities. This is a package-database check, not a complete audit of the application or OS libraries. Default SSH keeps modern algorithms. Opt-in macOS legacy RSA uses built-in OpenSSH, an existing unencrypted key and a strictly pinned temporary known_hosts file; it remains physically unverified.

## Public CI and packaging

GitHub run 49196366713 completed successfully: 52 tests passed on both macOS architectures; Windows passed 49 tests and skipped 3 POSIX-only secure-file tests for the macOS-only legacy backend. The default Windows code path rejects that backend; no Windows GUI binary is offered.

## Public artifact minimum OS

The bundled Qt Python binding declares macOS 15.0 even though the Qt framework itself declares 13.0. Public 0.1.1 installers therefore require **macOS 15 or later**. CI-built application binaries retain their matching license inventory; final local packaging only corrects the minimum-OS metadata, re-signs the app ad-hoc and creates the public images. The release provenance file records the CI source and packaging commit.
