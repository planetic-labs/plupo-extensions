# Plupo Extensions

Open-source actions for the [Plupo](https://github.com/planetic-labs/plupo) shelf on macOS. See the [extension guide](docs/extensions.md) and [manifest schema](schema/manifest.json).

Open **Preferences → Extensions → Browse** in Plupo, choose an extension, review the author and confirm installation. Enable it under Installed. For manual installation, select a complete .plupoextension directory with **Install Extension…**. Review the script before enabling it. Extensions run outside the app sandbox and can change original files.

| Action | Runtime |
| --- | --- |
| [Copy File Names](extensions/CopyNames.plupoextension) | macOS shell and JavaScript for Automation |
| [Create Path List](extensions/Paths.plupoextension) | macOS shell and JavaScript for Automation |
| [File Names](extensions/Names.plupoextension) | Python 3 |
| [File Count](extensions/Count.plupoextension) | Ruby |
| [SHA-256 Checksums](extensions/Checksums.plupoextension) | Python 3 |

The [catalog](https://planetic-labs.github.io/plupo-extensions/catalog.json) is generated from manifests. Verify the exact downloaded bytes using the [signature](https://planetic-labs.github.io/plupo-extensions/catalog.sig) and a trusted copy of public.pem with OpenSSL 3 or later.

```sh
openssl pkeyutl -verify -pubin -inkey public.pem -rawin -in catalog.json -sigfile catalog.sig
```

Check each archive against its signed SHA-256 before extraction. See [Contributing](CONTRIBUTING.md) to submit an action. MIT licensed.
