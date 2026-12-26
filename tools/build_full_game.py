#!/usr/bin/env python3
"""Build a self-contained Seirei Ken MUGEN 1.0 ZIP from a genuine engine archive.

The source MUGEN archive is supplied by the user and is never committed by this
tool. The output is a folder named Seirei-Ken-MUGEN with mugen.exe at its root.
"""
from __future__ import annotations

import argparse
import hashlib
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

from import_kenpachi import ImportError as KenpachiImportError
from import_kenpachi import import_kenpachi, validate_installation as validate_kenpachi_installation

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INSTALLER = PROJECT_ROOT / "tools" / "install_tenshi.py"
KENPACHI_ARCHIVE = PROJECT_ROOT / "Kenpachi.rar"
OUTPUT_FOLDER = "Seirei-Ken-MUGEN"
MAX_UNCOMPRESSED_BYTES = 1_500_000_000


class BuildError(RuntimeError):
    """Raised when the supplied MUGEN archive cannot produce a playable package."""


def safe_extract_archive(archive_path: Path, destination: Path) -> None:
    if not archive_path.is_file() or not zipfile.is_zipfile(archive_path):
        raise BuildError(f"Arquivo ZIP inválido ou inexistente: {archive_path}")

    with zipfile.ZipFile(archive_path) as archive:
        entries = archive.infolist()
        total_size = sum(item.file_size for item in entries)
        if total_size > MAX_UNCOMPRESSED_BYTES:
            raise BuildError("O arquivo excede o limite de extração de 1,5 GB.")

        for item in entries:
            normalized = item.filename.replace("\\", "/")
            relative = PurePosixPath(normalized)
            if (
                relative.is_absolute()
                or ".." in relative.parts
                or (relative.parts and ":" in relative.parts[0])
            ):
                raise BuildError(f"Caminho inseguro dentro do ZIP: {item.filename}")

            unix_mode = item.external_attr >> 16
            if unix_mode & 0o170000 == 0o120000:
                raise BuildError(f"O ZIP contém link simbólico não permitido: {item.filename}")

        archive.extractall(destination)


def find_case_insensitive(parent: Path, wanted: str) -> Path | None:
    if not parent.is_dir():
        return None
    folded = wanted.casefold()
    return next((child for child in parent.iterdir() if child.name.casefold() == folded), None)


def is_windows_pe(path: Path) -> bool:
    """Check the DOS header and PE signature; a renamed text file is not accepted."""
    try:
        with path.open("rb") as stream:
            header = stream.read(64)
            if len(header) < 64 or header[:2] != b"MZ":
                return False
            pe_offset = struct.unpack_from("<I", header, 0x3C)[0]
            if pe_offset < 64:
                return False
            stream.seek(pe_offset)
            return stream.read(4) == bytes((80, 69, 0, 0))
    except (OSError, struct.error):
        return False


def find_engine_root(extracted: Path) -> Path:
    candidates: list[Path] = []
    for executable in extracted.rglob("*"):
        if executable.is_file() and executable.name.casefold() == "mugen.exe" and is_windows_pe(executable):
            candidates.append(executable.parent)

    if not candidates:
        raise BuildError("Não encontrei um mugen.exe PE válido no ZIP.")
    if len(candidates) > 1:
        raise BuildError("O ZIP contém mais de uma instalação MUGEN; envie apenas uma.")
    return candidates[0]


def validate_engine_root(root: Path) -> None:
    required_dirs = ("chars", "data", "stages", "font")
    missing_dirs = [name for name in required_dirs if find_case_insensitive(root, name) is None]
    if missing_dirs:
        raise BuildError("A instalação está incompleta. Pastas ausentes: " + ", ".join(missing_dirs))

    chars = find_case_insensitive(root, "chars")
    kfm = find_case_insensitive(chars, "kfm") if chars else None
    if kfm is None:
        raise BuildError("A instalação não contém chars/KFM, necessário para o template atual.")

    required_kfm = ("kfm.def", "kfm.cns", "kfm.cmd", "kfm.sff", "kfm.air", "kfm.snd")
    missing_kfm = [name for name in required_kfm if not (kfm / name).is_file()]
    if missing_kfm:
        raise BuildError("O KFM está incompleto. Arquivos ausentes: " + ", ".join(missing_kfm))

    readme = next(
        (path for path in root.iterdir()
         if path.is_file() and path.name.casefold() in {"readme.txt", "readme"}),
        None,
    )
    if readme is None:
        raise BuildError("Não encontrei o readme.txt/licença da distribuição MUGEN.")
    text = readme.read_text(encoding="utf-8", errors="replace")
    if "M.U.G.E.N" not in text.upper() or "1.0" not in text:
        raise BuildError("O readme não identifica claramente MUGEN 1.0.")


def install_project_character(engine_root: Path) -> None:
    result = subprocess.run(
        [sys.executable, str(INSTALLER), str(engine_root)],
        cwd=PROJECT_ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    if result.returncode != 0:
        raise BuildError("A instalação de Tenshi falhou:\n" + result.stdout)
    print(result.stdout, end="")


def install_kenpachi_character(engine_root: Path) -> None:
    try:
        destination, roster_changed = import_kenpachi(engine_root, KENPACHI_ARCHIVE)
        validate_kenpachi_installation(engine_root)
    except (KenpachiImportError, OSError) as exc:
        raise BuildError("A importação de Kenpachi falhou:\n" + str(exc)) from exc
    print(f"Kenpachi instalado em: {destination}")
    print("Kenpachi na lista de seleção:", "adicionado" if roster_changed else "já estava listado")


def validate_tenshi_combat(tenshi_dir: Path) -> None:
    """Reject a package where Tenshi's combat states or command bindings are missing."""
    cns_path = tenshi_dir / "kfm.cns"
    cmd_path = tenshi_dir / "kfm.cmd"
    cns_text = cns_path.read_text(encoding="utf-8-sig")
    cmd_text = cmd_path.read_text(encoding="utf-8-sig")

    required_cns = ("[Statedef 2500]", "[Statedef 2515]", "[Statedef 2520]",
                    "[Statedef 2530]")
    required_cmd = ('name = "TenshiQCFZ"', 'name = "TenshiQCBZ"')
    missing = [item for item in required_cns if item not in cns_text]
    missing.extend(item for item in required_cmd if item not in cmd_text)
    if missing:
        raise BuildError("Os quatro especiais atuais do Tenshi estão incompletos: " + ", ".join(missing))


def write_start_file(engine_root: Path) -> None:
    content = """SEIREI KEN — MUGEN 1.0

COMO INICIAR
1. Extraia a pasta completa deste ZIP.
2. Abra esta pasta.
3. Execute mugen.exe.

CONTEÚDO DESTA BUILD
- Motor MUGEN 1.0 fornecido na distribuição-base.
- Personagem Tenshi registrado na tela de seleção.
- Personagem original Kenpachi registrado separadamente (arquivos alpha/beta preservados).
- Quatro especiais desarmados, liberados conforme a fase de vida.
- Efeitos de energia e variações de paleta para as fases.
- Animações temporárias herdadas do Kung Fu Man (KFM).

LIMITAÇÃO VISUAL
Os especiais usam temporariamente as animações marciais 1400, 1410 e 1420 do KFM.
Os sprites originais de Tenshi, seus movimentos próprios e a arte das fases
ainda precisam ser produzidos. Kenpachi é a versão alpha/beta original incluída
no arquivo de origem; seu readme relata grupos de sprites ausentes e limitações
conhecidas. Os arquivos de Kenpachi não são reescritos pelo empacotador.

IMPORTANTE
Esta é uma build técnica de desenvolvimento de Seirei Ken.
O readme/licença original do MUGEN foi preservado sem alterações.
Não publique nem redistribua esta pasta sem conferir os termos da licença
da distribuição-base e as licenças dos recursos incluídos.
"""
    (engine_root / "SEIREI-KEN-START.txt").write_text(content, encoding="utf-8")


def make_zip(engine_root: Path, output_zip: Path) -> str:
    output_zip.parent.mkdir(parents=True, exist_ok=True)
    if output_zip.exists():
        output_zip.unlink()

    with zipfile.ZipFile(output_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(engine_root.rglob("*")):
            if not path.is_file() or path.name.endswith(".seireiken.bak"):
                continue
            relative = path.relative_to(engine_root)
            archive.write(path, (Path(OUTPUT_FOLDER) / relative).as_posix())

    digest = hashlib.sha256(output_zip.read_bytes()).hexdigest()
    output_zip.with_suffix(output_zip.suffix + ".sha256").write_text(
        f"{digest}  {output_zip.name}\n", encoding="ascii"
    )
    return digest


def build(engine_archive: Path, output_zip: Path) -> str:
    with tempfile.TemporaryDirectory(prefix="seireiken-mugen-") as temp:
        extracted = Path(temp) / "extracted"
        extracted.mkdir()
        safe_extract_archive(engine_archive.resolve(), extracted)
        engine_root = find_engine_root(extracted)
        validate_engine_root(engine_root)
        install_project_character(engine_root)
        install_kenpachi_character(engine_root)
        write_start_file(engine_root)

        if not is_windows_pe(engine_root / "mugen.exe"):
            raise BuildError("Validação final falhou: mugen.exe não é um executável PE válido.")
        tenshi = find_case_insensitive(engine_root / "chars", "Tenshi")
        if tenshi is None or not (tenshi / "kfm.def").is_file():
            raise BuildError("Validação final falhou: personagem Tenshi não foi instalado.")
        validate_tenshi_combat(tenshi)
        validate_kenpachi_installation(engine_root)

        return make_zip(engine_root, output_zip.resolve())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine_zip", help="ZIP da sua distribuição MUGEN 1.0")
    parser.add_argument(
        "--output",
        default=f"dist/{OUTPUT_FOLDER}.zip",
        help="Caminho do ZIP final (padrão: dist/Seirei-Ken-MUGEN.zip)",
    )
    args = parser.parse_args()

    try:
        output = Path(args.output).expanduser()
        digest = build(Path(args.engine_zip).expanduser(), output)
    except (BuildError, OSError, zipfile.BadZipFile, subprocess.SubprocessError) as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 2

    print(f"Jogo empacotado: {output.resolve()}")
    print(f"SHA-256: {digest}")
    print("Estrutura: Seirei-Ken-MUGEN/mugen.exe")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
