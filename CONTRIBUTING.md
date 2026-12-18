# Contribute an extension

Copy one of the shell, Python or Ruby examples under extensions as a template. Submit a pull request for manual source review. Explain file modifications, dependencies, network access and test steps. Never include credentials. Only submit code you can share under the MIT license.

Use `extensions/Name.plupoextension/` with exactly manifest.json and an executable entrypoint. Use a unique lowercase reverse-domain id. Follow the [API guide](docs/extensions.md). The [JSON Schema](schema/manifest.json) provides editor completion. All metadata fields shown in the examples are required for distribution.

Update the package in place and increment the MAJOR.MINOR.PATCH version in `manifest.json`. Keep your id and folder name. Install `jsonschema==4.25.1` in a virtual environment and run `python3 scripts/catalog.py` from the repository root. CI validates submissions without executing their entrypoints. Only the default branch publishes. Pages hosts only the current ZIP for each extension. Retrieve previous sources from Git history.
