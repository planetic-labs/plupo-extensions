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
    latest = {}
    owners = {}
    for path in sorted(root.rglob("*")):
        require(not path.is_symlink(), path)
    for project in sorted(root.iterdir()):
        require(re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", project.name), project)
        package_id = None
        for release in sorted(project.iterdir()):
            folder = release / (project.name + ".plupoextension")
            require(list(release.iterdir()) == [folder], release)
            manifest = folder / "manifest.json"
            require(manifest.stat().st_size <= 65536, manifest)
            m = json.loads(manifest.read_text())
            for key in ("id", "name", "description", "author", "icon", "entrypoint", "version"):
                require(isinstance(m[key], str) and 0 < len(m[key].strip()) <= 256, manifest)
            ident, version, entry = m["id"], m["version"], m["entrypoint"]
            require(re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+", ident), manifest)
            require(re.fullmatch(r"(?:0|[1-9]\d{0,7})(?:\.(?:0|[1-9]\d{0,7})){2}", version) and version == release.name, release)
            require(package_id in (None, ident) and owners.setdefault(ident, project) == project, manifest)
            package_id = ident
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
            parts = tuple(map(int, version.split(".")))
            if ident not in latest or parts > latest[ident][0]:
                latest[ident] = (parts, record)
        require(package_id, project)
    require(latest, root)
    data = {"catalogVersion": 1, "extensions": [item for _, item in latest.values()]}
    encoded = json.dumps(data, indent=2, sort_keys=True).encode()
    require(len(encoded) <= 1048576, root)
    (out / "catalog.json").write_bytes(encoded)


if __name__ == "__main__":
    generate()
