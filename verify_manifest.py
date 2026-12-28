#!/usr/bin/env python3
# Перевірка маніфесту лаунчера проти реальних файлів у репо паку.
# Запускати в корені репозиторія 2sparta/EmpirecraftPack:
#   python3 verify_manifest.py
import json, hashlib, os, subprocess, sys, urllib.parse

MANIFEST = "launcher/channel/neoforge.json"
PFX = "https://raw.githubusercontent.com/2sparta/EmpirecraftPack/main/"

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:          # сирі байти, без переформатування
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def sha256_repo(rel):
    # For freshly built launcher/EmpireCraft.exe not yet committed, read from disk;
    # for tracked pack files, read exact git blob bytes (matching raw.githubusercontent.com).
    if rel == "launcher/EmpireCraft.exe":
        return sha256_file(rel)
    proc = subprocess.run(["git", "cat-file", "-p", f"HEAD:{rel}"], capture_output=True)
    if proc.returncode == 0:
        return hashlib.sha256(proc.stdout).hexdigest()
    return sha256_file(rel)

def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    M = json.load(open(MANIFEST, encoding="utf-8"))
    bad = miss = 0
    items = list(M.get("files", []))
    if "launcher" in M: items.append(M["launcher"])
    for f in items:
        url = next((u for u in f["urls"] if u.startswith(PFX)), None)
        if not url:                      # Modrinth/NeoForge тощо — не з нашого репо
            continue
        rel = urllib.parse.unquote(url[len(PFX):])
        if not os.path.isfile(rel):
            miss += 1; print("НЕМА   ", rel); continue
        if sha256_repo(rel) != f["sha256"]:
            bad += 1; print("SHA !=", rel)
    print(f"\nПідсумок: розбіжностей {bad}, відсутніх {miss}")
    sys.exit(1 if (bad or miss) else 0)

if __name__ == "__main__":
    main()
