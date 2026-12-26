#!/usr/bin/env python3
"""Install the Seirei Ken Tenshi template into an existing MUGEN 1.0 folder.

Usage:
    python tools/install_tenshi.py /path/to/MUGEN

The installer copies the local KFM template only when chars/Tenshi does not
already exist, then applies the Tenshi name and the life-phase tracker.
It never replaces an existing Tenshi folder or removes existing roster entries.
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

from apply_tenshi_phase_patch import patch_cns, patch_def


def find_child_case_insensitive(parent: Path, name: str) -> Path | None:
    if not parent.is_dir():
        return None
    wanted = name.casefold()
    return next((p for p in parent.iterdir() if p.name.casefold() == wanted), None)


def backup_once(path: Path) -> None:
    backup = path.with_name(path.name + ".seireiken.bak")
    if path.exists() and not backup.exists():
        shutil.copy2(path, backup)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def write_text_with_backup(path: Path, content: str) -> None:
    if path.exists():
        current = read_text(path)
        if current == content:
            return
        backup_once(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def active_select_file(root: Path) -> Path:
    """Resolve the select.def referenced by the active MUGEN motif when possible."""
    cfg = root / "data" / "mugen.cfg"
    system_def: Path | None = None
    if cfg.is_file():
        cfg_text = read_text(cfg)
        match = re.search(r'(?im)^\s*motif\s*=\s*"?([^"\r\n;]+?)"?\s*(?:;.*)?$', cfg_text)
        if match:
            candidate = (root / "data" / match.group(1).strip().replace("\\", "/")).resolve()
            if candidate.is_file():
                system_def = candidate

    if system_def is None:
        fallback = root / "data" / "mugen1" / "system.def"
        if fallback.is_file():
            system_def = fallback

    if system_def is not None:
        system_text = read_text(system_def)
        match = re.search(r'(?im)^\s*select\s*=\s*"?([^"\r\n;]+?)"?\s*(?:;.*)?$', system_text)
        if match:
            relative = match.group(1).strip().replace("\\", "/")
            return (system_def.parent / relative).resolve()

    return root / "data" / "mugen1" / "select.def"


def add_tenshi_to_roster(path: Path) -> bool:
    content = read_text(path) if path.exists() else "[Characters]\n\n[ExtraStages]\n"
    if re.search(r"(?im)^\s*Tenshi/kfm\.def(?:\s*,|\s*$)", content):
        return False

    section = re.search(r"(?im)^\s*\[Characters\]\s*$", content)
    if not section:
        separator = "" if not content or content.endswith("\n") else "\n"
        content += separator + "\n[Characters]\nTenshi/kfm.def, stages/kfm.def\n"
    else:
        next_section = re.search(r"(?im)^\s*\[[^\]]+\]\s*$", content[section.end():])
        insertion = section.end() + (next_section.start() if next_section else len(content[section.end():]))
        before, after = content[:insertion], content[insertion:]
        if before and not before.endswith("\n"):
            before += "\n"
        content = before + "Tenshi/kfm.def, stages/kfm.def\n" + after

    write_text_with_backup(path, content)
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mugen_dir", help="MUGEN 1.0 root folder (contains mugen.exe)")
    args = parser.parse_args()
    root = Path(args.mugen_dir).expanduser().resolve()

    if not (root / "mugen.exe").is_file():
        print(f"Erro: mugen.exe não foi encontrado em: {root}", file=sys.stderr)
        return 2

    chars = root / "chars"
    kfm_source = find_child_case_insensitive(chars, "kfm")
    if kfm_source is None or not (kfm_source / "kfm.def").is_file() or not (kfm_source / "kfm.cns").is_file():
        print("Erro: não encontrei chars/KFM/kfm.def e chars/KFM/kfm.cns.", file=sys.stderr)
        return 2

    tenshi_dir = find_child_case_insensitive(chars, "Tenshi")
    if tenshi_dir is None:
        tenshi_dir = chars / "Tenshi"
        shutil.copytree(kfm_source, tenshi_dir)
        print(f"Criada pasta de trabalho: {tenshi_dir}")
    else:
        print(f"Pasta Tenshi existente preservada: {tenshi_dir}")

    def_file = tenshi_dir / "kfm.def"
    cns_file = tenshi_dir / "kfm.cns"
    missing = [str(p) for p in (def_file, cns_file) if not p.is_file()]
    if missing:
        print("Erro: a pasta Tenshi existe, mas faltam arquivos essenciais:\n" + "\n".join(missing), file=sys.stderr)
        print("Nenhum arquivo existente foi substituído.", file=sys.stderr)
        return 2

    try:
        def_changed = patch_def(def_file)
        cns_changed = patch_cns(cns_file)
        select_file = active_select_file(root)
        roster_changed = add_tenshi_to_roster(select_file)
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"Erro durante a instalação: {exc}", file=sys.stderr)
        return 1

    print("Identidade DEF:", "atualizada" if def_changed else "já estava correta")
    print("Controlador de fases:", "instalado" if cns_changed else "já estava instalado")
    print("Lista de seleção:", "Tenshi adicionado" if roster_changed else "Tenshi já estava listado")
    print(f"Lista ativa: {select_file}")
    print("Backups criados com o sufixo .seireiken.bak.")
    print("Limite: sprites e golpes ainda são os temporários do KFM; esta etapa instala o nome e o rastreador de fases.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
