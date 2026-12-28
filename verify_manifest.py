#!/usr/bin/env python3
# Перевірка маніфесту лаунчера проти реальних файлів у репо паку.
# Запускати в корені репозиторія 2sparta/EmpirecraftPack:
#   python3 verify_manifest.py
import json, hashlib, os, sys, urllib.parse

MANIFEST = "launcher/channel/neoforge.json"
PFX = "https://raw.githubusercontent.com/2sparta/EmpirecraftPack/main/"

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:          # сирі байти, без переформатування
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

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
        if sha256(rel) != f["sha256"]:
            bad += 1; print("SHA !=", rel)
    print(f"\nПідсумок: розбіжностей {bad}, відсутніх {miss}")
    sys.exit(1 if (bad or miss) else 0)

if __name__ == "__main__":
    main()
