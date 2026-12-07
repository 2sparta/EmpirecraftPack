#!/usr/bin/env python3
"""Rewrite legacy model loader ids inside repacked mod jars."""
import sys, zipfile

MAP = {
    '"c:separate_transforms"': '"neoforge:separate_transforms"',
    '"forge:separate_transforms"': '"neoforge:separate_transforms"',
    '"forge:item_layers"': '"neoforge:item_layers"',
    '"forge:composite"': '"neoforge:composite"',
}


def rewrite(source, target):
    changed = 0
    with zipfile.ZipFile(source) as src, zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as dst:
        for info in src.infolist():
            data = src.read(info.filename)
            if info.filename.endswith(".json"):
                text = data.decode("utf-8")
                original = text
                for old, new in MAP.items():
                    if old in text:
                        changed += text.count(old)
                        text = text.replace(old, new)
                if text != original:
                    data = text.encode("utf-8")
            dst.writestr(info, data)
    return changed


if __name__ == "__main__":
    count = rewrite(sys.argv[1], sys.argv[2])
    print(f"{sys.argv[2]}: rewrote {count} loader references")
