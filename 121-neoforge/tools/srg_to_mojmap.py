#!/usr/bin/env python3
"""Turn a 1.20.1 SRG jar into a mojmap jar so it can be ported to 1.21.1.

MinecraftForge code is compiled against SRG names (m_41720_), while NeoForge
1.21.1 runs on mojmap names (getItem). Re-naming thousands of call sites by
hand is not realistic, so the jar is remapped and decompiled instead and the
result is used as the source base.

Builds a tiny v2 mapping srg->official out of two files that ship with the
NeoForm cache:

  joined.tsrg          ns "obf srg id"       -- obf member -> SRG name
  client-mappings.txt  Mojang proguard map   -- obf member -> official name

Usage:
  srg_to_mojmap.py --tsrg joined.tsrg --proguard client-mappings.txt \
      --tiny out.tiny
  java -cp tiny-remapper.jar:asm*.jar dev.architectury.tinyremapper.Main \
      input.jar output.jar out.tiny srg official --ignoreConflicts
"""
import argparse
import re
import sys

PRIM = {"void": "V", "int": "I", "long": "J", "boolean": "Z", "byte": "B",
        "char": "C", "short": "S", "float": "F", "double": "D"}
CLASS_RE = re.compile(r'^(\S+) -> (\S+):$')
METHOD_RE = re.compile(r'^\s+(?:\d+:\d+:)?(\S+) (\S+)\(([^)]*)\) -> (\S+)$')
FIELD_RE = re.compile(r'^\s+(\S+) (\S+) -> (\S+)$')


def slashed(name):
    return name.replace('.', '/')


def type_desc(name):
    name = name.strip()
    dims = 0
    while name.endswith('[]'):
        dims += 1
        name = name[:-2]
    return '[' * dims + PRIM.get(name, 'L' + slashed(name) + ';')


def read_proguard(path):
    """obf class -> official class, and (obf class, obf member, desc) -> official member."""
    classes = {}
    members = {}
    current = None
    for line in open(path):
        line = line.rstrip('\n')
        header = CLASS_RE.match(line)
        if header:
            official = slashed(header.group(1))
            classes[header.group(2)] = official
            current = official
            continue
        if current is None:
            continue
        method = METHOD_RE.match(line)
        if method:
            ret, name, args, obf = method.groups()
            desc = '(' + ''.join(type_desc(a) for a in args.split(',') if a.strip()) + ')' + type_desc(ret)
            members[(current, obf, desc)] = name
            continue
        field = FIELD_RE.match(line)
        if field:
            kind, name, obf = field.groups()
            if not kind.endswith(':'):
                members[(current, obf, '')] = name
    return classes, members


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tsrg', required=True)
    ap.add_argument('--proguard', required=True)
    ap.add_argument('--tiny', required=True)
    args = ap.parse_args()

    classes, members = read_proguard(args.proguard)

    def desc_to_official(desc):
        out = []
        i = 0
        while i < len(desc):
            if desc[i] == 'L':
                end = desc.index(';', i)
                out.append('L' + classes.get(desc[i + 1:end], desc[i + 1:end]) + ';')
                i = end + 1
            else:
                out.append(desc[i])
                i += 1
        return ''.join(out)

    out = ['tiny\t2\t0\tsrg\tofficial']
    classes_written = members_written = 0
    srg_class = official = None
    for line in open(args.tsrg):
        line = line.rstrip('\n')
        if not line or line.startswith('tsrg2'):
            continue
        depth = len(line) - len(line.lstrip('\t'))
        body = line.strip().split()
        if depth == 0:
            srg_class, official = body[1], classes.get(body[0])
            if official:
                out.append(f'c\t{srg_class}\t{official}')
                classes_written += 1
            continue
        if depth != 1 or not official:
            continue
        if len(body) == 3:
            name = members.get((official, body[0], ''))
            if name:
                out.append(f'\tf\t\t{body[1]}\t{name}')
                members_written += 1
        elif len(body) == 4:
            desc = desc_to_official(body[1])
            name = members.get((official, body[0], desc))
            if name:
                out.append(f'\tm\t{desc}\t{body[2]}\t{name}')
                members_written += 1

    open(args.tiny, 'w').write('\n'.join(out) + '\n')
    print(f'classes {classes_written}, members {members_written}', file=sys.stderr)


if __name__ == '__main__':
    main()
