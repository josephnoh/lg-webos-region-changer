# Third-party components

Independently authored application code, documentation and images: CC0 1.0, to the extent the distributor holds those rights. Third-party material remains under its original licenses; the CC0 dedication does not waive another party's rights. LG and webOS are their respective owners' trademarks. This project is independent of LG Electronics.

The app uses dynamically linked PySide6 / Qt (LGPL-3.0 and component-specific licenses), shiboken6 (LGPL), Paramiko (LGPL-2.1), cryptography (Apache-2.0 OR BSD-3-Clause), bcrypt (Apache-2.0), PyNaCl (Apache-2.0), CFFI, pycparser, Python, and their dependencies. The build records the installed runtime requirement closure, versions and available license metadata in `licenses/inventory.json`; this is not a complete inventory of native code in the final executable. License identifiers can change between dependency versions: use the matching collected texts rather than assuming CFFI or pycparser use a particular license.

The collector copies license/notice files present in installed distributions, matching CPython license files and its complete History and License documentation, and the repository's unmodified Qt/PySide6 license and attribution texts. On macOS these are placed in `Contents/Resources/licenses`; the Windows bundle includes a `licenses` data directory. PyInstaller's installed `COPYING.txt`, including its bootloader distribution exception and license text, is included under `licenses/PyInstaller`. See [PyInstaller licensing](https://pyinstaller.org/en/stable/license.html).

For LGPL components, users may replace the dynamically linked libraries in a copy of the app and re-sign that copy for local use. Reverse engineering for debugging modifications to LGPL libraries is permitted. No technical restriction is added by this project. Matching upstream source: https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.10.1-src/ and https://download.qt.io/official_releases/qt/6.10/6.10.1/submodules/ . Qt sources and build instructions are provided upstream; this distribution modifies no Qt/PySide6 library. Review component notices before a public release.

## Native notices and source provenance

Python's `ssl` module and cryptography can use different OpenSSL builds. The collector reads both actual backend versions and includes matching upstream OpenSSL `LICENSE.txt` and `AUTHORS.md` texts. It also includes PyNaCl's installed libsodium notice, the matching Rust crate notices for cryptography and bcrypt, and Rust standard-library license/copyright texts from the build revisions recorded in their native extensions. Apple system libraries are not redistributed.

The notice-only `licenses/Rust` directory contains registry dependency attributions from checksum-verified crates.io archives and matching upstream Cargo lockfiles. It includes a superset of build-time and other-platform dependencies; WASI-only code is not part of the macOS/Windows app. No crate implementation code is included. `SOURCES.json` files record exact versions or source revisions, authoritative URLs and checksums. PySide6/shiboken6 supplemental license texts address wheel distributions which omit standalone notice files.

For an interpreter/OpenSSL/Rust-standard-library version not already cached, the collector retrieves only the matching upstream notice documents over HTTPS. Missing required texts, unmatched Rust dependency versions, or unavailable source revisions stop collection. `licenses/REVIEW_REQUIRED.json` records the collected native component versions and the remaining final-artifact scope check. Match the final bundle to that record and confirm LGPL libraries remain replaceable; the notice inventory is not a complete native-code SBOM or a legal certification.

## External tools (not redistributed or executed)

- [Homebrew Channel](https://github.com/webosbrew/webos-homebrew-channel): MIT; existing SSH service interoperability only.
- [webOS Dev Manager](https://github.com/webosbrew/dev-manager-desktop): Apache-2.0; reference only.
- [RootMyTV](https://github.com/RootMyTV/RootMyTV.github.io): upstream license governs any separate use; not included.
- [SlopBro](https://github.com/throwaway96/slopbro): AGPL-3.0; not included, copied, downloaded, served, or automatically executed.

Firmware-specific root exploit execution is intentionally unavailable until compatibility and integration licensing are reviewed. No LG firmware binaries, private keys, device dumps, or original conversation exports are distributed.
