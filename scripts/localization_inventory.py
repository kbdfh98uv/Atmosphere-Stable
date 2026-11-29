"""Inventory known UI presentation call sites, without claiming semantic coverage.

C token scanning ignores comments and quoted parentheses. All candidates,
including dynamic-only calls, remain reviewable; English word matches are
triage hints, not a translation score or a full data-flow analysis.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

TOKEN = re.compile(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|[A-Za-z_]\w*|[()]', re.S)
DISPLAY = re.compile(r'^(?:gfx_printf|gfx_puts|[EW]PRINTF(?:ARGS)?|MDEF_(?:CAPTION|HANDLER|CHOICE)|lv_label_set_(?:static_)?text|lv_mbox_set_text|lv_win_add_btn|lv_tabview_add_tab|nyx_create_standard_window|create_window_autoboot|lv_btnm_set_map|lv_mbox_add_btns|create_mbox_text|lv_label_ins_text|lv_label_set_array_text)$')
BUFFER = re.compile(r'^(?:s_printf|snprintf|strcpy|strcat)$')
BUFFER_DEST = re.compile(r'\(\s*(?:gui->txt_buf|txt_buf2?|lbl_text)(?:\s*[+,])')
ENGLISH = re.compile(r'\b(?:failed|failure|warning|please|press|unknown|found|missing|continue|your|the|you|size|sector[s]?|read|write|enabled|disabled|current|backup|restore|settings|loading|success)\b',re.I)

def calls(code):
    tokens=[m for m in TOKEN.finditer(code) if not m.group().startswith(("//","/*"))]
    for i,t in enumerate(tokens[:-1]):
        name=t.group()
        if not (DISPLAY.fullmatch(name) or BUFFER.fullmatch(name)) or tokens[i+1].group()!="(":
            continue
        depth=0
        literals=[]
        for item in tokens[i+1:]:
            value=item.group()
            if value=="(": depth+=1
            elif value==")":
                depth-=1
                if depth==0:
                    raw=code[t.start():item.end()]
                    if BUFFER.fullmatch(name) and not BUFFER_DEST.search(raw):
                        break
                    yield {"line":code.count("\n",0,t.start())+1,
                           "function":name,"kind":"buffer" if BUFFER.fullmatch(name) else "direct",
                           "call_sha256":hashlib.sha256(raw.encode()).hexdigest(),
                           "literals":literals,
                           "english_word_hint":bool(ENGLISH.search(" ".join(literals))),
                           "dynamic_only":not literals}
                    break
            elif value.startswith('"'):
                literals.append(value)

def inventory(source):
    rows=[]
    for part in ("bootloader","nyx/nyx_gui"):
        for path in sorted((source/part).rglob("*.c")):
            for row in calls(path.read_text(encoding="utf-8",errors="replace")):
                rows.append({"path":path.relative_to(source).as_posix(),**row})
    counts=Counter(row["kind"] for row in rows)
    return {"schema":1,"scope":"known presentation calls in bootloader and nyx/nyx_gui C sources",
            "candidate_count":len(rows),"direct_calls":counts["direct"],"buffer_calls":counts["buffer"],
            "english_word_hints":sum(x["english_word_hint"] for x in rows),
            "dynamic_only_calls":sum(x["dynamic_only"] for x in rows),
            "exhaustive_translation_verified":False,
            "limitations":"Heuristic only; excludes unknown wrappers, macro expansion, indirect strings and runtime data flow. Technical terms may match. No percentage or approval inferred.",
            "candidates":rows}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    data=inventory(a.source)
    a.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in data.items() if k!="candidates"},ensure_ascii=False,indent=2))
