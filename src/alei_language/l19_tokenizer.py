"""Small reproducible byte-pair tokenizer pilot; no neural model training.

Equal vocabulary budget and aligned triple data across languages. Held-out here
means group-disjoint public development, never independent evidence.
"""
from collections import Counter
from .l19_data import prepare

LANGS={"alei":"alei","tr":"translation_tr","en":"translation_en"}

def merge(seq,pair,new):
    result=[];i=0
    while i<len(seq):
        if i+1<len(seq) and (seq[i],seq[i+1])==pair:
            result.append(new);i+=2
        else:result.append(seq[i]);i+=1
    return result

def train(texts,vocab_size=512):
    if type(vocab_size) is not int or not 256<=vocab_size<=1024 or not isinstance(texts,list) or not texts:
        raise ValueError("Expected nonempty text corpus and byte vocabulary budget 256–1024.")
    if any(not isinstance(x,str) or not x or len(x)>4096 for x in texts):
        raise ValueError("Expected bounded nonempty text records.")
    seqs=[list(s.encode("utf-8")) for s in texts]
    rules=[]
    for new in range(256,vocab_size):
        counts=Counter()
        for seq in seqs:counts.update(zip(seq,seq[1:]))
        if not counts:break
        pair=min(counts,key=lambda p:(-counts[p],p))
        if counts[pair]<2:break
        rules.append(pair)
        seqs=[merge(seq,pair,new) for seq in seqs]
    return rules

def encode(text,rules):
    if not isinstance(text,str):raise ValueError("Expected text.")
    seq=list(text.encode("utf-8"))
    for new,pair in enumerate(rules,256):seq=merge(seq,tuple(pair),new)
    return seq

def decode(tokens,rules):
    vocab=[bytes([i]) for i in range(256)]
    for a,b in rules:vocab.append(vocab[a]+vocab[b])
    if any(type(t) is not int or not 0<=t<len(vocab) for t in tokens):raise ValueError("Unknown token.")
    return b"".join(vocab[t] for t in tokens).decode("utf-8")

def experiment(prepared=None,vocab_size=512,external_tokenizers=None):
    p=prepare() if prepared is None else prepared
    def aligned(name):
        return [r for r in p["splits"][name] if all(isinstance(r.get(k),str) and r[k].strip() for k in LANGS.values())]
    train_rows=aligned("development_train");test_rows=aligned("development_validation")
    if not train_rows or not test_rows:raise ValueError("Insufficient aligned triples.")
    train_text={lang:[r[k] for r in train_rows] for lang,k in LANGS.items()}
    test_text={lang:[r[k] for r in test_rows] for lang,k in LANGS.items()}
    own={lang:train(ts,vocab_size) for lang,ts in train_text.items()}
    shared=train([s for ts in train_text.values() for s in ts],vocab_size)
    def measure(lang,rules):
        total=0
        for s in test_text[lang]:
            tokens=encode(s,rules)
            if decode(tokens,rules)!=s:raise ValueError("Byte round-trip failure.")
            total+=len(tokens)
        return {"tokens":total,"actual_vocab_size":256+len(rules),"lossless_roundtrip":True}
    out={"method":"small_byte_bpe_public_development_pilot","vocabulary_budget":vocab_size,
         "aligned_train_records_per_language":len(train_rows),"aligned_validation_records_per_language":len(test_rows),
         "train_ids":[r["id"] for r in train_rows],"validation_ids":[r["id"] for r in test_rows],
         "separate":{lang:measure(lang,rules) for lang,rules in own.items()},
         "shared":{lang:measure(lang,shared) for lang in LANGS},
         "neural_model_trained":False,"independent_evaluation":False,"semantic_equivalence_verified":False,
         "limitations":["Small public corpus and vocabulary budget; not representative of large multilingual pretrained tokenizers.",
                        "Shared tokenizer sees three times as many aligned language strings; its vocabulary budget is shared.",
                        "Tokenization is lossless byte encoding, not language comprehension."] }
    if external_tokenizers:
        out["existing_tokenizers"]={name:{lang:sum(len(fn(s)) for s in ts) for lang,ts in test_text.items()} for name,fn in external_tokenizers.items()}
    return out
