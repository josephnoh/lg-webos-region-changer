# Installation and TV preparation

[한국어](installation_KR.md) · [Project overview](../README_EN.md) · [Download v0.1.1](https://github.com/josephnoh/lg-webos-region-changer/releases/tag/v0.1.1)

This guide separates installing the Mac app from preparing access to the TV. You can install and open the Mac app without modifying a TV. Country changes require **authorized root SSH**, not just an installed Homebrew icon or a Developer Mode account.

## Install the Mac app

1. Check **Apple menu → About This Mac**. Use the `arm64.dmg` download for an Apple chip, or `x86_64.dmg` for an Intel processor. macOS 15 or later is required.
2. Download from the project's [v0.1.1 release](https://github.com/josephnoh/lg-webos-region-changer/releases/tag/v0.1.1). Open the DMG and drag the app into Applications. An APP ZIP is an alternative; source archives are for developers. `SHA256SUMS.txt` lists the release file checksums.
3. Open the app from Applications. The preview is ad-hoc signed and **not notarized by Apple**. After verifying the source, use **System Settings → Privacy & Security → Open Anyway** if macOS offers that option. You do not need to disable macOS security globally.
4. Allow local-network access if macOS asks. Keep the TV powered on and connect both devices to the same private IPv4 network. Guest networks, wireless client isolation and VPN routing can interfere.

The app includes its Python runtime; Node is not required. External root tools have their own requirements and are not included in this download.

## Choose the right setup path

| What you know | Next step |
|---|---|
| Existing authorized root SSH works | Go directly to [the first inspection](#first-connection-read-only). Homebrew installation is optional. |
| Homebrew Channel is present | Check [Homebrew root and SSH status](#homebrew-channel-and-root-ssh). |
| The TV was rooted before, or you cannot establish its root status | Leave LG Developer Mode uninstalled. Check the TV home screen, previous setup notes and existing connection details before choosing a recovery method. |
| The TV is confirmed unrooted; you only need app development/sideloading | Use the [Developer Mode path](#developer-mode-for-a-confirmed-unrooted-tv). It does not enable country changes. |
| The TV is confirmed unrooted; you want root | Check compatibility and read [root preparation](#root-and-homebrew-preparation). |

**Do not install LG Developer Mode just because Homebrew Channel is missing or SSH is refused.** A missing icon, a closed port or a Homebrew app installed without root does not establish the TV's root state. Root tools explicitly warn against installing Developer Mode while rooted. If root was previously used and access is now unavailable, preserve existing backups and consult the original root project's recovery/support instructions. [DejaVuln warning](https://github.com/throwaway96/dejavuln-autoroot#instructions), [SlopBro warning in its payload](https://github.com/throwaway96/slopbro/blob/main/wwwroot/autoroot.sh)

The Mac app's **Homebrew help** has unknown, not installed and installed choices. They are user-selected guidance states, not an automatic diagnosis. Opening the help, choosing a state or reading an error does not install Homebrew, execute a root tool, enable SSH, register a key or reboot the TV.

![Homebrew guidance in the Mac app; no installation is performed](../screenshots/homebrew-missing-en.png)

## Check model and firmware compatibility

Find the model, software/firmware version and webOS version in the TV's information screen. Menu names vary; older TVs commonly show **Settings → General → About This TV**, while newer models use Support or TV Information. Record the complete model suffix if available. Do not install an update to identify the version.

Use [CanI.RootMy.TV](https://cani.rootmy.tv/) with the exact model and firmware, then open the method's original instructions. Firmware numbers are model-specific: a similar model, a shared model year or a higher number alone is not enough to infer compatibility.

For the reference **65SK9000PUA.AUS**, the checker project's [model data](https://github.com/webosbrew/caniroot/blob/main/src/models.gen.js) maps the 65-inch set to `m16pp`, `goldilocks`, OTA ID `HE_DTV_W18H_AFADATAA`. As checked on 2026-12-14, its [exploit data](https://github.com/webosbrew/caniroot/blob/main/src/exploits.gen.js) lists **05.50.70 / webOS 4.4.3-22** for DejaVuln, faultmanager and SlopBro, and marks RootMy.TV patched for that build. Recheck the current upstream data before acting; this is not a guarantee of a successful installation.

This project's separate country-change restriction is **65SK9000PUA / webOS 4.4.3 / 05.50.70, KR/KOR target only**. The earlier owner-reported Configd/SDX result is the basis for that restriction. A broader upstream root compatibility list does not expand it.

## Root and Homebrew preparation

This section is for a TV whose root status has been established. Root installation or recovery is a separate operation that changes the TV. LG webOS Region Changer currently provides documentation links, not an automatic installer or a root/recovery runner.

1. Check the exact model/firmware above and read the [webOS Homebrew rooting overview](https://www.webosbrew.org/rooting/).
2. Choose a compatible method using its current original instructions. Review its Developer Mode requirement; it varies by method.
3. Prepare its prerequisites before beginning. The supported paths below have different setup needs.
4. Follow that upstream project's complete procedure, including its removal/reboot instructions. Do not mix steps from several methods.
5. After setup, open Homebrew Channel and verify root status, then prepare root SSH below. An app installation alone is not proof of root.

| Upstream method | Preparation and procedure |
|---|---|
| [DejaVuln](https://github.com/throwaway96/dejavuln-autoroot#instructions) | The SlopBro author recommends it for webOS 3.5/4.x. Requires a computer and a USB drive; use one FAT32 or NTFS partition, extract the release archive at its root, and remove other TV USB drives. LG Developer Mode must be absent. The [illustrated guide](https://www.webosbrew.org/guides/rooting/dejavuln/) covers the Music/Media Player procedure. |
| [SlopBro](https://github.com/throwaway96/slopbro#running) | Requires Python 3.8+ on the computer and network access in both directions. Its normal procedure uses a TV pairing prompt and launches an on-screen page. Read its version selection and troubleshooting instructions. A pairing approval or launched page does not prove the root payload finished. |
| [faultmanager](https://github.com/throwaway96/faultmanager-autoroot#instructions) | Its procedure starts through Developer Mode and SSH. Use this only as the selected upstream method for a confirmed unrooted TV; its instructions require removing LG Developer Mode before rebooting after root setup. |

The links above are external projects. No exploit execution commands or payloads are supplied here. Do not open the old RootMy.TV slider as a generic installation step; use a method listed for the current firmware. Root support and patch status can change.

## Homebrew Channel and root SSH

If existing root SSH already works, keep using it and skip this section. Otherwise, on a TV with Homebrew Channel:

1. Open **Homebrew Channel → Settings** on the TV. Read **Root status**; the expected rooted status is `ok`.
2. Check **Root configuration → SSH Server**. Viewing its state is separate from changing it.
3. If root is confirmed and you choose to enable SSH, switch **SSH Server** on. Homebrew's settings state that configuration changes require a system reboot; use its **System reboot** when you are ready. This changes/restarts the TV and is outside a read-only test.
4. After the TV returns, check its IP again. Use the authorized root login, normally `root` on TCP **22**, with the credentials configured during your setup.

These screen labels and reboot behavior are documented in Homebrew's [settings implementation](https://github.com/webosbrew/webos-homebrew-channel/blob/main/frontend/views/SettingsPanel.js). Some versions document an initial `alpine` password before keys are provisioned; prefer your existing authorized key and follow the installed version's [remote-access instructions](https://github.com/webosbrew/webos-homebrew-channel#features). Do not assume a default password or an old key is still valid.

If Root status is not `ok`, controls are disabled, or the app is absent, stop this path and return to the upstream installation/recovery documentation. Refused TCP22 can mean SSH is disabled or unavailable; it is not proof root has been removed.

## Developer Mode for a confirmed unrooted TV

**This is LG's app-development/sideloading path. It does not give this app the root access needed to change service country.** Skip it when authorized root SSH already works, and do not use it on a potentially rooted TV to diagnose missing Homebrew.

For a confirmed unrooted TV, follow [LG's Developer Mode guide](https://webostv.developer.lge.com/develop/getting-started/developer-mode-app):

1. Create or sign in to an LG Developer account.
2. On the TV, search LG Apps/Content Store for **Developer Mode** and install it.
3. Open it and sign in. Turn **Dev Mode Status** on; the TV restarts.
4. Reopen it, check that status is on, and enable **Key Server** when setting up a development connection.
5. In LG's development tools, use the TV IP, port **9922**, user **prisoner**, and the displayed passphrase to obtain the development key. A GUI alternative is [webOS Dev Manager](https://github.com/webosbrew/dev-manager-desktop).

The development key/passphrase is separate from a root SSH login. Developer Mode can expire and remove development-installed apps; follow the [session-renewal guide](https://www.webosbrew.org/devmode/#important-notes). Homebrew Channel installed through limited app access does not itself establish root. Country changes remain blocked without authorized root and this app's exact supported model/version.

## First connection: read-only

1. In the Mac app, choose **Discover TVs** or enter the TV's IP. Use its actual root SSH port, usually **22**. Developer Mode port 9922 is not a substitute.
2. Select an existing root SSH private key or enter its configured root password. If you enable legacy RSA mode, an existing readable, unencrypted root private-key file is required instead; see [legacy compatibility](#legacy-rsa-compatibility). Leave **Generate & register app SSH key** unused during this test.
3. Click **Connect & inspect**. The **Verify SSH server identity** window shows a SHA256 host fingerprint. Compare it with an independently trusted record from a previous root SSH setup or its administrator. A developer SSH server can have a different key; compare the same root endpoint. Cancel if you cannot verify it.
4. Approve a matching fingerprint. Inspection reads the TV identity, UID, Configd group, service country and SDX country/server. It sends no country setter or key-registration command.
5. Review the result and stop. `Root: True` and the supported model/version are required for later writes. Missing or unknown identity values cannot pass the change gate.

The host fingerprint identifies the SSH **server**; your private key authenticates **you**. The app pins the approved server fingerprint for the current session. Reconnects reject a changed key. Pairing a SlopBro/webOS control session is a third, separate approval; **Connect & inspect does not ask for TV control pairing**.

## Legacy RSA compatibility

Leave **Legacy RSA authentication** off for the normal connection. The default backend uses Paramiko 5 with RSA SHA2 authentication. If an old TV requires legacy RSA, explicitly enable the option for that TV and select an existing, readable, **unencrypted root private-key file**. Password-only access and interactive passphrase entry for encrypted keys are not supported in this mode.

Legacy mode uses macOS's built-in `/usr/bin/ssh` and `/usr/bin/ssh-keyscan`; no developer environment is needed. It verifies the server against the approved fingerprint and keeps strict host-key checking. The existing private key is used in place, not copied. Temporary host-key data is cleaned up afterward. The option does not alter global SSH settings or weaken the default Paramiko configuration. Legacy-mode behavior remains unverified on a physical TV.

## Optional app key, after a successful inspection

Use **Generate & register app SSH key** only when you deliberately want to add a key to a working, supported root connection. Check which authorized-key location your server actually uses. The app offers `/var/luna/preferences/webosbrew_authorized_keys` and `/home/root/.ssh/authorized_keys`; an offered path is not proof it is correct for your installation. It registers the public key and verifies a fresh root login before dropping the bootstrap password. The private key remains unencrypted on this Mac with file permissions 0600. This is a TV modification, not part of read-only inspection.

## Connection problems

| What happens | What to check |
|---|---|
| No TV is discovered | TV power, same network, macOS local-network permission and network isolation. Try the TV's current IP manually. |
| Connection refused | IP/port and Homebrew SSH status. No SSH handshake occurred; do not infer missing Homebrew or lost root. |
| Connection times out | Network reachability, current IP, routing and SSH availability. |
| Authentication fails | Existing root credentials and the actual server key location. [Legacy RSA mode](#legacy-rsa-compatibility) requires a readable, unencrypted private-key file and does not support password-only access. |
| Fingerprint differs | Cancel; verify the root endpoint and explain the change before accepting another key. |
| Control ports respond but SSH does not | These are separate services. A webOS pairing connection does not grant root SSH. |
| Device is unsupported or identity fields are unknown | Keep the test read-only. This preview does not enable country changes for other model/version combinations. |

## What has actually been tested

Real LAN discovery and public UPnP identification of **65SK9000PUA** succeeded. Root SSH was refused, so no authenticated inspection, key registration, app-driven country change, restoration or reboot-persistence check was completed on that TV. Simulator screenshots use sample data. Earlier owner-reported API successes are separate evidence, not an end-to-end hardware test of this app. See [validation status](validation.md) and [recovery](recovery.md).

Current runtime/dependency records are the release's `build-environment-arm64.txt` and `build-environment-x86_64.txt` assets and [Actions logs](https://github.com/josephnoh/lg-webos-region-changer/actions). Files named `docs/archive/build-environment-0.1.0-*.txt` describe historical 0.1.0 builds only.
