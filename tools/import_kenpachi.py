#!/usr/bin/env python3
"""Import the original Kenpachi archive as a separate MUGEN character.

Usage:
    python tools/import_kenpachi.py /path/to/MUGEN

The original character files are copied verbatim into chars/Kenpachi.
Only the active select.def is backed up and updated.
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ARCHIVE = PROJECT_ROOT / "Kenpachi.rar"
ROSTER_ENTRY = "Kenpachi/Kenpachi.def"
REQUIRED_FILES = ("sprite", "sound", "anim", "cmd", "cns", "stcommon", "pal1")


class ImportError(RuntimeError):
    """Raised when the source archive or MUGEN installation is invalid."""


def _find_child(parent: Path, name: str) -> Path | None:
    if not parent.is_dir():
        return None
    wanted = name.casefold()
    return next((p for p in parent.iterdir() if p.name.casefold() == wanted), None)


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="replace")


def _safe_archive_listing(archive: Path) -> None:
    try:
        result = subprocess.run(
            ["7z", "l", "-slt", str(archive)],
            check=True,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
    except FileNotFoundError as exc:
        raise ImportError("O executável 7z não foi encontrado. Instale o 7-Zip/p7zip.") from exc
    except subprocess.CalledProcessError as exc:
        raise ImportError("O arquivo RAR não pôde ser listado pelo 7z.\n" + exc.stdout) from exc

    paths = []
    for line in result.stdout.splitlines():
        if line.startswith("Path = "):
            value = line[7:].strip()
            if value and value != str(archive):
                paths.append(value)

    if not paths:
        raise ImportError("O RAR não contém entradas reconhecíveis.")
    for value in paths:
        normalized = value.replace("\\", "/")
        relative = PurePosixPath(normalized)
        if (
            relative.is_absolute()
            or ".." in relative.parts
            or (relative.parts and ":" in relative.parts[0])
        ):
            raise ImportError(f"Caminho inseguro encontrado no RAR: {value}")


def _find_character_folder(extracted: Path) -> tuple[Path, Path]:
    defs = [
        p for p in extracted.rglob("*")
        if p.is_file() and p.name.casefold() == "kenpachi.def"
    ]
    if len(defs) != 1:
        raise ImportError(
            f"Esperava exatamente um Kenpachi.def no arquivo; encontrei {len(defs)}."
        )
    return defs[0].parent, defs[0]


def _validate_character_files(character_dir: Path, def_file: Path) -> None:
    text = _read_text(def_file)
    section = re.search(
        r"(?ims)^\s*\[Files\]\s*(.*?)(?=^\s*\[[^\]]+\]\s*$|\Z)",
        text,
    )
    if section is None:
        raise ImportError("Kenpachi.def não possui a seção [Files].")

    entries: dict[str, str] = {}
    for line in section.group(1).splitlines():
        clean = line.split(";", 1)[0].strip()
        if not clean or "=" not in clean:
            continue
        key, value = clean.split("=", 1)
        value = value.strip().strip('"').strip()
        if value:
            entries[key.strip().casefold()] = value

    missing_keys = [key for key in REQUIRED_FILES if key not in entries]
    if missing_keys:
        raise ImportError("Kenpachi.def não referencia os recursos obrigatórios: " + ", ".join(missing_keys))

    for key, value in entries.items():
        normalized = value.replace("\\", "/")
        relative = PurePosixPath(normalized)
        if relative.is_absolute() or ".." in relative.parts or (relative.parts and ":" in relative.parts[0]):
            raise ImportError(f"Referência insegura no Kenpachi.def ({key}={value}).")
        candidate = character_dir.joinpath(*relative.parts)
        if not candidate.is_file():
            raise ImportError(f"Arquivo referenciado não encontrado ({key}={value}).")

    sprite_name = entries["sprite"]
    sprite_path = character_dir / sprite_name
    if not sprite_path.read_bytes().startswith(b"ElecbyteSpr"):
        raise ImportError("O arquivo de sprites não possui um cabeçalho SFF reconhecido.")

    if not re.search(r'(?im)^\s*name\s*=\s*"?Kenpachi"?\s*$', text):
        raise ImportError("O DEF não identifica o personagem como Kenpachi.")


def active_select_file(root: Path) -> Path:
    """Resolve select.def from the active MUGEN motif, with the MUGEN 1.0 fallback."""
    cfg = root / "data" / "mugen.cfg"
    system_def: Path | None = None
    if cfg.is_file():
        cfg_text = _read_text(cfg)
        motif = re.search(r'(?im)^\s*motif\s*=\s*"?([^"\r\n;]+?)"?\s*(?:;.*)?$', cfg_text)
        if motif:
            candidate = (root / motif.group(1).strip().replace("\\", "/")).resolve()
            if candidate.is_file():
                system_def = candidate

    if system_def is None:
        fallback = root / "data" / "mugen1" / "system.def"
        if fallback.is_file():
            system_def = fallback

    if system_def is not None:
        system_text = _read_text(system_def)
        selection = re.search(r'(?im)^\s*select\s*=\s*"?([^"\r\n;]+?)"?\s*(?:;.*)?$', system_text)
        if selection:
            return (system_def.parent / selection.group(1).strip().replace("\\", "/")).resolve()

    return root / "data" / "mugen1" / "select.def"


def _backup_once(path: Path) -> None:
    backup = path.with_name(path.name + ".seireiken.bak")
    if path.exists() and not backup.exists():
        shutil.copy2(path, backup)


def add_to_roster(select_file: Path) -> bool:
    content = _read_text(select_file) if select_file.is_file() else "[Characters]\n\n[ExtraStages]\n"
    section = re.search(r"(?im)^\s*\[Characters\]\s*$", content)
    if section:
        end = re.search(r"(?im)^\s*\[[^\]]+\]\s*$", content[section.end():])
        end_at = section.end() + (end.start() if end else len(content[section.end():]))
        block = content[section.end():end_at]
        for line in block.splitlines():
            clean = line.split(";", 1)[0].strip()
            existing = clean.split(",", 1)[0].strip().replace("\\", "/")
            if existing.casefold() == ROSTER_ENTRY.casefold():
                return False
        before, after = content[:end_at], content[end_at:]
        if before and not before.endswith("\n"):
            before += "\n"
        updated = before + ROSTER_ENTRY + "\n" + after
    else:
        separator = "" if not content or content.endswith("\n") else "\n"
        updated = content + separator + "\n[Characters]\n" + ROSTER_ENTRY + "\n"

    _backup_once(select_file)
    select_file.parent.mkdir(parents=True, exist_ok=True)
    select_file.write_text(updated, encoding="utf-8", newline="\n")
    return True


def validate_installation(root: Path) -> None:
    chars = _find_child(root, "chars")
    character_dir = _find_child(chars, "Kenpachi") if chars else None
    if character_dir is None:
        raise ImportError("chars/Kenpachi não foi instalado.")
    def_file = _find_child(character_dir, "Kenpachi.def")
    if def_file is None:
        raise ImportError("chars/Kenpachi/Kenpachi.def não foi encontrado.")
    _validate_character_files(character_dir, def_file)
    select_file = active_select_file(root)
    if not select_file.is_file():
        raise ImportError(f"Não encontrei a lista de seleção ativa: {select_file}")
    roster_text = _read_text(select_file)
    present = any(
        line.split(";", 1)[0].strip().split(",", 1)[0].strip().replace("\\", "/").casefold()
        == ROSTER_ENTRY.casefold()
        for line in roster_text.splitlines()
    )
    if not present:
        raise ImportError("Kenpachi não aparece na lista de seleção ativa.")


def import_kenpachi(mugen_root: Path, archive_path: Path = DEFAULT_ARCHIVE) -> tuple[Path, bool]:
    root = mugen_root.expanduser().resolve()
    archive = archive_path.expanduser().resolve()
    if not (root / "mugen.exe").is_file():
        raise ImportError(f"mugen.exe não foi encontrado em: {root}")
    if not archive.is_file():
        raise ImportError(f"Arquivo Kenpachi.rar não encontrado: {archive}")

    chars = root / "chars"
    if not chars.is_dir():
        raise ImportError("A instalação não possui a pasta chars.")
    destination = chars / "Kenpachi"
    if destination.exists():
        raise ImportError(
            "chars/Kenpachi já existe. Para evitar sobrescrever outro personagem, "
            "a importação foi interrompida sem alterar essa pasta."
        )

    _safe_archive_listing(archive)
    with tempfile.TemporaryDirectory(prefix="seireiken-kenpachi-") as temp:
        extracted = Path(temp) / "extracted"
        extracted.mkdir()
        try:
            subprocess.run(
                ["7z", "x", str(archive), f"-o{extracted}", "-y"],
                check=True,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
            )
        except FileNotFoundError as exc:
            raise ImportError("O executável 7z não foi encontrado. Instale o 7-Zip/p7zip.") from exc
        except subprocess.CalledProcessError as exc:
            raise ImportError("Falha ao extrair Kenpachi.rar.\n" + exc.stdout) from exc

        character_source, def_file = _find_character_folder(extracted)
        _validate_character_files(character_source, def_file)
        shutil.copytree(character_source, destination)

    select_file = active_select_file(root)
    try:
        changed = add_to_roster(select_file)
        validate_installation(root)
    except Exception:
        shutil.rmtree(destination, ignore_errors=True)
        raise

    return destination, changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mugen_dir", help="MUGEN 1.0 root folder (contains mugen.exe)")
    parser.add_argument("--archive", default=str(DEFAULT_ARCHIVE), help="RAR original do Kenpachi")
    args = parser.parse_args()
    try:
        destination, roster_changed = import_kenpachi(Path(args.mugen_dir), Path(args.archive))
    except (ImportError, OSError, UnicodeError, subprocess.SubprocessError) as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 2

    print(f"Kenpachi foi instalado em: {destination}")
    print("Lista de seleção:", "Kenpachi adicionado" if roster_changed else "Kenpachi já estava listado")
    print("Arquivos originais preservados; nenhum arquivo do Tenshi ou do KFM foi alterado.")
    print("Aviso: o readme original identifica esta versão como alpha/beta e relata sprites ausentes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
