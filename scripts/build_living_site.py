#!/usr/bin/env python3
"""Build an offline, source-labelled snapshot for the Living Language web reader."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from alei_language.l18_lexicon import entries
from alei_language.l18_academy import curriculum,lesson

PATH=ROOT/"docs/site/living-data.js"
def payload():
    words=[{"id":x["id"],"a":x["alei"],"t":x["tr"],"e":x["en"],"s":x["authority"],"p":x["part_of_speech"]}
           for x in entries()]
    lessons=[]
    for meta in curriculum()["lessons"]:
        tr=lesson(meta["id"],"tr-to-alei",True)
        en=None if meta["authority"]=="source_attested" else lesson(meta["id"],"en-to-alei",True)
        def convert(key):
            en_by_id={} if en is None else {x["id"]:x["prompt"] for x in en.get(key,[])}
            return [{"id":x["id"],"a":x["source_answer"],"t":x["prompt"],"e":en_by_id.get(x["id"]),
                     "speaker":x.get("speaker")} for x in tr.get(key,[])]
        lessons.append({"id":meta["id"],"title":meta["title_tr"],"stage":meta["stage"],"authority":meta["authority"],
                        "examples":convert("examples"),"practice":convert("practice")})
    return {"schema":"alei-l18-living-site-1","words":words,"lessons":lessons}

def main():
    p=argparse.ArgumentParser();p.add_argument("--check",action="store_true");a=p.parse_args()
    if a.check:
        s=PATH.read_text(encoding="utf-8").strip()
        prefix="window.ALEI_LIVING = "
        if not s.startswith(prefix) or not s.endswith(";") or json.loads(s[len(prefix):-1])!=payload():
            raise SystemExit("Living site snapshot stale; run scripts/build_living_site.py.")
    else:
        PATH.write_text("window.ALEI_LIVING = "+json.dumps(payload(),ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")+";\n",encoding="utf-8")
    print("Living site snapshot verified." if a.check else "Living site snapshot generated.")

if __name__=="__main__":main()
