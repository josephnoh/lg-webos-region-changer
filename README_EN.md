# LG webOS Region Changer

I put this macOS app together while changing the service country on my imported LG TV. I wanted to reuse the steps through a GUI instead of entering the same terminal commands each time. The app uses Configd and SDX with an existing, authorized root SSH connection. [한국어](README.md)

I verified the Configd/SDX commands on my **65SK9000PUA / webOS 4.4.3 / firmware 05.50.70**, including KR/KOR settings and `KR.lgtvsdp.com`. That command result is separate from testing the GUI app.

**Version 0.1.1 is an experimental preview.** Real-TV discovery and public model identification succeeded, but root SSH refused the connection. I have **not completed authenticated inspection, a country change, restoration or reboot-persistence validation with this app on physical hardware**. The change gate is restricted to that exact model/version and South Korea (KR/KOR). Upstream root support does not expand the app's country-change support.

[Download the preview](https://github.com/josephnoh/lg-webos-region-changer/releases/tag/v0.1.1) · [Installation and TV preparation](docs/installation.md) · [Validation status](docs/validation.md) · [Recovery](docs/recovery.md)

![English interface in simulator mode; sample TV data](screenshots/simulator-en.png)

## Rights waiver and user responsibility

For independently authored code, documentation and images in this repository, the distributor dedicates any copyright and related rights they hold under **CC0 1.0 to the greatest extent permitted by law**. LG/webOS trademarks and firmware, external projects and third-party libraries remain subject to their respective owners' rights and original licenses/notices. This is not an official or endorsed LG or upstream-project product.

The software and instructions are provided **as-is, without warranties**. Users decide whether to download, install, root, connect through SSH, change country or restore settings; users are responsible for checking compatibility and authorization, making backups and assuming the risks and consequences of their use. To the greatest extent permitted by law, distributors, authors and contributors disclaim liability for device damage or loss of use, data/settings loss, security problems, warranty/account/service restrictions and other direct or indirect loss.

Mandatory rights and liabilities that cannot legally be excluded still apply. This notice is not a guarantee of complete immunity in every jurisdiction and does not add copyright-use restrictions to CC0. [CC0 legal text](LICENSE) · [Full disclaimer](DISCLAIMER.md) · [Third-party licenses](THIRD_PARTY_NOTICES.md)

## Before you connect

You need macOS 15 or later, a powered-on TV on the same private IPv4 network, and root SSH credentials you are authorized to use. **Homebrew Channel and LG Developer Mode are separate setup paths. You do not need to install both.**

| Your TV's current state | What to do |
|---|---|
| An existing root SSH connection works | Skip Homebrew installation and use that connection. |
| Homebrew Channel is installed | Check its root and SSH status. See the [Homebrew SSH steps](docs/installation.md#homebrew-channel-and-root-ssh). |
| Root status is unknown, or the TV was rooted before | **Do not install LG Developer Mode as a troubleshooting step.** Missing apps or refused SSH do not prove root is absent. Follow the [status check](docs/installation.md#choose-the-right-setup-path). |
| Confirmed not rooted; you want ordinary app development or sideloading | LG Developer Mode can provide limited `prisoner` access. It is **insufficient for this app's country changes**. See the [Developer Mode procedure](docs/installation.md#developer-mode-for-a-confirmed-unrooted-tv). |
| Confirmed not rooted; you want country changes | Check the exact model and firmware with the upstream compatibility checker, then review a compatible root method separately. See the [root preparation guide](docs/installation.md#root-and-homebrew-preparation). |

Rooting, Homebrew installation, SSH activation and key registration change the TV. This app's **Homebrew help** displays guidance and opens upstream documentation only when clicked; it does not perform those setup operations. RootMyTV, SlopBro and other root tools are not bundled or automatically executed. Upstream tools warn against installing LG Developer Mode while rooted. [Upstream warning](https://github.com/throwaway96/dejavuln-autoroot#instructions)

## Install and inspect

1. Open the [v0.1.1 release](https://github.com/josephnoh/lg-webos-region-changer/releases/tag/v0.1.1). Choose the `arm64.dmg` for Apple Silicon or `x86_64.dmg` for Intel. APP ZIP alternatives and `SHA256SUMS.txt` are provided with the release.
2. Open the DMG and drag **LG webOS Region Changer** into Applications. The app includes its runtime; you do not need Python, Node or a command-line toolkit.
3. These preview apps are ad-hoc signed and **not Apple-notarized**. After checking the publisher and download, macOS may require **System Settings → Privacy & Security → Open Anyway**. If asked for local-network access, allow it to discover your TV.
4. Follow [TV preparation](docs/installation.md), then choose **Discover TVs**, or enter the IP shown in the TV's network settings. Guest Wi-Fi or network isolation can prevent discovery and connections.
5. Supply your existing root SSH key or password, usually on port **22**. Click **Connect & inspect**, compare the SHA256 server fingerprint with a trusted existing SSH connection, and approve only a match.
6. Review model, webOS, firmware, root, country and SDX server. **Stop here for the first physical-TV test.** Inspection does not change TV settings or register keys. A TV already set to KR does not need to be changed back for testing.

The app pins the approved server key for the current app session and rejects a changed key on reconnect. An unexplained fingerprint change needs investigation. For setup screens and troubleshooting, see the [full installation guide](docs/installation.md).

The default SSH backend uses Paramiko 5 and RSA SHA2 authentication. The optional **Legacy RSA authentication** mode uses macOS's built-in OpenSSH for the selected TV. It requires an existing, readable, **unencrypted root private-key file**; password-only and interactive encrypted-key logins are unsupported in that mode. It still checks the pinned server key, copies no private keys and cleans up temporary host-key data. It makes no global SSH or Paramiko configuration change and requires no development tools. Legacy compatibility remains **unverified on a physical TV**. See [legacy RSA details](docs/installation.md#legacy-rsa-compatibility).

## Country changes and backups

- **Inspect & back up** saves the effective country settings, model/version and a hash of the SSH fingerprint locally. This is a service-country snapshot, not a full TV or Configd database backup.
- **Change selected country** requires separate confirmation and the exact supported model/webOS/firmware with root access. Only KR is enabled. It backs up first, changes the Configd group, reads it back, changes SDX, then reconnects and requires three matching country/server reads.
- **Restore backup** reapplies the saved group and country to the same server identity and model/versions. It creates another backup first. Restoration is experimental; it cannot recreate the original presence or absence of Configd overrides.
- **Generate & register app SSH key** is optional and requires a working root connection. Confirm the server's authorized-key location first. Only the public key is registered; a fresh key login is checked before the bootstrap password is dropped.

Country changes may cause a reboot, new service terms or app-list changes. Matching reads establish the current settings; they do not prove cold-boot persistence, app availability or playback. See [recovery](docs/recovery.md) before any write.

The app does not write Area Option, Tool Option, Kernel, RootFS, EEPROM or NVRAM. It does not expose arbitrary shell input, update firmware, force a reboot or bypass authentication.

## Privacy and local files

No telemetry is included. Raw SDX headers can contain identifiers and are not exported. Anonymous diagnostics contain only allowlisted app/OS architecture, support/root flags and country fields. Do not attach credentials, TV dumps or private backups to public issues.

Keys and backups are stored under the platform application-data folder; on macOS this is `~/Library/Application Support/RegionChanger/LG webOS Region Changer/`. Simulator files use a separate `simulator` subfolder. Backups and private keys use file permissions 0600. App-generated private keys are stored **unencrypted locally** and never sent to the TV. Keep this folder private.

## Develop and build

App users can skip this section. To work on the source:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
scripts/run_demo.sh
scripts/build_macos.sh arm64
```

Public release builds use maintained CI runtimes. For an Intel development build on Apple Silicon, use Rosetta and a maintained universal Python installation. Install Rust and OpenSSL 3 development files first; current cryptography releases must be built from source for Intel macOS:

```sh
arch -x86_64 python3 -m venv .venv-intel
OPENSSL_DIR=$(brew --prefix openssl@3) OPENSSL_STATIC=1 arch -x86_64 .venv-intel/bin/python -m pip install --only-binary=:all: --no-binary=cryptography -r requirements-dev.txt
scripts/build_macos.sh x86_64
```

The OpenSSL files and Rust toolchain must target the Intel build architecture; an arm64 Homebrew OpenSSL installation is insufficient for an x86_64 link. Native Intel builds and the release CI avoid that cross-architecture setup. Standalone app users need none of these tools.

Build outputs are architecture-specific DMGs, APP ZIPs and SHA256 manifests. Install from a finalized release artifact; intermediate bundles are in `dist/<arch>/`. Rosetta checks do not replace testing on a physical Intel Mac. `SIGN_IDENTITY` can supply a Developer ID identity; notarization is not automatic. Current runtime and dependency versions are recorded in the release's `build-environment-arm64.txt` and `build-environment-x86_64.txt` assets and [Actions build logs](https://github.com/josephnoh/lg-webos-region-changer/actions). The `docs/archive/build-environment-0.1.0-*.txt` snapshots are historical records of the old 0.1.0 builds, not the current release environment.

Windows remains a future target. A manual CI workflow can build a preview ZIP; no tested Windows release is claimed. See [technical notes](docs/technical-analysis.md), [validation](docs/validation.md) and [third-party licenses](THIRD_PARTY_NOTICES.md). This is an independent project, not an LG product.
