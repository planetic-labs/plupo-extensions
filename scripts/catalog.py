"""Build deterministic, versioned packages without executing submitted scripts."""
import hashlib
import json
import re
import zipfile
from pathlib import Path

BASE = "https://planetic-labs.github.io/plupo-extensions/"


def require(condition, path):
    if not condition:
        raise ValueError(f"Invalid extension or duplicate identity: {path}")


def generate(root=Path("extensions"), out=Path("site")):
    out.mkdir(exist_ok=True)
    records = {}
    for path in sorted(root.rglob("*")):
        require(not path.is_symlink(), path)
    for folder in sorted(root.iterdir()):
        require(re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*\.plupoextension", folder.name), folder)
        manifest = folder / "manifest.json"
        require(manifest.stat().st_size <= 65536, manifest)
        m = json.loads(manifest.read_text())
        for key in ("id", "name", "description", "author", "icon", "entrypoint", "version"):
            require(isinstance(m[key], str) and 0 < len(m[key].strip()) <= 256, manifest)
        ident, version, entry = m["id"], m["version"], m["entrypoint"]
        require(re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+", ident), manifest)
        require(re.fullmatch(r"(?:0|[1-9]\d{0,7})(?:\.(?:0|[1-9]\d{0,7})){2}", version), manifest)
        if "minimumAppVersion" in m:
            minimum = m["minimumAppVersion"]
            require(isinstance(minimum, str) and re.fullmatch(
                r"(?:0|[1-9][0-9]{0,7})(?:[.](?:0|[1-9][0-9]{0,7})){2}", minimum), manifest)
        require(ident not in records, manifest)
        require(type(m["apiVersion"]) is int and m["apiVersion"] == 1, manifest)
        require(isinstance(m["accepts"], list) and m["accepts"] and
                set(m["accepts"]) <= {"file","folder","image","pdf","text","link"}, manifest)
        require(m["output"] in ("text","files","items","none"), manifest)
        require(re.fullmatch(r"[a-zA-Z0-9_-][a-zA-Z0-9_.-]*\.(sh|bash|zsh|py|rb)", entry), manifest)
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
        record = dict(m, downloadURL=BASE + archive.name,
                      sha256=hashlib.sha256(archive.read_bytes()).hexdigest())
        records[ident] = record
    require(records, root)
    data = {"catalogVersion": 1, "extensions": list(records.values())}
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
