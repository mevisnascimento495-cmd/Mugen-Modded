#!/usr/bin/env python3
"""Install the Seirei Ken Tenshi template into an existing MUGEN 1.0 folder.

Usage:
    python tools/install_tenshi.py /path/to/MUGEN

The installer copies the local KFM template only when chars/Tenshi does not
already exist, then applies the Tenshi identity, life-phase tracker, and phase-based combat moves.
It never replaces an existing Tenshi folder or removes existing roster entries.
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

from apply_tenshi_phase_patch import patch_cns, patch_def
from apply_tenshi_combat_patch import patch_combat_cns, patch_combat_cmd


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

def copy_missing_template_files(source: Path, destination: Path) -> int:
    """Fill gaps from KFM without replacing any file already in Tenshi."""
    copied = 0
    destination.mkdir(parents=True, exist_ok=True)
    for source_path in source.rglob("*"):
        relative = source_path.relative_to(source)
        target_path = destination / relative
        if source_path.is_dir():
            target_path.mkdir(parents=True, exist_ok=True)
        elif source_path.is_file() and not target_path.exists():
            target_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source_path, target_path)
            copied += 1
    return copied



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
            candidate = (root / match.group(1).strip().replace("\\", "/")).resolve()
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
        print(f"Criando pasta de trabalho: {tenshi_dir}")
    else:
        print(f"Completando pasta Tenshi sem sobrescrever arquivos: {tenshi_dir}")

    copied = copy_missing_template_files(kfm_source, tenshi_dir)
    print(f"Arquivos-base copiados do KFM: {copied}")

    def_file = tenshi_dir / "kfm.def"
    cns_file = tenshi_dir / "kfm.cns"
    cmd_file = tenshi_dir / "kfm.cmd"
    missing = [str(p) for p in (def_file, cns_file, cmd_file) if not p.is_file()]
    if missing:
        print("Erro: a pasta Tenshi existe, mas faltam arquivos essenciais:\n" + "\n".join(missing), file=sys.stderr)
        print("Nenhum arquivo existente foi substituído.", file=sys.stderr)
        return 2

    try:
        def_changed = patch_def(def_file)
        cns_changed = patch_cns(cns_file)
        combat_cns_changed = patch_combat_cns(cns_file)
        combat_cmd_changed = patch_combat_cmd(cmd_file)
        select_file = active_select_file(root)
        roster_changed = add_tenshi_to_roster(select_file)
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"Erro durante a instalação: {exc}", file=sys.stderr)
        return 1

    print("Identidade DEF:", "atualizada" if def_changed else "já estava correta")
    print("Controlador de fases:", "instalado" if cns_changed else "já estava instalado")
    print("Estados de combate:", "instalados" if combat_cns_changed else "já estavam instalados")
    print("Comandos de combate:", "instalados" if combat_cmd_changed else "já estavam instalados")
    print("Lista de seleção:", "Tenshi adicionado" if roster_changed else "Tenshi já estava listado")
    print(f"Lista ativa: {select_file}")
    print("Backups criados com o sufixo .seireiken.bak.")
    print("Limite visual: as artes e animações ainda são temporárias do KFM; as mecânicas de tentáculos, cortes e World Slash foram adicionadas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
