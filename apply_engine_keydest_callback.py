#!/usr/bin/env python3
"""Add the engine implementation and export-table entry for MOTD key routing."""
from pathlib import Path

path = Path("engine/client/dll_int/cl_game.c")
text = path.read_text(encoding="utf-8")
if "static void GAME_EXPORT pfnSetKeyDestGame" not in text:
    start = text.find("static int GAME_EXPORT pfnFilteredClientCmd(")
    if start < 0:
        raise SystemExit("pfnFilteredClientCmd implementation anchor not found")
    ret = text.find("\treturn 1;", start)
    if ret < 0:
        raise SystemExit("pfnFilteredClientCmd return anchor not found")
    end = text.find("\n}", ret)
    if end < 0:
        raise SystemExit("pfnFilteredClientCmd closing brace not found")
    end += 2
    implementation = "\n\nstatic void GAME_EXPORT pfnSetKeyDestGame( void )\n{\n\tKey_SetKeyDest( key_game );\n}"
    text = text[:end] + implementation + text[end:]

lines = text.splitlines()
matches = [i for i, line in enumerate(lines) if line.strip().rstrip(",") == "pfnFilteredClientCmd"]
print("pfnFilteredClientCmd candidate lines:", [i + 1 for i in matches])
table_matches = [i for i in matches if any(lines[j].strip() == "};" for j in range(i + 1, min(i + 5, len(lines))))]
if len(table_matches) != 1:
    raise SystemExit(f"expected one export-table entry followed by a struct terminator, found {len(table_matches)}")
i = table_matches[0]
if i + 1 >= len(lines) or lines[i + 1].strip() != "pfnSetKeyDestGame":
    indent = lines[i][:len(lines[i]) - len(lines[i].lstrip())]
    lines[i] = indent + "pfnFilteredClientCmd,"
    lines.insert(i + 1, indent + "pfnSetKeyDestGame")
path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="")
print("Engine MOTD key-destination callback implementation and export applied")
