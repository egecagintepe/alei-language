"""Progressive Living Language lessons; exercises are not proficiency certification."""
from collections import defaultdict
import random
from .academy import LESSONS,lesson as source_lesson
from .lexicon import normalize
from .l18_data import lexical_rows,text_rows,practice_rows
from .l18_lexicon import candidates,PROFILE

DOMAIN_TITLES={
 "family":"Aile ve akrabalık","food":"Yemek ve içecek","home":"Ev ve temizlik",
 "clothing":"Giyim","transport":"Ulaşım","health":"Sağlık ve ihtiyaçlar",
 "time":"Takvim ve mevsimler","nature":"Doğa","objects":"Günlük nesneler",
 "work":"İş hayatı","digital":"Dijital yaşam","emotion":"Duygular",
 "action":"Gündelik eylemler","society":"Toplum ve seyahat","sensory":"Duyusal deneyim"}
GOALS={
 "family":"Akrabalık adlarını ve ri ile sahipliği kullan.",
 "food":"Yiyecek/içecek nesnelerini palen, tumen ve naelen ile ayır.",
 "home":"Mekân, ev eşyası ve temizlik eylemlerini anlat.",
 "clothing":"Giysi seç, sıfat ve nesne işaretini tanı.",
 "transport":"Araç ve varış yeri ifadelerini ayır.",
 "health":"Belirtileri ve ihtiyaçları anlat; dil alıştırması, tıbbi tavsiye değil.",
 "time":"Süre ile takvim dönemi arasındaki farkı tanı.",
 "nature":"Doğal çevreyi betimle.",
 "objects":"Günlük araçlar ve işlevlerini tanı.",
 "work":"Plan, proje, toplantı ve belge hakkında konuş.",
 "digital":"Veri, parola, ağ ve dosya hakkında açık ifadeler kur.",
 "emotion":"İnce duyguları ve kişiler arası ihtiyaçları ayır.",
 "action":"Sekiz yeni fiili seçili nesne çerçeveleriyle kullan.",
 "society":"Kurum ve toplumsal kavramları tanı.",
 "sensory":"Duyu ve algılanan nitelik arasındaki ayrımı öğren."
}
def curriculum():
    lessons=[]
    for key,(title,nums) in LESSONS.items():
        lessons.append({"id":"source-"+key,"stage":"foundation","title_tr":title,
                        "count":len(nums),"authority":"source_attested"})
    for domain,title in DOMAIN_TITLES.items():
        lessons.append({"id":"vocab-"+domain,"stage":"vocabulary","title_tr":title,
                        "goal_tr":GOALS[domain],"count":8,"authority":"experimental"})
    groups=defaultdict(list)
    for r in text_rows(): groups[r["group"]].append(r)
    for group,rs in groups.items():
        lessons.append({"id":"text-"+group,"stage":"conversation" if rs[0]["genre"]=="dialogue" else "extended_reading",
                        "title_tr":rs[0]["title_tr"],"count":len(rs),"authority":"experimental"})
    return {"profile":PROFILE,"lessons":lessons,"stages":["foundation","vocabulary","conversation","extended_reading"],
            "lesson_count":len(lessons),"certified_level":False,"independent_validation":False}

def lesson(ident,direction="tr-to-alei",reveal=False):
    if direction not in {"tr-to-alei","en-to-alei","alei-to-tr","alei-to-en"}:
        raise ValueError("Unknown learning direction.")
    meta=next((x for x in curriculum()["lessons"] if x["id"]==ident),None)
    if meta is None: raise ValueError("Unknown lesson.")
    if ident.startswith("source-"):
        if direction not in {"tr-to-alei","alei-to-tr"}:
            raise ValueError("English source translations are not available for foundation lessons.")
        data=source_lesson(ident[7:],direction,reveal)
        return {"lesson":meta,"direction":direction,"examples":[{**x,"id":str(x["number"])} for x in data["examples"]],
                "answers_revealed":reveal,"certified":False}
    domain=ident[6:] if ident.startswith("vocab-") else None
    if domain:
        rs=[r for r in lexical_rows() if r["domain"]==domain]
        exercise=[r for r in practice_rows() if r["domain"]==domain]
        lex=[{"id":r["id"],"form":r["form"],"tr":r["gloss_tr"],"en":r["gloss_en"],"definition_tr":r["definition_tr"]} for r in candidates() if r["domain"]==domain]
    else:
        rs=[r for r in text_rows() if r["group"]==ident[5:]]
        exercise=rs
        lex=[]
    def item(r):
        values={"alei":r["alei"],"tr":r["intent_tr"],"en":r["intent_en"]}
        src,dst=direction.split("-to-")
        x={"id":r["id"],"prompt":values[src],"speaker":r.get("speaker"),"authority":"experimental"}
        if reveal: x["source_answer"]=values[dst]
        return x
    return {"lesson":meta,"direction":direction,"vocabulary":lex,
            "examples":[item(r) for r in rs],"practice":[item(r) for r in exercise],
            "answers_revealed":reveal,"certified":False,"independent_validation":False}

def quiz(ident,direction="tr-to-alei",count=8,seed=0):
    if type(count) is not int or not 1<=count<=30 or type(seed) is not int:
        raise ValueError("Invalid quiz count or seed.")
    data=lesson(ident,direction,False)
    pool=data.get("practice",data["examples"])
    questions=random.Random(seed).sample(pool,min(count,len(pool)))
    return {"lesson":ident,"direction":direction,"seed":seed,"questions":questions,
            "answer_key_included":False,"certified":False}

def check(ident,question_id,answer,direction="tr-to-alei"):
    if not isinstance(answer,str) or len(answer)>4096: raise ValueError("Expected bounded answer.")
    data=lesson(ident,direction,True)
    item=next((x for x in data["examples"]+data.get("practice",[]) if x["id"]==question_id),None)
    if item is None: raise ValueError("Question not in lesson.")
    clean=lambda s:" ".join(normalize(s).split())
    return {"exact_reference_match":clean(answer)==clean(item["source_answer"]),
            "reference_answer":item["source_answer"],"semantic_correctness":"not_evaluated",
            "other_valid_answers_possible":True,"certified":False}
