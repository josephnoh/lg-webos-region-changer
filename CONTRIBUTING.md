# Contributing

Please read the README, installation guide and SECURITY.md first. Keep first-time tests read-only. Do not submit device dumps, raw conversation exports, SSH keys, pairing tokens, personal IPs, MAC addresses or serial numbers.

Changes must preserve the exact compatibility gate and confirmation flow. No hardware Area/Tool Option, Kernel, RootFS, EEPROM or NVRAM direct writes. Unsupported firmware must fail closed. Label simulator evidence separately from physical-TV evidence. Do not add automatic rooting or installation without an upstream license review, a complete mutation review and model/firmware evidence.

Use a maintained Python version (CI uses 3.13):

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
scripts/run_demo.sh
```

GUI smoke scripts under `scripts/` use the in-memory simulator and must not contact a real TV. Build previews manually through GitHub Actions or `scripts/build_macos.sh`. Keep binaries out of Git history; attach verified previews to Releases. Root tool source and LG firmware are not bundled.

For a new compatibility entry, provide sanitized model/version, exact getter/setter response shapes, before/after country and SDX evidence, and physical read-only testing first. Do not generalize a successful command on one model to every webOS TV.

Independently authored contributions should be provided under CC0-1.0. Submit only material you have authority to dedicate; identify third-party material separately and preserve its original license/notice. This project does not claim third-party rights. See LICENSE and DISCLAIMER.md.
