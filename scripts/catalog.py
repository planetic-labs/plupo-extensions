"""Build deterministic, versioned packages without executing submitted scripts."""
import hashlib
import json
import math
import re
import zipfile
from urllib.parse import urlsplit
from jsonschema import Draft202012Validator
from pathlib import Path

BASE = "https://planetic-labs.github.io/plupo-extensions/"


def require(condition, path):
    if not condition:
        raise ValueError(f"Invalid extension or duplicate identity: {path}")


SCHEMA = Path(__file__).resolve().parents[1] / "schema" / "manifest.json"
schema = json.loads(SCHEMA.read_text())
Draft202012Validator.check_schema(schema)
validator = Draft202012Validator(schema)


def validate_manifest(m, path):
    error = next(validator.iter_errors(m), None)
    if error:
        raise ValueError(f"{path} {error.json_path}: {error.message}")
    for key in ("homepage", "repository"):
        if key in m:
            url = urlsplit(m[key])
            require(url.hostname and url.username is None, path)
    actions = {action["id"]: action for action in m.get("actions", [])}
    require(len(actions) == len(m.get("actions", [])), path)
    for command in [m, *actions.values()]:
        selection = {**m["input"], **command.get("input", {})}
        output = command.get("output", {})
        if not output.get("types", m["output"]["types"]):
            require(output.get("destination", "discard") == "discard", path)
        require(selection.get("minItems", 1) <= selection.get("maxItems", 100), path)
        validate_fields(command.get("parameters", []), path)
    validate_fields(m.get("settings", []), path)
    translations = m.get("localizations", {})
    require(len({tag.lower() for tag in translations}) == len(translations), path)
    for translation in translations.values():
        validate_labels(m, translation, "settings", path)
        validate_labels(m, translation, "parameters", path)
        for key, action in translation.get("actions", {}).items():
            require(key in actions, path)
            validate_labels(actions[key], action, "parameters", path)


def validate_labels(spec, translation, section, path):
    by_key = {field["key"]: field for field in spec.get(section, [])}
    for key, labels in translation.get(section, {}).items():
        require(key in by_key, path)
        field = by_key[key]
        if "placeholder" in labels:
            require(field["type"] in ("string", "password", "number", "multiline"), path)
        if "options" in labels:
            require(field["type"] == "select" and set(labels["options"]) <= set(field["options"]), path)


def validate_fields(fields, path):
    require(len({field["key"] for field in fields}) == len(fields), path)
    for field in fields:
        if field["type"] == "number":
            for key in ("min", "max", "default"):
                value = field.get(key, 0)
                require(abs(value) <= 1.7976931348623157e308 and math.isfinite(value), path)
            low, high = field.get("min", -math.inf), field.get("max", math.inf)
            require(low <= field.get("default", low) <= high, path)
        if field["type"] == "select" and "default" in field:
            require(field["default"] in field["options"], path)


def generate(root=Path("extensions"), out=Path("site")):
    out.mkdir(exist_ok=True)
    (out / "schema").mkdir(exist_ok=True)
    for name in ("manifest.json", "request.json", "response.json"):
        content = SCHEMA.with_name(name).read_bytes()
        Draft202012Validator.check_schema(json.loads(content))
        (out / "schema" / name).write_bytes(content)
    records = {}
    for path in sorted(root.rglob("*")):
        require(not path.is_symlink(), path)
    for folder in sorted(root.iterdir()):
        require(re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*\.plupoextension", folder.name), folder)
        manifest = folder / "manifest.json"
        require(manifest.stat().st_size <= 65536, manifest)
        m = json.loads(manifest.read_text())
        validate_manifest(m, manifest)
        for key in ("id", "name", "description", "author", "icon", "version"):
            require(isinstance(m.get(key), str) and 0 < len(m[key].strip()) <= 256, manifest)
        ident, version, entry = m["id"], m["version"], m["execution"]["entrypoint"]
        require(ident.isascii() and ident == ident.lower() and ident not in records, manifest)
        script = folder / entry
        require(set(folder.iterdir()) == {manifest, script} and script.stat().st_mode & 0o111
                and script.stat().st_size <= 1048576 and script.read_bytes().startswith(b"#!"), script)
        archive = out / f"{ident}-{version}.zip"
        with zipfile.ZipFile(archive, "w") as z:
            for file, mode in [(manifest, 0o644), (script, 0o755)]:
                info = zipfile.ZipInfo(folder.name + "/" + file.name)
                info.create_system = 3
                info.external_attr = (0o100000 | mode) << 16
                z.writestr(info, file.read_bytes())
        record = {key: m[key] for key in ("id", "name", "version", "author", "description", "icon")}
        record.update(entrypoint=entry, downloadURL=BASE + archive.name,
                      sha256=hashlib.sha256(archive.read_bytes()).hexdigest())
        for key in ("localizations", "homepage", "repository", "license"):
            if key in m:
                record[key] = m[key]
        if "requires" in m:
            record["minimumAppVersion"] = m["requires"]["plupo"]
        records[ident] = record
    require(records, root)
    data = {"catalogVersion": 2, "extensions": list(records.values())}
    encoded = json.dumps(data, indent=2, sort_keys=True).encode()
    require(len(encoded) <= 1048576, root)
    (out / "catalog.json").write_bytes(encoded)
    # A local rebuild can reuse the output directory from a previous version.
    current = {item["downloadURL"].split("/")[-1] for item in records.values()}
    for archive in out.glob("*.zip"):
        if archive.name not in current and re.fullmatch(r"[a-z0-9.-]+-\d+\.\d+\.\d+\.zip", archive.name):
            archive.unlink()


if __name__ == "__main__":
    generate()
