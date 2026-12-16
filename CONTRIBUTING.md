# Contribute an extension

Copy one of the shell, Python or Ruby examples under extensions as a template. Submit a pull request for manual source review. Explain file modifications, dependencies, network access and test steps. Never include credentials. Only submit code you can share under the MIT license.

Use extensions/Name/1.0.0/Name.plupoextension/ with exactly manifest.json and an executable entrypoint. Use a unique lowercase reverse-domain id. Follow the [API v1 guide](docs/extensions.md). All metadata fields shown in the examples are required for distribution.

Add a new MAJOR.MINOR.PATCH directory for each update, retaining earlier versions unchanged. Keep your id and folder name. Run `python3 scripts/catalog.py` from the repository root. CI validates submissions without executing their entrypoints. Only the default branch publishes. The highest numeric version appears in Browse and previous archives remain available.
