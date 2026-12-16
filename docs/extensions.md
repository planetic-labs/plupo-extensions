# Plupo Extensions API v1 (preview)

An extension is a local folder named `Example.plupoextension`. Start with a copy of
[Paths (shell)](../extensions/Paths/1.0.0/Paths.plupoextension),
[Names (Python 3)](../extensions/Names/1.0.0/Names.plupoextension) or
[Count (Ruby)](../extensions/Count/1.0.0/Count.plupoextension).
Use a unique ID and folder name. The examples require the interpreter in the script's first line.
Plupo does not download runtimes or load your shell profile. Check the interpreter path on the target Mac.

## Install and test

1. Review the script. It runs outside Plupo's sandbox and may modify originals. Only run code you trust.
2. Keep the script executable (for example, `chmod +x main.py`). Put it beside `manifest.json`.
3. In **Preferences → Extensions**, use **Install Extension…** and select the whole folder. If macOS prevents copying, use **Open Scripts Folder…** and copy it there in Finder.
4. Enable the package. Right-click a matching selection and choose **Extensions**. Use the gear to narrow the filter or discard results.

To test from the project root without installing, run

```sh
printf '%s' '{"apiVersion":1,"items":[{"type":"file","path":"/tmp/hello world.txt"}]}' |
  extensions/Names/1.0.0/Names.plupoextension/main.py
```

Expect a text result containing `hello world.txt`. A script with spaces or quotes in input paths must handle them as data. Use a JSON parser.

## Manifest

```json
{
  "apiVersion": 1,
  "id": "org.example.names",
  "name": "File Names",
  "version": "1.0.0",
  "author": "Example",
  "description": "List the selected names.",
  "icon": "doc",
  "entrypoint": "main.py",
  "accepts": ["file", "folder"],
  "output": "text"
}
```

- **author**, **description** and **icon** (an SF Symbol name) are optional. All other fields are required. The UTF-8 manifest must fit in 64 KiB.
- **id** is a stable reverse-domain identifier. Use letters, digits and hyphens in dot-separated components. Settings follow the ID. Duplicate packages sharing an ID are hidden until the conflict is resolved.
- **entrypoint** names one executable script at the package root with a shebang and a .sh, .bash, .zsh, .py or .rb suffix. Use plain ASCII letters, numbers, underscores, dots or hyphens. No symbolic links for the package, manifest or script. Resolve resources relative to the script, not the working directory.
- **accepts** contains one or more of `file`, `folder`, `text`, `link`, `image`, `pdf`. Every card must match at least one choice. `file` accepts all non-directory file cards. `pdf` and `image` also match by file type. A PDF or image on disk is still sent as a file. `text` means a text card.
- **output** is `none`, `text`, `files` or `items` (mixed text and files). This is a result contract, not a permission boundary.

## One invocation

Read one UTF-8 JSON object from standard input until EOF. No path arguments are supplied.

```json
{"apiVersion":1,"items":[{"type":"file","path":"/tmp/hello world.txt"}]}
```

Each item has an absolute **path**. Files and folders refer to originals. Text, links and images are temporary exports (UTF-8 text, .webloc or text, and image bytes respectively). Do not rely on temporary paths remaining available after the invocation.

Write exactly one UTF-8 JSON object to stdout and exit with code zero. Send no logs to stdout.

```json
{"status":"success","items":[{"type":"text","text":"hello world.txt"}]}
```

Use an empty array for no results. A file result is `{"type":"file","path":"/absolute/path/to/result.pdf"}`. Return existing regular files readable by Plupo. A path alone does not grant sandbox access. Invalid results reject the entire batch. Text must be nonempty. Returned cards follow normal shelf retention preferences.

To report an expected error, return this instead and exit zero. A nonzero exit reports an execution failure.

```json
{"status":"error","message":"Choose a readable PDF."}
```

Each direction is limited to 100 items and 1 MiB of JSON. Plupo stops waiting after 30 seconds. This does not guarantee termination or undo file changes. There is no progress stream.

## Compatibility

API version 1 is independent of the app and extension versions. Ignore unknown optional fields on both sides. A required field, removal, rename, incompatible type or meaning change requires a new API version. Unknown API versions are rejected.

Only API v1 packages can be installed. To migrate a standalone script, add a manifest and adapt the script to read JSON from stdin and write a JSON reply instead of reading path arguments. Standalone Automator workflows are not supported as extensions.
