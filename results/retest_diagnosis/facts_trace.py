import json,sys,re,tomllib,csv,collections
from pathlib import Path
sys.path.insert(0,'/home/claude/local-ai-research-assistant')

def fact_pattern(term): return re.compile(rf"(?<!\w){re.escape(term)}s?(?!\w)", re.IGNORECASE)
def report_body(r):
    l=r.split("\n## Sources",1)[0].splitlines()
    return "\n".join(l[1:] if l and l[0].startswith("# ") else l)
Q={q['id']:q for q in tomllib.load(open('evals/bench_test_questions.toml','rb'))['question']}
root=Path('results/retest_diagnosis_raw')
rows=[]
for ev in sorted(root.glob('eval-*')):
    for rd in sorted(p for p in ev.iterdir() if p.is_dir()):
        q,mode,run=rd.name.rsplit('_',2)
        if q not in Q: continue
        rep=(rd/'report.md').read_text(encoding='utf-8') if (rd/'report.md').exists() else ''
        ref=json.loads((rd/'referee.json').read_text()) if (rd/'referee.json').exists() else None
        srcs=json.loads((rd/'sources.json').read_text()) if (rd/'sources.json').exists() else []
        srctext=' '.join((s.get('full_content') or '')+' '+(s.get('snippet') or '') for s in srcs)
        # pages index first_200 not enough; rely on sources
        body=report_body(rep)
        sup=[s['raw'] for s in ref['statements'] if s['verdict']=='supported'] if ref else []
        allst={s['raw']:s['verdict'] for s in ref['statements']} if ref else {}
        for gi,g in enumerate(Q[q]['expect']):
            m=lambda t:any(fact_pattern(x).search(t) for x in g)
            if any(m(s) for s in sup): c='hit'
            elif m(body):
                vs=[v for r,v in allst.items() if m(r)]
                c='in_report_rejected:'+(','.join(sorted(set(vs))) or 'not_a_statement')
            elif m(srctext): c='in_sources_not_written'
            else: c='not_in_sources'
            rows.append(dict(eval=ev.name,q=q,mode=mode,group=gi,cat=c,nsrc=len(srcs),srcchars=len(srctext),report=bool(rep)))
csv.DictWriter(open('results/retest_diagnosis/groups.csv','w'),rows[0].keys()).writerows(rows)
cnt=collections.Counter((r['eval'][-6:],r['mode'],r['cat'].split(':')[0]) for r in rows)
tot=collections.Counter((r['eval'][-6:],r['mode']) for r in rows)
for k in sorted(cnt): print(k, cnt[k], f"{cnt[k]/tot[k[:2]]:.0%}")
print(collections.Counter(r['cat'] for r in rows if r['cat'].startswith('in_report')))
