# Security and supported scope

This is experimental software for a TV you own or are authorized to administer. Only the exact model/webOS/firmware combination documented in the README can perform country changes. That API sequence has owner-provided command evidence; the application's real-TV authenticated inspection, country change and restoration are not yet validated.

The app does not install Developer Mode/Homebrew Channel, run a root exploit, enable SSH, or bypass authentication. Setup guidance opens upstream documentation only on an explicit click. Do not install LG Developer Mode on an already/potentially rooted TV; check the upstream instructions first.

Start with read-only inspection. Explicit confirmation is required for country changes, restoration, or public-key registration. Compare the server fingerprint with a trusted existing connection. The legacy RSA option is opt-in and limited to the selected connection.

Private keys and backups belong in the local application-data directory, never in an issue, commit, screenshot, or pull request. The source archive uses an allowlist; exported diagnostics use an allowlist. Do not attach raw SDX headers because they may contain identifiers or authentication material.

Report suspected security problems using GitHub private vulnerability reporting when available. If it is unavailable, open an issue asking for a private reporting channel without including exploit details, keys, tokens, private IPs or device identifiers.

Public preview installers are ad-hoc signed and not Apple-notarized. Verify the release SHA256 checksum and source before running. Physical Intel validation, packaged LAN-permission behavior, reboot persistence and recovery remain release limitations.
