"""Deterministically verify quote provenance, audit text, and recount structured findings."""
import argparse
from collections import Counter
from difflib import SequenceMatcher, ndiff
import json
import hashlib
from pathlib import Path
import re
import unicodedata

from parse import time_ms, stamp, parse_files

PUNCT=str.maketrans({'’':"'",'‘':"'",'“':'"','”':'"'})
ARTIFACTS=re.compile(r'\s*(?:\[(?:inaudible|crosstalk|laughter|pause)\]|\((?:laughs|laughter|inaudible|crosstalk|pause)\))\s*',re.I)
FILLERS=re.compile(r'\b(?:u+m+|u+h+)\b[,.]?(?:\s+|$)',re.I)
OMIT=re.compile(r'\s*(?:\.{3}|…)\s*')
WORD=re.compile(r"\b[\w]+(?:['’][\w]+)*\b",re.UNICODE)
TURNING=re.compile(r"\b(?:but|although|except|not|until|unless|actually|never)\b",re.I)
NEG=re.compile(r"\b(?:not|never|no|neither|nor|nobody|without|unless|cannot)\b|\w+n['’]t\b",re.I)
QUANT=re.compile(r'\b(?:all|every|everyone|nobody|most|majority|many|several|some|a\s+few|few|often|usually|rarely|users|participants|people)\b',re.I)
COUNT=re.compile(r'(?<![\d.])(\d+)\s*(?:of|/)\s*(\d+)(?![\d.])',re.I)
PERCENT=re.compile(r'(\d+(?:\.\d+)?)\s*(?:%|\bpercent\b)',re.I)
SENTENCE=re.compile(r'[^.!?\n]+(?:[.!?](?=\s|$)|$)|[^\n]+',re.M)
QUOTE=re.compile(r'“([^”\n]+)”|"([^"\n]+)"|(?<!\w)‘([^’\n]+)’|(?<!\w)\'([^\n]+?)\'(?!\w)|^\s*>\s+(.+?)\s*$',re.M)

def normalize(s, style='normalized'):
    if style=='exact': return s
    s=unicodedata.normalize('NFKC',s).translate(PUNCT)
    if style=='clean':
        s=ARTIFACTS.sub(' ',s)
        s=FILLERS.sub(' ',s)
    return ' '.join(s.casefold().split())

def literal_positions(text, token):
    if not token: return []
    pat=re.escape(token)
    if token[0].isalnum(): pat=r'(?<!\w)'+pat
    if token[-1].isalnum(): pat+=r'(?!\w)'
    # An interior fragment of a contraction is not a standalone word.
    return [(m.start(), m.end()) for m in re.finditer(pat,text) if
            not (m.end()+1<len(text) and text[m.end()] in "'’" and text[m.end()+1].isalnum()) and
            not (m.start()>1 and text[m.start()-1] in "'’" and text[m.start()-2].isalnum())]

def spans_in(text, q):
    direct=literal_positions(text,q)
    if direct: return [[p] for p in direct],False
    pieces=OMIT.split(q)
    if len(pieces)<2 or any(len(WORD.findall(p))<4 for p in pieces): return [],False
    results=[]
    for loc in literal_positions(text,pieces[0]):
        sequence=[loc]
        for p in pieces[1:]:
            match=next((x for x in literal_positions(text,p) if x[0]>=sequence[-1][1]),None)
            if match is None: break
            sequence.append(match)
        if len(sequence)==len(pieces): results.append(sequence)
    return results,True

def locate(turns, claim, current):
    if claim.get('turn_id'): return turn_ok(turns,claim['turn_id'],current,exact=True)
    nearby=[t for t in turns if t['source']==current['source']]
    if 'line' in claim and claim['line'] is not None:
        x=claim['line']
        if not isinstance(x,int) or isinstance(x,bool) or x<1: return False
        anchors=[t['id'] for t in nearby if t['line']<=x<=t['end_line']]
    elif claim.get('timestamp') is not None or claim.get('start_ms') is not None:
        x=time_ms(claim.get('timestamp',claim.get('start_ms')))
        if x is None: return False
        anchors=[t['id'] for t in nearby if t['start_ms'] is not None and t['start_ms']<=x<=(t['end_ms'] if t['end_ms'] is not None else t['start_ms'])]
    else: return None
    return any(turn_ok(nearby,t,current) for t in anchors)

def turn_ok(turns, anchor, hit, exact=False):
    return any(t['id']==anchor and t['source']==hit['source'] and abs(t['ordinal']-hit['ordinal'])<=(0 if exact else 1) for t in turns)

def context_risks(text, spans, ellipsis):
    start,end=spans[0][0],spans[-1][1]
    prev=max(text.rfind(p,0,start) for p in '.?!')
    rest=re.split(r'[.!?]',text[end:],maxsplit=1)[0]
    issues=[]
    if TURNING.search(rest) or WORD.search(text[prev+1:start]):
        issues.append('CONTEXT_RISK')
    if ellipsis:
        omitted=[text[spans[n][1]:s[0]] for n,s in enumerate(spans[1:])]
        if any(NEG.search(part) for part in omitted): issues.append('TRUNCATED')
        if any(TURNING.search(part) for part in omitted) and 'CONTEXT_RISK' not in issues: issues.append('CONTEXT_RISK')
    return issues

def compare_fuzzy(q, candidates):
    qwords=WORD.findall(normalize(q))
    if len(qwords)<5: return None,'NOT_FOUND',[]
    best=(0,None,[],False)
    for turn in candidates:
        words=WORD.findall(normalize(turn['text']))
        if len(set(qwords).intersection(words))<max(2,len(set(qwords))//3): continue
        # Align windows around shared words, limit added/omitted words relative to the quote.
        tolerance=min(4,max(1,len(qwords)//5))
        starts={max(0,j-i+k) for i,w in enumerate(qwords) for j,v in enumerate(words) if v==w for k in (-1,0,1)}
        for j in starts:
            for length in range(max(1,len(qwords)-tolerance),len(qwords)+tolerance+1):
                segment=words[j:j+length]
                if len(segment)<5: continue
                matcher=SequenceMatcher(None,qwords,segment,autojunk=False)
                ratio=matcher.ratio()
                if ratio<=best[0] or ratio<.75: continue
                blocks=[m for m in matcher.get_matching_blocks() if m.size>=4]
                splice=any(b.a-(a.a+a.size)>0 and b.b-(a.b+a.size)==0 for a,b in zip(blocks,blocks[1:]))
                best=(ratio,turn,segment,splice)
    if best[1]:
        return best[1], 'SPLICED' if best[3] else 'PARAPHRASED', [x for x in ndiff(best[2],qwords) if not x.startswith('? ')]
    # If two long source spans occur in separate turns, this is not one quotation.
    pieces=OMIT.split(normalize(q))
    if len(pieces)>1 and all(len(WORD.findall(x))>=4 and any(literal_positions(normalize(t['text']),x) for t in candidates) for x in pieces):
        return None,'SPLICED',[]
    return None,'NOT_FOUND',[]

class Verifier:
    def __init__(self,data, *, clean=False):
        self.data=data
        self.turns=data['turns']
        self.styles=['exact','normalized']+(['clean'] if clean else [])
        self.sources={t['source'] for t in self.turns}
        self.digests={f['source']:f['sha256'] for f in data['files']}
        self.texts=[(t,{s:normalize(t['text'],s) for s in self.styles}) for t in self.turns]

    def excerpt(self, proposal):
        q=proposal.get('quote','')
        if not isinstance(q,str) or not q.strip(): raise ValueError('Every excerpt must contain a quote string')
        pid,src=proposal.get('participant'),proposal.get('source')
        result={**proposal,'quote':q,'status':'FAIL','codes':[], 'match':None,'warnings':[]}
        if not pid and isinstance(proposal.get('speaker'),str) and proposal['speaker'].strip():
            # Audit annotations may name the speaker as written in the transcript. Resolve it to a
            # roster ID only when that label maps to exactly one participant in the cited source.
            label=proposal['speaker'].strip().casefold()
            ids={t['participant'] for t in self.turns if (src is None or t['source']==src) and t.get('participant') and (t.get('speaker_label') or '').strip().casefold()==label}
            if len(ids)==1:
                pid=next(iter(ids)); result['participant']=pid
        # A quote that ends a sentence early ("Constants made sense to me." from "...to me, but")
        # may carry closing punctuation the source does not have at that point.
        trimmed=q.rstrip().rstrip('.,;:!?').rstrip()
        variants=[q]+([trimmed] if trimmed and trimmed!=q.strip() and len(WORD.findall(trimmed))>=3 else [])
        hits=[]
        for t, texts in self.texts:
            for style in self.styles:
                text=texts[style]
                found, ell=[],False
                for variant in variants:
                    found, ell=spans_in(text,normalize(variant,style))
                    if found: break
                if found:
                    # Prefer matched spelling within the same turn rather than switching match categories.
                    hits.append((t,style,text,found,ell))
                    break
        if src is not None and src not in self.sources and not hits:
            result['codes']=['UNKNOWN_SOURCE']; return result
        eligible=[h for h in hits if (src is None or h[0]['source']==src) and (not pid or h[0]['participant']==pid)]
        in_source=[h for h in hits if src is None or h[0]['source']==src]
        location_given=any(proposal.get(k) is not None for k in ('turn_id','line','timestamp','start_ms'))
        if location_given:
            # Disambiguate repeated lines by evidence, independent of which normalization matched.
            located=[h for h in eligible if locate(self.turns,proposal,h[0]) is True]
            precisely=[h for h in located if
                        h[0]['id']==proposal.get('turn_id') or
                        isinstance(proposal.get('line'),int) and h[0]['line']<=proposal['line']<=h[0]['end_line'] or
                        time_ms(proposal.get('timestamp',proposal.get('start_ms'))) is not None and h[0]['start_ms']==time_ms(proposal.get('timestamp',proposal.get('start_ms')))]
            if precisely: located=precisely
        else: located=eligible
        active=located or eligible or in_source or hits
        if not active:
            candidates=[t for t in self.turns if (src is None or t['source']==src) and (not pid or t['participant']==pid)]
            t,code,diff=compare_fuzzy(q,candidates or self.turns)
            result['codes']=[code]
            if t: result.update(match=self.anchor(t),diff=diff)
            return result
        exact_location_bad=location_given and not located and bool(eligible)
        if eligible:
            unique={h[0]['id'] for h in located or eligible}
            if len(unique)>1:
                result.update(status='UNVERIFIED',codes=['AMBIGUOUS_MATCH'],candidates=[self.anchor(h[0]) for h in (located or eligible)][:10])
                return result
        h=active[0]
        t,style,text,spans,ell=h
        result.update(match=self.anchor(t),match_mode=style,ellipsis=ell)
        if src and t['source']!=src: result['codes'].append('WRONG_FILE')
        elif t['role']=='interviewer': result['codes'].append('INTERVIEWER_QUOTED')
        elif pid and t['participant'] and t['participant']!=pid: result['codes'].append('WRONG_SPEAKER')
        if exact_location_bad: result['codes'].append('WRONG_LOCATION')
        if result['codes']: return result
        if t['kind']=='notes': result['codes'].append('NOT_VERBATIM_NOTES')
        if not pid or t['role']!='participant': result['codes'].append('SPEAKER_UNVERIFIED')
        if not location_given: result['codes'].append('NO_LOCATION')
        if result['codes']:
            result['status']='UNVERIFIED'
            return result
        result['status']='PASS'
        # Flag any ambiguous occurrence within a resolved turn for human interpretation.
        result['warnings']=sorted({w for positions in spans for w in context_risks(text,positions,ell)})
        return result

    def anchor(self,t):
        return {k:t[k] for k in ('id','source','line','end_line','participant','role','text')} | {'timestamp':stamp(t['start_ms']),'source_sha256':self.digests[t['source']]}

    def findings(self, bundle):
        excerpt_results={e['id']:self.excerpt(e) for e in bundle.get('excerpts',[])}
        if len(excerpt_results)!=len(bundle.get('excerpts',[])) or any(not key for key in excerpt_results):
            raise ValueError('Excerpt IDs must be nonempty and unique')
        findings=[]
        seen=set()
        for item in bundle.get('findings',[]):
            if not item.get('id') or item['id'] in seen: raise ValueError('Finding IDs must be nonempty and unique')
            seen.add(item['id'])
            segment=item.get('segment')
            population={pid for pid,v in self.data['participants'].items() if not segment or segment in v.get('segments',[])}
            refs=item.get('evidence',[])
            counters=item.get('counter_evidence',[])
            support={excerpt_results[e]['match']['participant'] for e in refs if e in excerpt_results and excerpt_results[e]['status']=='PASS'}
            failures=[]
            if set(refs)&set(counters): failures.append('CONFLICTING_EVIDENCE')
            codes=set(item.get('topic_codes',[]))
            if codes and any(e in excerpt_results and not codes.intersection(excerpt_results[e].get('topic_codes',[])) for e in refs): failures.append('EVIDENCE_CODE_MISMATCH')
            if not refs or any(e not in excerpt_results or excerpt_results[e]['status']!='PASS' for e in refs+counters): failures.append('EVIDENCE_UNVERIFIED')
            if not support<=population: failures.append('OUTSIDE_SEGMENT')
            n,N=len(support&population), len(population)
            if self.data['denominator_basis']!='explicit_roster' or not N: failures.append('DENOMINATOR_UNVERIFIED')
            failures.extend(count_checks(item['claim'],n,N,requires_count=True))
            search=item.get('counter_search',{})
            searched=any(isinstance(x,str) and x.strip() for x in search.get('terms',[])) and any(isinstance(x,str) and x.strip() for x in search.get('codes',[]))
            if not counters and not (search.get('outcome')=='none_found' and searched): failures.append('NO_COUNTER_SEARCH')
            if item.get('section','key')=='key' and (n<2 or N<2): failures.append('N1_HEADLINE')
            reviews=sorted({w for e in refs+counters if e in excerpt_results for w in excerpt_results[e]['warnings']})
            findings.append({**item,'status':'FAIL' if failures else 'REVIEW' if reviews else 'PASS','codes':list(dict.fromkeys(failures)),'reviews':reviews,'n':n,'N':N,'participants':sorted(support&population)})
        return {'schema':1,'mode':'findings','research_question':bundle.get('research_question',''),'excerpts':list(excerpt_results.values()),'findings':findings,
                'denominator_basis':self.data['denominator_basis'],'corpus_warnings':self.data['warnings']}

    def audit(self, summary, annotations=None):
        anns=annotations or {}
        tags=anns.get('quotes',[])
        if len({row.get('index') for row in tags})!=len(tags): raise ValueError('Duplicate quote annotation index')
        marks={row['index']:row for row in tags}
        excerpts=[]
        for index,m in enumerate(QUOTE.finditer(summary),1):
            g=next(g for g in range(1,6) if m.group(g) is not None)
            proposal=dict(marks.pop(index,{}))
            proposal.pop('index',None)
            proposal.update(id=f'Q{index}',quote=m.group(g),offset=list(m.span(g)))
            excerpts.append(self.excerpt(proposal))
        if marks: raise ValueError('Quote annotation index not found in summary')
        quoteblank=list(summary)
        for e in excerpts:
            l,r=e['offset']; quoteblank[l:r]=[' ']*(r-l)
        clean=''.join(quoteblank)
        tagged={c['sentence_index']:c for c in anns.get('claims',[])}
        results=[]
        for index,m in enumerate(sentences(clean),1):
            s=m.group().strip()
            if s.startswith('#'): continue  # Markdown headings are titles, not claims.
            if not s or not (QUANT.search(s) or COUNT.search(s) or PERCENT.search(s)): continue
            row=dict(tagged.pop(index,{})); failures=[]; n=N=None
            if not COUNT.search(s): failures.append('VAGUE_QUANTIFIER')
            if row:
                refids={f'Q{i}' for i in row.get('quote_indexes',[])}
                supported=[e for e in excerpts if e['id'] in refids and e['status']=='PASS']
                segment=row.get('segment')
                population={p for p,v in self.data['participants'].items() if not segment or segment in v.get('segments',[])}
                people={e['match']['participant'] for e in supported}
                if not refids or len(refids)!=len(supported) or not people<=population: failures.append('EVIDENCE_UNVERIFIED')
                elif self.data['denominator_basis']!='explicit_roster' or not population: failures.append('DENOMINATOR_UNVERIFIED')
                else:
                    n,N=len(people),len(population)
                    failures.extend(count_checks(s,n,N,requires_count=True))
            elif COUNT.search(s): failures.append('COUNT_UNVERIFIED')
            results.append(dict(sentence_index=index,claim=summary[m.start():m.end()].strip(),codes=list(dict.fromkeys(failures)),n=n,N=N))
        if tagged: raise ValueError('Annotated claim not found among audit sentences')
        return {'schema':1,'mode':'audit','summary':summary,'excerpts':excerpts,'claims':results,'corpus_warnings':self.data['warnings']}

def sentences(s):
    return re.finditer(r'[^\n]+?(?:[.!?](?=\s|$)|(?=\n|$))',s)

def count_checks(text,n,N,requires_count=False):
    failures=[]
    pairs=[(int(a),int(b)) for a,b in COUNT.findall(text)]
    if (requires_count and not pairs or any((QUANT.search(m[0]) or PERCENT.search(m[0])) and not COUNT.search(m[0]) for m in sentences(text))): failures.append('VAGUE_QUANTIFIER')
    if any(x!=n or y!=N or x>y for x,y in pairs): failures.append('COUNT_MISMATCH')
    if N and (re.search(r'\b(?:most|majority)\b',text,re.I) and n*2<=N or
              re.search(r'\b(?:all|everyone)\b',text,re.I) and n!=N or
              re.search(r'\bnobody\b',text,re.I) and n!=0): failures.append('QUANTIFIER_MISMATCH')
    percentages=[float(x) for x in PERCENT.findall(text)]
    if percentages and N<20: failures.append('PERCENT_SMALL_N')
    elif percentages and any(abs(p-n*100/N)>.5 for p in percentages): failures.append('COUNT_MISMATCH')
    return failures

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['findings','audit']);p.add_argument('--turns',required=True);p.add_argument('--input',required=True)
    p.add_argument('--annotations');p.add_argument('--source-dir');p.add_argument('--ledger-out');p.add_argument('--clean-verbatim',action='store_true');p.add_argument('--out',required=True)
    a=p.parse_args()
    try:
        corpus=json.loads(Path(a.turns).read_text(encoding='utf-8'))
        if a.source_dir:
            inputs=[]
            for source in corpus['files']:
                filename=source['source']
                if Path(filename).name!=filename: raise ValueError('Invalid transcript source filename')
                path=Path(a.source_dir)/filename
                inputs.append(path)
                raw=path.read_bytes()
                if hashlib.sha256(raw).hexdigest()!=source['sha256']: raise ValueError('Transcript has changed since parse: '+filename)
            fields=('source','ordinal','speaker_label','line','end_line','start_ms','end_ms','text')
            compare=lambda doc:[tuple(row[k] for k in fields) for row in doc['turns']]
            if compare(corpus)!=compare(parse_files(inputs)): raise ValueError('Parsed turns no longer match transcript contents; reparse from source')
        v=Verifier(corpus,clean=a.clean_verbatim)
        content=Path(a.input).read_text(encoding='utf-8')
        result=v.findings(json.loads(content)) if a.mode=='findings' else v.audit(content,json.loads(Path(a.annotations).read_text(encoding='utf-8')) if a.annotations else None)
        result['clean_verbatim']=a.clean_verbatim
        with Path(a.out).open('x',encoding='utf-8') as f: f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
        if a.ledger_out:
            ledger=[{k:q[k] for k in ('id','quote','match_mode','warnings','topic_codes') if k in q} | {k:q['match'][k] for k in ('participant','timestamp','line','source')} for q in result['excerpts'] if q['status']=='PASS']
            with Path(a.ledger_out).open('x',encoding='utf-8') as f: f.write(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
    except (KeyError,TypeError,ValueError,OSError) as e: p.error(str(e))
    exc=result['excerpts']
    print(f'Quotes checked: {len(exc)}; passed R1-R3: {sum(x["status"]=="PASS" for x in exc)}')
    return 1 if any(x['status']!='PASS' or x['warnings'] for x in exc) or any(f['status']!='PASS' for f in result.get('findings',[])) or any(c['codes'] for c in result.get('claims',[])) else 0

if __name__=='__main__': raise SystemExit(main())
