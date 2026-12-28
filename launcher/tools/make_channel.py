#!/usr/bin/env python3
"""Generates launcher/channel/neoforge.json for 2sparta/EmpirecraftPack.

Usage:
    python launcher/tools/make_channel.py
"""
import fnmatch
import hashlib
import json
import os
import subprocess
import time
import tomllib
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
PACK_DIR = ROOT / "121-neoforge"
RAW = "https://raw.githubusercontent.com/2sparta/EmpirecraftPack"
REF = "main"

MINECRAFT = "1.21.1"
NEOFORGE = "21.1.268"
LAUNCHER_VERSION = "1.0.0"

INSTALLER = {
    "size": 6992416,
    "sha256": "6e9da1f350ab34b303ebdec2d446389bd176632d84b61f7ba52eb5a80086c8ff",
    "urls": [
        f"https://maven.neoforged.net/releases/net/neoforged/neoforge/{NEOFORGE}/neoforge-{NEOFORGE}-installer.jar"
    ],
}

SERVER = {"name": "EmpireCraft", "address": ""}

NEWS = [
    {
        "date": "26.12.2026",
        "title": "Нові документи",
        "text": "Укази, вироки, шлюбні грамоти, розписки: 14 паперів, у кожного свій аркуш. Дивіться /t menu, «Папери».",
    },
    {
        "date": "26.12.2026",
        "title": "Карта держав",
        "text": "На карті (M) видно кордони, назви та володіння. Кнопка «Чанки» показує кожен шматок землі.",
    },
    {
        "date": "26.12.2026",
        "title": "Швидші чанки",
        "text": "Сервер створює світ на кількох ядрах: нові землі з'являються швидше.",
    },
]

SERVER_ONLY = (
    "AdvancedBackups-",
    "Chunky-",
    "c2me-",
    "empirecraft-registry-",
    "modlog-",
    "empirecraft-discord-link-",
)

CONFIG_SKIP = (
    "*.bak",
    "*.disabled",
    "xshield*",
    "resourceful-config-web.json",
    "*discord*",
    "AdvancedBackups*",
    "advancedbackups*",
    "chunky/*",
    "modlog*",
    "voicechat/*",
    "spark/*",
    "quickskin-*",
    "krypton*",
    "ultrafastpregen*",
    "fml.toml",
    "jei/*",
    "neoforge-server.toml",
    "pop_up_emotes_server_blacklist.toml",
    "fieldguide-server.json",
)

ALLOWED_ROOTS = {"mods", "config", "kubejs", "tacz", "resourcepacks", "defaultconfigs"}
ALLOWED_HOSTS = (
    "https://raw.githubusercontent.com/2sparta/EmpirecraftPack/",
    "https://cdn.modrinth.com/data/",
    "https://maven.neoforged.net/releases/",
)
FORBIDDEN_CHARS = set('\\:%*?"<>|')


def safe_path(path: str) -> bool:
    if path == "options.txt":
        return True
    parts = path.split("/")
    if len(path) >= 240 or len(parts) < 2 or parts[0] not in ALLOWED_ROOTS:
        return False
    if parts[0] == "mods" and not (len(parts) == 2 and path.endswith(".jar")):
        return False
    if any(ch in FORBIDDEN_CHARS or ord(ch) < 32 for ch in path):
        return False
    for p in parts:
        if not p or p in (".", "..") or p.endswith((".", " ")):
            return False
        stem = p.split(".")[0].lower()
        if stem in ("con", "prn", "aux", "nul"):
            return False
        if len(stem) == 4 and (stem.startswith("com") or stem.startswith("lpt")) and stem[-1].isdigit():
            return False
    return True


def valid_remote(remote: dict) -> bool:
    sha = remote.get("sha256", "")
    size = remote.get("size", -1)
    urls = remote.get("urls", [])
    if len(sha) != 64 or not all(c in "0123456789abcdef" for c in sha):
        return False
    if not (0 <= size < 600 * 1024 * 1024):
        return False
    if not urls:
        return False
    for u in urls:
        if not any(u.startswith(h) for h in ALLOWED_HOSTS):
            return False
        if ".." in u or any(ch in u for ch in ("@", "\\", "#")):
            return False
    return True


def git(*args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(ROOT), *args], check=True, capture_output=True, text=True
    ).stdout.strip()


def read_repo_bytes(src: Path, repo_rel: str) -> bytes:
    """Read exact git blob bytes (matching raw.githubusercontent.com) when tracked, else disk bytes."""
    proc = subprocess.run(
        ["git", "-C", str(ROOT), "cat-file", "-p", f"HEAD:{repo_rel}"],
        capture_output=True,
    )
    if proc.returncode == 0:
        return proc.stdout
    return src.read_bytes()


def walk_files(directory: Path) -> list[Path]:
    if not directory.is_dir():
        return []
    out = []
    for root, _, names in os.walk(directory):
        for n in names:
            out.append(Path(root) / n)
    out.sort(key=lambda p: p.relative_to(ROOT).as_posix())
    return out


def main() -> None:
    commit = git("rev-parse", "HEAD")
    files = []
    seen = set()

    def add(src: Path, client_path: str, keep: bool = False) -> None:
        if not safe_path(client_path):
            raise SystemExit(f"Unsafe client path: {client_path}")
        low = client_path.lower()
        if low in seen:
            raise SystemExit(f"Duplicate client path: {client_path}")
        seen.add(low)
        repo_rel = src.relative_to(ROOT).as_posix()
        data = read_repo_bytes(src, repo_rel)
        entry = {
            "path": client_path,
            "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "urls": [f"{RAW}/{REF}/{quote(repo_rel, safe='/')}"],
        }
        if keep:
            entry["keep"] = True
        if not valid_remote(entry):
            raise SystemExit(f"Invalid remote entry for {client_path}: {entry}")
        files.append(entry)

    # 1. Mods (*.jar only, skip server_only and .sha256)
    for src in walk_files(PACK_DIR / "mods"):
        if src.parent != PACK_DIR / "mods" or not src.name.endswith(".jar"):
            continue
        if any(src.name.startswith(prefix) for prefix in SERVER_ONLY):
            continue
        add(src, f"mods/{src.name}")

    # 2. Config (skip CONFIG_SKIP, mark keep=True)
    for src in walk_files(PACK_DIR / "config"):
        rel = src.relative_to(PACK_DIR / "config").as_posix()
        if any(fnmatch.fnmatch(rel, pat) or fnmatch.fnmatch(src.name, pat) for pat in CONFIG_SKIP):
            continue
        add(src, f"config/{rel}", keep=True)

    # 3. KubeJS (skip README.txt and web_server.json)
    for src in walk_files(PACK_DIR / "kubejs"):
        rel = src.relative_to(PACK_DIR).as_posix()
        if src.name == "README.txt" or rel.endswith("web_server.json"):
            continue
        add(src, rel)

    # 4. TaCZ (*.zip)
    for src in walk_files(PACK_DIR / "tacz"):
        if not src.name.endswith(".zip"):
            continue
        rel = src.relative_to(PACK_DIR).as_posix()
        add(src, rel)

    # 5. Client resourcepacks from 121-neoforge/client/
    for src in walk_files(PACK_DIR / "client"):
        if not src.name.endswith(".zip"):
            continue
        add(src, f"resourcepacks/{src.name}")

    # 6. Default keybindings / options.txt (keep=True so player edits are preserved after first download)
    options_file = PACK_DIR / "options.txt"
    if options_file.is_file():
        add(options_file, "options.txt", keep=True)

    # Sort deterministically by path
    files.sort(key=lambda e: e["path"])

    # Determine sequence: max(unix_now, previous_sequence + 1)
    out_path = ROOT / "launcher/channel/neoforge.json"
    prev_seq = 0
    if out_path.is_file():
        try:
            prev_seq = int(json.loads(out_path.read_text(encoding="utf-8")).get("sequence", 0))
        except Exception:
            pass
    sequence = max(int(time.time()), prev_seq + 1)

    channel = {
        "schema": 2,
        "sequence": sequence,
        "commit": commit,
        "minecraft": MINECRAFT,
        "neoforge": NEOFORGE,
        "installer": INSTALLER,
        "server": SERVER,
        "news": NEWS,
        "manual": [],
        "files": files,
    }

    exe_path = ROOT / "launcher/EmpireCraft.exe"
    if not exe_path.is_file():
        raise SystemExit(f"Missing launcher exe: {exe_path}")
    exe_data = exe_path.read_bytes()
    cargo_toml = ROOT / "launcher/app/Cargo.toml"
    launcher_ver = (
        tomllib.loads(cargo_toml.read_text(encoding="utf-8"))["package"]["version"]
        if cargo_toml.is_file()
        else LAUNCHER_VERSION
    )
    launcher_block = {
        "version": launcher_ver,
        "size": len(exe_data),
        "sha256": hashlib.sha256(exe_data).hexdigest(),
        "urls": [f"{RAW}/{REF}/launcher/EmpireCraft.exe"],
    }
    if not valid_remote(launcher_block):
        raise SystemExit("Invalid launcher remote block")
    channel["launcher"] = launcher_block

    # Self-checks mirroring channel.rs unit tests
    mods = [f for f in files if f["path"].startswith("mods/")]
    assert len(mods) > 150, f"Too few mods: {len(mods)}"
    assert any("garmider-neoforge" in f["path"] for f in mods), "Missing garmider-neoforge"
    serialized = json.dumps(channel, ensure_ascii=False, indent=1) + "\n"
    assert "resourceful-config-web" not in serialized, "resourceful-config-web leaked"
    assert "discord" not in serialized.lower(), "discord config leaked"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(serialized, encoding="utf-8")
    print(
        f"CHANNEL_PASS files={len(files)} mods={len(mods)} "
        f"resourcepacks={sum(f['path'].startswith('resourcepacks/') for f in files)} "
        f"size={sum(f['size'] for f in files) / 1e6:.1f} MB sequence={sequence} commit={commit[:9]}"
    )


if __name__ == "__main__":
    main()
