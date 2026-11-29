"""Ensamblado de desarrollo de los componentes oficiales verificados."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import stat
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]

def safe_path(name):
    if not name or "\\" in name or ":" in name:
        raise ValueError(f"Ruta inválida: {name!r}")
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or not path.parts:
        raise ValueError(f"Ruta insegura: {name!r}")
    return Path(*path.parts)

def write_file(root, name, data, seen):
    path = safe_path(name)
    key = path.as_posix().casefold()
    dest = root / path
    if key in seen:
        if seen[key] != path or dest.read_bytes() != data:
            raise ValueError(f"Conflicto entre componentes: {name}")
        return
    if dest.exists():
        raise ValueError(f"Ruta ocupada: {name}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    seen[key] = path

def verify(data, expected):
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("SHA-256 incorrecto")

def install(root, asset, data, seen):
    verify(data, asset["sha256"])
    if asset["format"] == "zip":
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            for item in archive.infolist():
                safe_path(item.filename)
                if stat.S_ISLNK(item.external_attr >> 16):
                    raise ValueError("Enlace simbólico no permitido")
                if not item.is_dir():
                    write_file(root, item.filename, archive.read(item), seen)
    elif asset["format"] == "file":
        write_file(root, asset["destination"], data, seen)
    else:
        raise ValueError("Formato no admitido")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--profile", choices=("base", "homebrew"), default="base")
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists():
        parser.error("El directorio de salida debe ser nuevo")
    manifest = json.loads((ROOT / "stable/components.json").read_text(encoding="utf-8"))
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as work:
        stage = Path(work) / "sd"
        stage.mkdir()
        seen = {}
        assets = manifest["assets"] + (manifest["homebrew_assets"] if args.profile == "homebrew" else [])
        for asset in assets:
            print(f"Verificando {asset['id']}...", flush=True)
            with urllib.request.urlopen(asset["url"], timeout=90) as response:
                data = response.read(64 * 1024 * 1024 + 1)
            if len(data) > 64 * 1024 * 1024:
                raise ValueError("Descarga excede el límite")
            install(stage, asset, data, seen)
        for name in ("atmosphere/package3", "hbmenu.nro", "bootloader/sys/nyx.bin",
                     "bootloader/payloads/fusee.bin", "payload.bin"):
            if not (stage / name).is_file():
                raise ValueError(f"Falta un archivo base: {name}")
        if output.exists():
            raise FileExistsError(output)
        stage.rename(output)
    print(f"Perfil {args.profile} verificado: {output}")

if __name__ == "__main__":
    main()
