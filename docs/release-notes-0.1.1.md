# 0.1.1 Experimental Preview

Standalone service-country GUI for Apple Silicon and Intel on **macOS 15 or later**. 한국어가 기본 안내 언어이며 [English README](https://github.com/josephnoh/lg-webos-region-changer/blob/main/README_EN.md)도 제공합니다.

Read the installation guide before connecting: Developer Mode and Homebrew Channel are conditional setup paths, and neither app alone establishes the root SSH required for country changes. Do not reinstall Developer Mode on an already/potentially rooted TV.

This preview adds Korean/English first-use and installation guidance, existing-root recovery guidance, explicit upstream documentation links, and public-source/build documentation. It does not automatically install either TV app, run a rooting tool, enable SSH, or reboot the TV.

Download the `arm64.dmg` for Apple Silicon or `x86_64.dmg` for Intel. `.app.zip` is an alternative containing the same standalone app. No Python or development environment is required for users. Verify `SHA256SUMS.txt`. These previews are ad-hoc signed and **not Apple notarized**; macOS may require a source-review and Privacy & Security approval before opening.

Known limitations:

- Country writes are gated to 65SK9000PUA / webOS 4.4.3 / firmware 05.50.70 and KR/KOR. The owner reported the command sequence successful; this application's physical-TV authenticated inspection/change/restore remain unverified.
- Real-TV discovery and public model identification succeeded, but SSH refused the connection. No TV settings were changed in that test.
- Backups restore effective service-country values, not the whole firmware or exact Configd override provenance.
- Reconnect assumes the same IP and pinned server key. Cold-boot persistence and physical restore need separate tests.
- Windows has automated core tests only; no Windows application is offered in this release.
- The local 0.1.0 binaries used an obsolete runtime and are not distributed publicly. Public 0.1.1 macOS previews are built with maintained Python 3.13 on GitHub-hosted runners.

Independently authored source, documentation and images are dedicated under CC0 1.0 to the extent of the distributor's rights; third-party rights remain unchanged. Use is at the user's own risk, with no warranty or liability to the greatest extent permitted by law. See DISCLAIMER.md; mandatory liabilities are not excluded. Bundled dependency licenses and notices are inside the app. Root tools and LG firmware are not bundled. See THIRD_PARTY_NOTICES.md and SECURITY.md.
