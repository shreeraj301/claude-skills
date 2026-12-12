"""Render local Markdown, CSV and self-contained HTML from verified JSON."""
import argparse
from collections import Counter
import csv
import html
import json
from pathlib import Path

CSS="""body{font:16px/1.6 system-ui,sans-serif;margin:0;padding:clamp(20px,6vw,75px);background:#f5f3ee;color:#121826}main{max-width:58rem;margin:auto}h1{font-size:clamp(2rem,6vw,3.8rem);line-height:1.04;margin:.6em 0}.eyebrow,.count,summary,code{font-family:ui-monospace,monospace}summary{cursor:pointer;font-weight:600}.count,article,aside{border:1px solid #8a93a6;padding:1rem;margin:1rem 0}blockquote{margin:1rem 0;padding:.25rem .8rem;border-left:3px solid #1f4fd8}.verbatim{color:inherit;text-decoration:underline #1f4fd8 2px;text-underline-offset:.22em}.para{text-decoration:underline wavy #596479 1px;text-underline-offset:.22em}.fail{text-decoration:line-through}.review{border-bottom:1px dashed #8a93a6}.original{white-space:pre-wrap;overflow-wrap:anywhere}pre{white-space:pre-wrap}a{color:#1f4fd8}::selection{background:#1f4fd8;color:white}"""
DISCLAIMER='Private verification evidence. Quote publicly only with participant permission. Transcript match is not an audio check, thematic validity, or study representativeness.'
CSP="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"

def e(s): return html.escape(str(s),quote=True)
def md(s): return ''.join('\\'+c if c in r'\`*_{}[]()#+-.!|>' else c for c in str(s)).replace('<','&lt;').replace('&lt;script','&lt;script')
def location(q):
    m=q.get('match') or {}
    pid=m.get('participant') or q.get('participant') or 'Speaker unverified'
    where=m.get('timestamp') or ('line '+str(m['line']) if m.get('line') else 'location unverified')
    return pid+' · '+where+(' · '+m['source'] if m.get('source') else '')
def html_page(title,body,example=False):
    banner='<aside><strong>Synthetic fixture</strong> · Not participant research or a launch result.</aside>' if example else ''
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta http-equiv="Content-Security-Policy" content="{e(CSP)}"><title>{e(title)} | receipts</title><style>{CSS}</style></head><body><main>'
            f'<p class="eyebrow">RECEIPTS / SOURCE CHECK</p><h1>{e(title)}</h1>{banner}{body}<aside>{e(DISCLAIMER)}</aside></main></body></html>\n')
def proof_counts(result):
    quotes=result['excerpts']
    code=Counter(c for q in quotes for c in q['codes'])
    styles=Counter(q.get('match_mode') for q in quotes if q['status']=='PASS')
    claims=result.get('claims',[]); fs=result.get('findings',[])
    return {
        'Quotes checked':len(quotes),'Verbatim (literal, continuous)':sum(q['status']=='PASS' and q['match_mode']=='exact' and not q.get('ellipsis') for q in quotes),
        'Literal with disclosed omissions':sum(q['status']=='PASS' and q['match_mode']=='exact' and q.get('ellipsis',False) for q in quotes),
        'Normalized':styles['normalized'],'Clean verbatim':styles['clean'],'Paraphrased':code['PARAPHRASED'],
        'Not found':code['NOT_FOUND'],'Interviewer quoted':code['INTERVIEWER_QUOTED'],
        'Vague quantifiers':sum('VAGUE_QUANTIFIER' in x['codes'] for x in (claims if result['mode']=='audit' else fs)),
        'Human context checks':sum(bool(q['warnings']) for q in quotes),
    }|({'Findings':len(fs),'Structurally passed':sum(f['status']=='PASS' for f in fs),'Counts verified':f"{sum(not {'COUNT_MISMATCH','QUANTIFIER_MISMATCH','PERCENT_SMALL_N','VAGUE_QUANTIFIER','DENOMINATOR_UNVERIFIED','EVIDENCE_UNVERIFIED','OUTSIDE_SEGMENT','EVIDENCE_CODE_MISMATCH'}&set(f['codes']) for f in fs)} of {len(fs)}"} if result['mode']=='findings' else {})
def status(q):
    verdict=q['status']
    if verdict=='PASS': verdict+=' '+str(q.get('match_mode',''))
    if q.get('ellipsis'): verdict+=' (omissions)'
    extras=q.get('codes',[])+q.get('warnings',[])
    return verdict+(' · '+', '.join(extras) if extras else '')
def details(q, context):
    diff=q.get('diff',[])
    match=q.get('match')
    return f'<details><summary>{e(q["id"])} · {e(location(q))} · {e(status(q))}</summary><blockquote>{e(q["quote"])}</blockquote>'+(
        f'<p>Source turn</p><pre>{e(match["text"])}</pre>' if context and match else '')+(
        f'<p>Word diff (− source / + summary)</p><pre>{e(" ".join(diff))}</pre>' if context and diff else '')+'</details>'
def warnings(result):
    ws=result.get('corpus_warnings',[])
    return '\n## Input warnings\n\n'+'\n'.join('- '+md(x) for x in ws)+'\n' if ws else ''
def protective(value):
    if not isinstance(value,str): return value
    return "'"+value if value.lstrip().startswith(('=','+','-','@','\t','\r')) else value
def report(result,out, *, example=False, context=True):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    counts=proof_counts(result)
    sample='**Synthetic fixture, not participant research.**\n\n' if example else ''
    header=sample+' · '.join(f'{k}: {v}' for k,v in counts.items())+'\n\n'
    banner='<p class="count">'+ ' · '.join(f'{e(k)}: {e(v)}' for k,v in counts.items())+'</p>'
    disclosure='Clean verbatim enabled. Filler/artifact removals are disclosed separately from literal matches.\n\n' if result.get('clean_verbatim') else ''
    if result.get('redacted_view'): disclosure+='Redacted view of previously checked text. Redacted copy is not a new verified transcript.\n\n'
    excerpts=result['excerpts']
    if result['mode']=='audit':
        joined=[]; cursor=0
        for q in excerpts:
            left,right=q['offset']
            joined.append(e(result['summary'][cursor:left]))
            klass='verbatim' if q['status']=='PASS' else 'para' if 'PARAPHRASED' in q['codes'] else 'review' if q['status']=='UNVERIFIED' else 'fail'
            joined.append(f'<a class="{klass}" href="#{e(q["id"])}" title="{e(status(q))}">{e(result["summary"][left:right])}</a>')
            cursor=right
        joined.append(e(result['summary'][cursor:]))
        checks=result.get('claims',[])
        claims='<ul>'+''.join(f'<li>{e(x["claim"])} <strong>{e(", ".join(x["codes"]) or "count matched")}</strong></li>' for x in checks)+'</ul>'
        body=banner+f'<p>{e(disclosure)}</p><article class="original">{"".join(joined)}</article><h2>Quote checks</h2>'+''.join(f'<article id="{e(q["id"])}">{details(q,context)}</article>' for q in excerpts)+'<h2>Count checks</h2>'+claims
        pages={'audit.html':html_page('Quote audit',body,example),
               'audit-report.md':'# Quote audit\n\n'+header+disclosure+'\n'.join(f'- {md(q["id"])} · {md(location(q))} · {md(status(q))}' for q in excerpts)+
               '\n\n## Count checks\n\n'+'\n'.join(f'- {md(x["claim"])}: {md(", ".join(x["codes"]) or "count matched")}' for x in checks)+warnings(result)+'\n'+DISCLAIMER+'\n'}
    else:
        by_id={q['id']:q for q in excerpts}
        summary='# Verified findings\n\n'+header+disclosure
        body=banner+f'<p>{e(disclosure)}</p>'
        sections=[('Key findings', lambda f: f.get('section','key')=='key'),('Signals to watch',lambda f:f.get('section')=='signal')]
        for name,pick in sections:
            summary+=f'## {name}\n\n';body+=f'<h2>{e(name)}</h2>'
            for f in filter(pick,result['findings']):
                if f['status']=='FAIL': continue
                note='Human context check required' if f['status']=='REVIEW' else 'Structurally verified'
                summary+=f'### {md(f["claim"])}\n\n{f["n"]} of {f["N"]} · {note}\n\n'
                body+=f'<article><h3>{e(f["claim"])}</h3><p class="count">{f["n"]} of {f["N"]} · {note}</p>'
                for label,k in [('Support','evidence'),('Counter-evidence','counter_evidence')]:
                    refs=f.get(k,[])
                    if refs:
                        summary+=f'**{label}**\n\n'; body+=f'<h4>{label}</h4>'
                        for ident in refs:
                            q=by_id[ident]
                            summary+=f'- {md(location(q))} ({md(ident)}) · “{md(q["quote"])}”\n'
                            body+=details(q,context)
                        summary+='\n'
                if not f.get('counter_evidence'):
                    cs=f.get('counter_search',{})
                    search='None recorded after documented search. Terms: '+', '.join(cs.get('terms',[]))+'; codes: '+', '.join(cs.get('codes',[]))+'.'
                    summary+=md(search)+'\n\n';body+=f'<p>{e(search)}</p>'
                body+='</article>'
        failed=[f for f in result['findings'] if f['status']=='FAIL']
        summary+='## Open questions\n\n'+('Review failed findings in the verification report.' if failed else 'No failed findings in this input.')+'\n\n## Method\n\nQuotes are checked before synthesis. The verifier recounts distinct participants; someone still needs to review interpretation and counter-evidence coverage.\n\n'+DISCLAIMER+'\n'
        body+='<h2>Unresolved evidence</h2>'+''.join(f'<article>{details(q,context)}</article>' for q in excerpts if q['status']!='PASS' or q.get('warnings'))
        proof='# Verification report\n\n'+header+disclosure+'\n'.join(f'- {md(q["id"])} · {md(location(q))} · {md(status(q))}' for q in excerpts)+'\n\n## Findings\n\n'+'\n'.join(
            f'- {md(f["id"])} · {md(f["status"])} · {f["n"]} of {f["N"]} · {md(", ".join(f["codes"]+f["reviews"]))}' for f in result['findings'])+warnings(result)+(
            '\n\n## Rule scope\n\nR1 to R3: per quote above. R4: recount and quantifier checks. R5: context flags need a human. R6: recorded search/evidence only, not search completeness. R7: support floor. R8: measured header counts.\n\n'+DISCLAIMER+'\n')
        pages={'findings.md':summary,'receipts-report.md':proof,'receipts.html':html_page('Evidence & findings',body,example)}
    files=list(pages)+(['evidence.csv'] if result['mode']=='findings' else [])
    if any((out/name).exists() for name in files): raise FileExistsError('Output already exists; use a fresh output directory')
    for name,content in pages.items():
        with (out/name).open('x',encoding='utf-8') as f: f.write(content)
    if 'evidence.csv' in files:
        with (out/'evidence.csv').open('x',encoding='utf-8',newline='') as f:
            writer=csv.writer(f)
            writer.writerow(['id','participant','timestamp','line','source','topic codes','quote','verify status'])
            for q in excerpts:
                m=q.get('match') or {}
                writer.writerow(list(map(protective,[q['id'],m.get('participant',''),m.get('timestamp') or '',m.get('line',''),m.get('source',''),'; '.join(q.get('topic_codes',[])),q['quote'],status(q)])))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--verified',required=True);p.add_argument('--out',required=True);p.add_argument('--synthetic',action='store_true');p.add_argument('--omit-context',action='store_true')
    a=p.parse_args()
    try: report(json.loads(Path(a.verified).read_text(encoding='utf-8')),a.out,example=a.synthetic,context=not a.omit_context)
    except (KeyError,TypeError,ValueError,OSError) as e: p.error(str(e))
if __name__=='__main__': main()
