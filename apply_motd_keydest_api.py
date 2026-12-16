#!/usr/bin/env python3
"""Add the engine key-destination callback to the client-side API proxy."""
from pathlib import Path

def insert_after(path: str, marker, addition: str) -> None:
    p = Path(path)
    lines = p.read_text(encoding="utf-8").splitlines()
    matches = [i for i, line in enumerate(lines) if marker(line)]
    if len(matches) != 1:
        raise SystemExit(f"{path}: expected exactly one insertion anchor, found {len(matches)}")
    i = matches[0]
    if "pfnSetKeyDestGame" in lines[i + 1]:
        return
    indent = lines[i][:len(lines[i]) - len(lines[i].lstrip())]
    lines.insert(i + 1, indent + addition)
    p.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="")

def has(path: str, token: str) -> bool:
    return token in Path(path).read_text(encoding="utf-8")

api = "engine/APIProxy.h"
proxy = "engine/cdll_int.h"

if not has(api, "pfnSetKeyDestGame"):
    insert_after(api, lambda s: s.startswith("typedef int") and "pfnEngSrc_pfnFilteredClientCmd_t" in s,
                 "typedef void (*pfnEngSrc_pfnSetKeyDestGame_t)( void );")
    insert_after(api, lambda s: "pfnEngSrc_pfnFilteredClientCmd_t" in s and "pfnFilteredClientCmd;" in s,
                 "pfnEngSrc_pfnSetKeyDestGame_t pfnSetKeyDestGame;")
    insert_after(api, lambda s: s.startswith("typedef void") and "pfnEngDst_pfnFilteredClientCmd_t" in s,
                 "typedef void (*pfnEngDst_pfnSetKeyDestGame_t)( void );")
    insert_after(api, lambda s: "pfnEngDst_pfnFilteredClientCmd_t" in s and "pfnFilteredClientCmd;" in s,
                 "pfnEngDst_pfnSetKeyDestGame_t pfnSetKeyDestGame;")

if not has(proxy, "RecEngSetKeyDestGame"):
    insert_after(proxy, lambda s: "RecEnghudFilteredClientCmd(a)" in s,
                 "#define RecEngSetKeyDestGame() (g_engdstAddrs.pfnSetKeyDestGame())")
    insert_after(proxy, lambda s: "(pfnEngDst_pfnFilteredClientCmd_t)" in s and "NullDst" in s,
                 "(pfnEngDst_pfnSetKeyDestGame_t) NullDst, " + chr(92))

print("MOTD key-destination API bridge applied")
