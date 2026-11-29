"""Ensamblado de desarrollo de los componentes oficiales verificados."""
import argparse
import configparser
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import stat
import tempfile
import urllib.request
import zipfile
from stable_inventory import write_inventory
from stable_brand import build_assets, manifest as brand_manifest
from release_guard import load as load_audit, validate as validate_audit, selected_copies, selected_notices, select_assets, require_public, public_profile_plan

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
    elif asset["format"] == "zip-selected":
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            index = {}
            for item in archive.infolist():
                path = safe_path(item.filename).as_posix().casefold()
                if not item.is_dir():
                    if path in index:
                        raise ValueError("Ruta duplicada en ZIP")
                    index[path] = item
            for spec in asset["members"]:
                wanted = safe_path(spec["path"]).as_posix().casefold()
                matches = [item for path, item in index.items()
                           if path == wanted or (not spec.get("exact", False) and path.endswith("/" + wanted))]
                if len(matches) != 1:
                    raise ValueError(f"{asset['id']}: miembro ausente o ambiguo: {wanted}")
                item = matches[0]
                if stat.S_ISLNK(item.external_attr >> 16) or item.file_size > 64 * 1024 * 1024:
                    raise ValueError("Miembro no permitido")
                payload = archive.read(item)
                if not payload or (spec["nro"] and payload[16:20] != b"NRO0"):
                    raise ValueError("Cabecera de miembro invalida")
                if "sha256" in spec:
                    verify(payload, spec["sha256"])
                write_file(root, spec["destination"], payload, seen)
    elif asset["format"] == "zip-member":
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            matches = []
            for item in archive.infolist():
                path = safe_path(item.filename)
                if not item.is_dir() and path.name.casefold() == asset["member"].casefold():
                    if stat.S_ISLNK(item.external_attr >> 16):
                        raise ValueError("Enlace simbolico no permitido")
                    matches.append(item)
            if len(matches) != 1:
                raise ValueError(f"{asset['id']}: se esperaba un unico {asset['member']}, encontrados {len(matches)}")
            item = matches[0]
            if item.file_size > 64 * 1024 * 1024:
                raise ValueError("Archivo seleccionado demasiado grande")
            payload = archive.read(item)
            if payload[16:20] != b"NRO0":
                raise ValueError("El archivo seleccionado no es un NRO/OVL")
            write_file(root, asset["destination"], payload, seen)
    elif asset["format"] == "file":
        if Path(asset["destination"]).suffix.casefold() in (".nro", ".ovl") and data[16:20] != b"NRO0":
            raise ValueError("Cabecera NRO/OVL invalida")
        write_file(root, asset["destination"], data, seen)
    else:
        raise ValueError("Formato no admitido")

def configure_overlays(stage, seen):
    # The loader is installed but deliberately not started automatically.
    module = stage / "atmosphere/contents/420000000007E51A"
    if not (module / "exefs.nsp").is_file():
        raise ValueError("No se encontró el módulo nx-ovlloader")
    for flag in module.rglob("boot2.flag"):
        flag.unlink()
    config = stage / "config/ultrahand/config.ini"
    settings = configparser.ConfigParser(interpolation=None)
    if config.exists():
        settings.read(config, encoding="utf-8")
    if not settings.has_section("ultrahand"):
        settings.add_section("ultrahand")
    settings["ultrahand"]["default_lang"] = "es"
    config.parent.mkdir(parents=True, exist_ok=True)
    with config.open("w", encoding="utf-8") as handle:
        settings.write(handle, space_around_delimiters=False)
    translation = (ROOT / "translations/ultrahand/es.json").read_bytes()
    json.loads(translation)
    write_file(stage, "config/ultrahand/lang/es.json", translation, seen)
    if not (stage / "switch/.overlays/ovlmenu.ovl").is_file():
        raise ValueError("Falta el menú Ultrahand")
    if list(module.rglob("boot2.flag")):
        raise ValueError("El servicio no debe iniciarse automáticamente")


def install_brand(stage, seen):
    assets = build_assets()
    expected = json.loads((ROOT / "stable/brand/manifest.json").read_text(encoding="utf-8"))
    if brand_manifest(assets) != expected:
        raise ValueError("Recursos visuales no coinciden con el manifiesto")
    for path, data in assets.items():
        write_file(stage, path, data, seen)

def configure_boot(stage, seen, branded=False):
    config = (ROOT / "stable/config/hekate_ipl.ini").read_text(encoding="utf-8")
    if branded:
        for section, name in (("CFW - emuMMC", "stable_emu"), ("CFW - sysMMC", "stable_sys"), ("OFW - Sistema original", "stable_ofw")):
            key = f"[{section}]\n"
            if config.count(key) != 1:
                raise ValueError("Seccion de arranque no encontrada")
            config = config.replace(key, key + f"icon=bootloader/res/{name}.bmp\n")
    write_file(stage, "bootloader/hekate_ipl.ini", config.encode("utf-8"), seen)


def install_localized_nyx(stage, binary, expected):
    if len(expected) != 64 or any(c not in "0123456789abcdef" for c in expected):
        raise ValueError("SHA-256 de Nyx invalido")
    data = binary.read_bytes()
    if not data or len(data) > 8 * 1024 * 1024:
        raise ValueError("Tamano de Nyx invalido")
    verify(data, expected)
    dest = stage / "bootloader/sys/nyx.bin"
    if not dest.is_file():
        raise ValueError("Falta Nyx oficial")
    dest.write_bytes(data)


def install_localized_hekate(stage, binary, expected):
    """Replace both matching official payload copies in a new staging tree."""
    if len(expected) != 64 or any(c not in "0123456789abcdef" for c in expected):
        raise ValueError("SHA-256 de Hekate invalido")
    if not 0 < binary.stat().st_size <= 126296:
        raise ValueError("Tamano de Hekate invalido")
    data = binary.read_bytes()
    verify(data, expected)
    targets = [stage / "payload.bin", stage / "bootloader/update.bin"]
    if not all(p.is_file() and not p.is_symlink() for p in targets):
        raise ValueError("Faltan las dos copias oficiales de Hekate")
    for dest in targets:
        dest.write_bytes(data)


def install_notices(stage, assets, seen):
    manifest, audit = load_audit()
    validate_audit(manifest, audit)
    ids = {a["id"] for a in assets}
    write_file(stage, "stable-notices/THIRD-PARTY-NOTICES.md",
               selected_notices(audit, ids).encode("utf-8"), seen)
    for copy in selected_copies(audit, ids):
        write_file(stage, "stable-notices/licenses/" + Path(copy).name,
                   (ROOT / copy).read_bytes(), seen)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--profile", choices=("base", "homebrew", "overlays", "extras", "tools"), default="base")
    parser.add_argument("--experimental-boot", action="store_true")
    parser.add_argument("--brand", action="store_true", help="Identidad visual experimental")
    parser.add_argument("--nyx-bin", type=Path, help="Binario experimental de Nyx generado por CI")
    parser.add_argument("--nyx-sha256", help="SHA-256 esperado, obtenido del CI de confianza")
    parser.add_argument("--hekate-bin", type=Path, help="Hekate ES experimental de CI")
    parser.add_argument("--hekate-sha256", help="SHA-256 esperado de Hekate ES")
    parser.add_argument("--local-dbi", action="store_true", help="Descarga local opcional; no implica permiso de redistribucion")
    parser.add_argument("--local-module", action="append", default=[], choices=("edizon-overlay","tinwoo","n-xplorer","tencent-switcher"),
                        help="Módulo local opcional (no redistribuir); repetir para varios")
    parser.add_argument("--public", action="store_true", help="Exigir aprobación de redistribución binaria antes de descargar")
    args = parser.parse_args()
    if bool(args.nyx_bin) != bool(args.nyx_sha256):
        parser.error("--nyx-bin y --nyx-sha256 deben utilizarse juntos")
    if args.nyx_bin and not args.experimental_boot:
        parser.error("Nyx localizado requiere --experimental-boot")
    if bool(args.hekate_bin) != bool(args.hekate_sha256):
        parser.error("--hekate-bin y --hekate-sha256 deben utilizarse juntos")
    if args.hekate_bin and not (args.experimental_boot and args.nyx_bin):
        parser.error("Hekate localizado requiere Nyx localizado y --experimental-boot")
    if args.brand and not args.experimental_boot:
        parser.error("--brand requiere --experimental-boot")
    output = args.output.resolve()
    if output.exists():
        parser.error("El directorio de salida debe ser nuevo")
    manifest = json.loads((ROOT / "stable/components.json").read_text(encoding="utf-8"))
    assets = select_assets(manifest, args.profile, args.local_module, args.local_dbi)
    if args.public:
        if args.local_module or args.local_dbi:
            parser.error("Los módulos locales no pueden incluirse en un paquete público")
        if args.nyx_bin or args.hekate_bin or args.brand or args.experimental_boot:
            parser.error("Las variantes experimentales aún no están aprobadas para redistribución")
        _, audit = load_audit()
        validate_audit(manifest, audit)
        try:
            plan=public_profile_plan(manifest,audit,args.profile)
            require_public(audit, {a["id"] for a in assets})
            if not plan["complete_profile_approved"]:
                raise ValueError("Public profile incomplete; excluded assets: "+", ".join(r["id"] for r in plan["excluded"]))
        except ValueError as exc:
            parser.error(str(exc))
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as work:
        stage = Path(work) / "sd"
        stage.mkdir()
        seen = {}
        for asset in assets:
            print(f"Verificando {asset['id']}...", flush=True)
            with urllib.request.urlopen(asset["url"], timeout=90) as response:
                data = response.read(64 * 1024 * 1024 + 1)
            if len(data) > 64 * 1024 * 1024:
                raise ValueError("Descarga excede el límite")
            install(stage, asset, data, seen)
        if args.profile in ("overlays", "extras", "tools"):
            configure_overlays(stage, seen)
        if args.profile == "tools":
            module = stage / "atmosphere/contents/00FF0000636C6BFF"
            if list(module.rglob("boot2.flag")):
                raise ValueError("sys-clk no debe iniciarse automaticamente")
        if args.brand:
            install_brand(stage, seen)
        if args.experimental_boot:
            configure_boot(stage, seen, args.brand)
        if args.nyx_bin:
            install_localized_nyx(stage, args.nyx_bin, args.nyx_sha256)
        if args.hekate_bin:
            install_localized_hekate(stage, args.hekate_bin, args.hekate_sha256)
        for name in ("atmosphere/package3", "hbmenu.nro", "bootloader/sys/nyx.bin",
                     "bootloader/payloads/fusee.bin", "payload.bin"):
            if not (stage / name).is_file():
                raise ValueError(f"Falta un archivo base: {name}")
        if output.exists():
            raise FileExistsError(output)
        install_notices(stage, assets, seen)
        write_inventory(stage, args.profile, assets, args.experimental_boot, bool(args.nyx_bin), bool(args.hekate_bin), args.brand, "public" if args.public else "local")
        stage.rename(output)
    print(f"Perfil {args.profile} verificado: {output}")

if __name__ == "__main__":
    main()
