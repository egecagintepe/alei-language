#!/usr/bin/env python3
"""Reproduce measured development metrics, with optional named BPE encodings."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from alei_language.l19_bench import baseline,costs
from alei_language.l19_language import robustness,scope_cost
from alei_language.l19_data import prepare,retrieval_baseline
from alei_language.l19_tokenizer import experiment

def run(tokenizers=False):
    b=baseline();c=costs();n=robustness();p=prepare()
    out={"schema":"alei-l19-measured-development-1",
         "parser":{"totals":b["totals"],"categories":b["categories"],"case_digest":b["case_digest"],
                   "failures":[x for x in b["details"] if not x["exact"]]},
         "paired_cost":{k:v for k,v in c.items() if k!="details"},
         "robustness":n,
         "data":{"count":p["count"],"components":p["component_count"],"counts":p["counts"],
                 "split_sha256":p["split_sha256"],"training_ready":False},
         "retrieval":retrieval_baseline(p),"external_model_calls":0,"human_participants":0,
         "independent_evaluation":False,"tokenizer_results":{}}
    external={}
    if tokenizers:
        import tiktoken
        from importlib.metadata import version
        for name in ("cl100k_base","o200k_base"):
            enc=tiktoken.get_encoding(name)
            external[name]=enc.encode_ordinary
            result=costs(tokenizer=enc.encode_ordinary,tokenizer_name=name)
            out["tokenizer_results"][name]={"package_version":version("tiktoken"),"case_count":result["case_count"],
                "totals":{lang:metrics["tokens"] for lang,metrics in result["totals"].items()},
                "alei_ratios":{lang:metrics["tokens"] for lang,metrics in result["alei_ratios"].items()},
                "reference_prompt_overhead_included":False}
    out["scope_notation_cost"]=scope_cost(tokenizers=external)
    pilot=experiment(p,external_tokenizers=external)
    out["tokenizer_adaptation"]={k:v for k,v in pilot.items() if k not in {"train_ids","validation_ids"}}
    return out

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--tokenizers",action="store_true");ap.add_argument("--output");a=ap.parse_args()
    out=run(a.tokenizers);data=json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2)
    if a.output:Path(a.output).write_text(data+"\n",encoding="utf-8")
    print("L19_MEASURED "+json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(",",":")))
