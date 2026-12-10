import argparse,json,sys
from .lexicon import lookup
from .morphology import analyze
from .transparent_semantics import parse
from .audit import validate
from .grammar import parse_clause, parse_sentence, parse_alei
from .corpus_review import corpus_review_report
from .learning import make_practice
from .phonology import phonology_profile
from .surface_cost import surface_cost_report
from .numerals import number_report
from .l9_lexicon import candidate_report, inspect_candidate
from .l9_profile import encode_message, profile_report
from .l10_grammar import encode_message as encode_l10, report as report_l10
from .l10_bench import development_report
from .academy import curriculum, lesson, check_answer
from .l12_lexicon import audit as l12_audit
from .l12_grammar import encode as l12_encode, report as l12_report
from .l12_data import dataset_report as l12_dataset
from .l13_grammar import report as l13_report, encode as l13_encode
from .l13_math import report as math_report
from .l13_discourse import inspect as discourse_inspect
from .l13_data import coverage as l13_coverage, dataset as l13_dataset
from .l14_lexicon import audit as l14_audit
from .l14_quantity import quantity as l14_quantity, spoken_math as l14_spoken_math
from .l14_expression import report as l14_expression
from .l15_language import report as l15_language
from .l15_science import report as l15_science
from .l15_lexicon import audit as l15_lexicon
from .l16_grammar import report as l16_message, inventory_report as l16_inventory
from .l16_lexicon import audit as l16_lexicon, review as l16_review, inspect as l16_lookup
from .l16_data import check_corpus as l16_corpus, dataset as l16_dataset
from .l17_scope import report as l17_scope
from .l17_numbers import report as l17_number
from .l17_science import report as l17_science, equation as l17_equation
from .l17_discourse import inspect as l17_discourse
from .l17_review import report as l17_review
from .l17_data import check as l17_corpus, dataset as l17_dataset
from .l18_lexicon import message as l18_message, audit as l18_lexicon, search as l18_dictionary, pronunciation as l18_pronunciation
from .l18_data import check as l18_corpus, dataset as l18_dataset
from . import l19_bench, l19_transmission, l19_data, l19_language
from .l18_academy import curriculum as l18_academy, lesson as l18_lesson, quiz as l18_quiz, check as l18_check
from .bench import packet as bench_packet, score_file as bench_score_file
from .transmission import encoder_packet, decoder_packet, TRANSMISSION_IDS
from pathlib import Path

def main():
    p=argparse.ArgumentParser(prog='alei'); sub=p.add_subparsers(dest='command',required=True)
    sub.add_parser('validate')
    sub.add_parser('l19-baseline',help='Measured deterministic typed-field benchmark')
    sub.add_parser('l19-reference',help='Pinned language reference without benchmark gold')
    cmp19=sub.add_parser('l19-compare',help='Score three languages on identical paired cohort')
    cmp19.add_argument('responses')
    cmp19.add_argument('--custodian-cases')
    sub.add_parser('l19-cost',help='Paired descriptive surface cost')
    sub.add_parser('l19-robustness',help='Controlled perturbation experiment')
    sub.add_parser('l19-data',help='Quarantined and group-disjoint development splits')
    sub.add_parser('l19-scope-cost',help='Compare full-AST-equivalent scope notations')
    overlap19=sub.add_parser('l19-custodian-overlap',help='Check private cases against public surfaces')
    overlap19.add_argument('file')
    sub.add_parser('l19-retrieval-baseline',help='Exact retrieval on public development validation')
    ret19=sub.add_parser('l19-retrieve',help='Exact reference retrieval, not general translation')
    ret19.add_argument('text')
    ret19.add_argument('--source',choices=('alei','tr','en'),default='tr')
    ret19.add_argument('--target',choices=('alei','tr','en'),default='alei')
    gen19=sub.add_parser('l19-construct',help='Generate Alei from explicit bounded clause contract')
    gen19.add_argument('file')
    for name in ('l19-packet','l19-score','l19-encoder','l19-decoder','l19-transmission-score'):
        command=sub.add_parser(name)
        command.add_argument('--custodian-cases',help='External case JSONL kept outside public repository')
        if name in ('l19-packet','l19-score'):
            command.add_argument('--language',choices=('alei','tr','en'),default='alei')
            command.add_argument('--paired',action='store_true')
        if name in ('l19-encoder','l19-decoder','l19-transmission-score'):
            command.add_argument('--source',choices=('alei','tr','en'),default='tr')
            command.add_argument('--target',choices=('alei','tr','en'),default='alei')
        if name=='l19-score': command.add_argument('responses')
        if name in ('l19-decoder','l19-transmission-score'): command.add_argument('encoder')
        if name=='l19-transmission-score':
            command.add_argument('decoder')
            command.add_argument('--adjudicated')
    l18=sub.add_parser('l18-message',help='Living Language extended grammar')
    l18.add_argument('text')
    sub.add_parser('l18-lexicon',help='Audit everyday vocabulary proposals')
    dict18=sub.add_parser('l18-dictionary',help='Search Alei, Turkish and English labels')
    dict18.add_argument('query')
    dict18.add_argument('--language',choices=('all','alei','tr','en'),default='all')
    dict18.add_argument('--official-only',action='store_true')
    dict18.add_argument('--limit',type=int,default=30)
    pron18=sub.add_parser('l18-pronunciation',help='Predicted written vowel nuclei and stress')
    pron18.add_argument('word')
    sub.add_parser('l18-corpus',help='Validate living compositions and controlled exercises')
    sub.add_parser('l18-dataset',help='Combined open development corpus')
    sub.add_parser('l18-academy',help='Progressive 36-lesson curriculum')
    lesson18=sub.add_parser('l18-lesson',help='Read learning material')
    lesson18.add_argument('lesson')
    lesson18.add_argument('--direction',default='tr-to-alei')
    lesson18.add_argument('--reveal',action='store_true')
    quiz18=sub.add_parser('l18-quiz',help='Create a seeded quiz without answers')
    quiz18.add_argument('lesson')
    quiz18.add_argument('--direction',default='tr-to-alei')
    quiz18.add_argument('--count',type=int,default=8)
    quiz18.add_argument('--seed',type=int,default=0)
    check18=sub.add_parser('l18-check',help='Compare answer with reference, not semantic grading')
    check18.add_argument('lesson')
    check18.add_argument('question')
    check18.add_argument('answer')
    check18.add_argument('--direction',default='tr-to-alei')
    s17=sub.add_parser('l17-message',help='Experimental spoken scope and unified clause extensions')
    s17.add_argument('text')
    n17=sub.add_parser('l17-number',help='Exact large numbers and opaque digit IDs')
    n17.add_argument('text')
    n17.add_argument('--direction',choices=('encode','decode'),default='decode')
    n17.add_argument('--kind',choices=('number','identifier'),default='number')
    u17=sub.add_parser('l17-science',help='Proposed spoken units and exact conversions')
    u17.add_argument('text')
    u17.add_argument('--to',dest='target')
    e17=sub.add_parser('l17-equation',help='Dimension-checked explicit equations')
    e17.add_argument('name')
    e17.add_argument('left')
    e17.add_argument('right')
    d17=sub.add_parser('l17-discourse',help='Inspect caller-supplied earlier-turn links')
    d17.add_argument('file')
    sub.add_parser('l17-review',help='Full root and historical gap proposal review')
    sub.add_parser('l17-corpus',help='Check written and spoken minimal pairs')
    sub.add_parser('l17-dataset',help='Combined open-development export')
    civ=sub.add_parser('l16-message',help='Productive experimental civilization grammar')
    civ.add_argument('text')
    sub.add_parser('l16-inventory',help='Vocabulary and selected predicate frames')
    sub.add_parser('l16-lexicon',help='Modern candidate registry audit')
    sub.add_parser('l16-review',help='Owner decision queue; no adoption')
    term=sub.add_parser('l16-lookup',help='Inspect canonical and experimental lexical provenance')
    term.add_argument('text')
    sub.add_parser('l16-corpus',help='Check L16 composition syntax and normalized AST stability')
    sub.add_parser('l16-dataset',help='Combined open development corpus with provenance')
    l15=sub.add_parser('l15-message',help='Integrated experimental propositions and pragmatic expressions')
    l15.add_argument('text')
    sci15=sub.add_parser('l15-science',help='Exact scientific quantities with explicit unit symbols')
    sci15.add_argument('text')
    sci15.add_argument('--to',dest='target')
    sub.add_parser('l15-lexicon',help='Modern candidate and written confusability review')
    e14=sub.add_parser('l14-expression',help='Experimental human states and modern predicates')
    e14.add_argument('text')
    sub.add_parser('l14-lexicon',help='Audit modern vocabulary and previous proposals')
    q14=sub.add_parser('l14-quantity',help='Experimental spoken quantity and ordinal phrase')
    q14.add_argument('text')
    m14=sub.add_parser('l14-math',help='Experimental spoken unsigned arithmetic')
    m14.add_argument('text')
    sub.add_parser('l13-coverage',help='Targeted vocabulary triage')
    sub.add_parser('l13-dataset',help='Open development corpus and duplicate surface audit')
    unified=sub.add_parser('l13-message',help='Experimental combined grammar core')
    unified.add_argument('text')
    unified.add_argument('--direction',choices=('encode','decode'),default='decode')
    mathematics=sub.add_parser('l13-math',help='Experimental exact symbolic arithmetic')
    mathematics.add_argument('text')
    discourse=sub.add_parser('l13-discourse',help='Inspect explicitly labelled multi-turn references')
    discourse.add_argument('file')
    sub.add_parser('l12-lexicon',help='Audit experimental scientific and daily vocabulary')
    sub.add_parser('l12-dataset',help='Source-separated development data, not a training release')
    deep=sub.add_parser('l12-message',help='Experimental noun phrases, adjuncts and nested complements')
    deep.add_argument('text')
    deep.add_argument('--direction',choices=('encode','decode'),default='decode')
    sub.add_parser('bench-packet',help='Export open development questions without reference answers')
    sub.add_parser('bench-encoder',help='Export source intentions for a separate encoder session')
    decoder=sub.add_parser('bench-decoder',help='Export only encoder Alei text for a separate decoder session')
    decoder.add_argument('encoder_file')
    bench=sub.add_parser('bench-score',help='Score a JSON response list against public development references')
    bench.add_argument('response_file')
    bench.add_argument('--transmission',action='store_true',help='Score the 17-case transmission cohort only')
    l10=sub.add_parser('l10-message',help='Experimental compositional clauses and scope')
    l10.add_argument('text')
    l10.add_argument('--bindings',help='JSON map of external role labels, not inferred identities')
    l10.add_argument('--direction',choices=('encode','decode'),default='decode')
    sub.add_parser('l10-bench',help='Open development syntax roundtrip checks, not independent evaluation')
    academy=sub.add_parser('academy',help='Source-backed beginner lessons')
    academy.add_argument('lesson_id',nargs='?')
    academy.add_argument('--direction',choices=('tr-to-alei','alei-to-tr'),default='tr-to-alei')
    academy.add_argument('--reveal',action='store_true')
    academy.add_argument('--number',type=int)
    academy.add_argument('--answer')
    candidates=sub.add_parser('l9-lexicon',help='Audit experimental vocabulary (not official lookup)')
    candidates.add_argument('form',nargs='?')
    profile=sub.add_parser('l9-message',help='Experimental bounded human-agent message profile')
    profile.add_argument('text',help='Alei message or JSON object in encode mode')
    profile.add_argument('--direction',choices=('encode','decode'),default='decode')
    numbers=sub.add_parser('number',help='Exact numeral conversion within the supported v1.0 §4.10 subset')
    numbers.add_argument('text')
    numbers.add_argument('--direction',choices=('encode','decode'),default='encode')
    numbers.add_argument('--version',choices=('1.0','1.1.0','current'),default='1.1.0')
    sub.add_parser('surface-cost',help='Descriptive text-size baseline for the open source corpus (not a compression benchmark)')
    review=sub.add_parser('audit-examples',help='Read-only source-backed assistant review of the 101 attested examples')
    review.add_argument('--number',type=int,help='Select example 1–101')
    phonology=sub.add_parser('phonology',help='Word-level vowel nuclei and predicted stress (not an IPA transcriber)')
    phonology.add_argument('text')
    phonology.add_argument('--version',choices=('1.0','1.1.0','current'),default='1.1.0')
    practice=sub.add_parser('practice',help='Source-backed Alei self-study exercises (not certification)')
    practice.add_argument('--count',type=int,default=5)
    practice.add_argument('--seed',type=int,default=0)
    practice.add_argument('--direction',choices=('alei-to-tr','tr-to-alei'),default='alei-to-tr')
    practice.add_argument('--reveal',action='store_true',help='Include source answers and review notes')
    practice.add_argument('--include-contextual',action='store_true')
    for name in ('lookup','analyze','parse-semantic','parse-clause','parse-sentence','parse-ast'):
        q=sub.add_parser(name); q.add_argument('text')
        if name!='parse-semantic':
            q.add_argument('--version',choices=('1.0','1.1.0','current'),default='1.0',help='Language version (default: 1.0 for compatibility)')
        if name=='parse-ast':
            q.add_argument('--mode',choices=('standard','experimental','l6'),default='standard',help='Grammar parser: standard (default), legacy experimental, or isolated experimental L6; L6 is NOT owner-adopted grammar')
    args=p.parse_args()
    try:
        if args.command=='validate': result=validate()
        elif args.command=='l19-baseline': result=l19_bench.baseline()
        elif args.command=='l19-reference': result=l19_bench.reference_packet()
        elif args.command=='l19-compare': result=l19_bench.compare_channels(l19_bench.cases(args.custodian_cases,external=True) if args.custodian_cases else l19_bench.cases(),json.loads(Path(args.responses).read_text(encoding='utf-8')))
        elif args.command=='l19-cost': result=l19_bench.costs()
        elif args.command=='l19-robustness': result=l19_language.robustness()
        elif args.command=='l19-data': result=l19_data.prepare()
        elif args.command=='l19-scope-cost': result=l19_language.scope_cost()
        elif args.command=='l19-custodian-overlap': result=l19_data.custodian_overlap(l19_bench.cases(args.file,external=True))
        elif args.command=='l19-retrieval-baseline': result=l19_data.retrieval_baseline()
        elif args.command=='l19-retrieve': result=l19_data.retrieve(args.text,args.source,args.target)
        elif args.command=='l19-construct': result=l19_language.construct(json.loads(Path(args.file).read_text(encoding='utf-8')))
        elif args.command in ('l19-packet','l19-score','l19-encoder','l19-decoder','l19-transmission-score'):
            rows=l19_bench.cases(args.custodian_cases,external=True) if args.custodian_cases else l19_bench.cases()
            load=lambda path:json.loads(Path(path).read_text(encoding='utf-8'))
            if args.command=='l19-packet': result=l19_bench.packet(rows,args.language,args.paired)
            elif args.command=='l19-score':
                selected=rows if args.language=='alei' and not args.paired else [r for r in rows if r.get('paired_cost_eligible')]
                result=l19_bench.score(selected,load(args.responses))
            elif args.command=='l19-encoder': result=l19_transmission.encoder_packet(rows,args.source,args.target)
            elif args.command=='l19-decoder': result=l19_transmission.decoder_packet(rows,load(args.encoder),args.source,args.target)
            else: result=l19_transmission.transmission_score(rows,load(args.encoder),load(args.decoder),load(args.adjudicated) if args.adjudicated else None,args.source,args.target)
        elif args.command=='l18-message': result=l18_message(args.text)
        elif args.command=='l18-lexicon': result=l18_lexicon()
        elif args.command=='l18-dictionary': result=l18_dictionary(args.query,args.language,not args.official_only,args.limit)
        elif args.command=='l18-pronunciation': result=l18_pronunciation(args.word)
        elif args.command=='l18-corpus': result=l18_corpus()
        elif args.command=='l18-dataset': result=l18_dataset()
        elif args.command=='l18-academy': result=l18_academy()
        elif args.command=='l18-lesson': result=l18_lesson(args.lesson,args.direction,args.reveal)
        elif args.command=='l18-quiz': result=l18_quiz(args.lesson,args.direction,args.count,args.seed)
        elif args.command=='l18-check': result=l18_check(args.lesson,args.question,args.answer,args.direction)
        elif args.command=='l17-message': result=l17_scope(args.text)
        elif args.command=='l17-number': result=l17_number(args.text,args.direction,args.kind)
        elif args.command=='l17-science': result=l17_science(args.text,args.target)
        elif args.command=='l17-equation': result=l17_equation(args.name,args.left,args.right)
        elif args.command=='l17-discourse': result=l17_discourse(json.loads(Path(args.file).read_text(encoding='utf-8')))
        elif args.command=='l17-review': result=l17_review()
        elif args.command=='l17-corpus': result=l17_corpus()
        elif args.command=='l17-dataset': result=l17_dataset()
        elif args.command=='l16-message': result=l16_message(args.text)
        elif args.command=='l16-inventory': result=l16_inventory()
        elif args.command=='l16-lexicon': result=l16_lexicon()
        elif args.command=='l16-review': result=l16_review()
        elif args.command=='l16-lookup': result=l16_lookup(args.text)
        elif args.command=='l16-corpus': result=l16_corpus()
        elif args.command=='l16-dataset': result=l16_dataset()
        elif args.command=='l15-message': result=l15_language(args.text)
        elif args.command=='l15-science': result=l15_science(args.text,args.target)
        elif args.command=='l15-lexicon': result=l15_lexicon()
        elif args.command=='l14-expression': result=l14_expression(args.text)
        elif args.command=='l14-lexicon': result=l14_audit()
        elif args.command=='l14-quantity': result=l14_quantity(args.text)
        elif args.command=='l14-math': result=l14_spoken_math(args.text)
        elif args.command=='l13-coverage': result=l13_coverage()
        elif args.command=='l13-dataset': result=l13_dataset()
        elif args.command=='l13-message': result=l13_report(l13_encode(json.loads(args.text))) if args.direction=='encode' else l13_report(args.text)
        elif args.command=='l13-math': result=math_report(args.text)
        elif args.command=='l13-discourse': result=discourse_inspect(json.loads(Path(args.file).read_text(encoding='utf-8')))
        elif args.command=='l12-lexicon': result=l12_audit()
        elif args.command=='l12-dataset': result=l12_dataset()
        elif args.command=='l12-message': result=l12_report(l12_encode(json.loads(args.text))) if args.direction=='encode' else l12_report(args.text)
        elif args.command=='bench-packet': result=bench_packet()
        elif args.command=='bench-encoder': result=encoder_packet()
        elif args.command=='bench-decoder': result=decoder_packet(json.loads(Path(args.encoder_file).read_text(encoding='utf-8')))
        elif args.command=='bench-score': result=bench_score_file(args.response_file,case_ids=TRANSMISSION_IDS if args.transmission else None)
        elif args.command=='l10-message':
            text=encode_l10(json.loads(args.text)) if args.direction=='encode' else args.text
            result=report_l10(text,bindings=json.loads(args.bindings) if args.bindings is not None else None)
        elif args.command=='l10-bench': result=development_report()
        elif args.command=='academy':
            if args.answer is not None or args.number is not None:
                if args.lesson_id is None or args.number is None or args.answer is None:
                    raise ValueError('Answer check requires lesson_id, --number and --answer.')
                result=check_answer(args.lesson_id,args.number,args.answer,args.direction)
            else: result=lesson(args.lesson_id,args.direction,args.reveal) if args.lesson_id else curriculum()
        elif args.command=='l9-lexicon': result=inspect_candidate(args.form) if args.form is not None else candidate_report()
        elif args.command=='l9-message': result=profile_report(encode_message(json.loads(args.text))) if args.direction=='encode' else profile_report(args.text)
        elif args.command=='number': result=number_report(args.text,direction=args.direction,version=args.version)
        elif args.command=='surface-cost': result=surface_cost_report()
        elif args.command=='audit-examples': result=corpus_review_report(number=args.number)
        elif args.command=='practice': result=make_practice(count=args.count,seed=args.seed,direction=args.direction,reveal=args.reveal,include_contextual=args.include_contextual)
        elif args.command=='phonology': result=phonology_profile(args.text,version=args.version)
        elif args.command=='parse-semantic': result=parse(args.text)
        elif args.command=='lookup': result=lookup(args.text,version=args.version)
        elif args.command=='analyze': result=analyze(args.text,version=args.version)
        elif args.command=='parse-clause': result=parse_clause(args.text,version=args.version)
        elif args.command=='parse-ast': result=parse_alei(args.text,version=args.version,mode=args.mode).to_dict()
        else: result=parse_sentence(args.text,version=args.version)
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except (ValueError,OSError) as e: print(str(e),file=sys.stderr); return 1
    return 0
if __name__=='__main__': raise SystemExit(main())
