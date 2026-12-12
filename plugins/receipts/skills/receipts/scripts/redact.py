"""Create a separate redacted copy of verified JSON. Never writes to the source."""
import argparse
import copy
import json
from pathlib import Path
import re

EMAIL=re.compile(r'(?<![\w.+-])[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b')
PHONE=re.compile(r'(?<![\w\d/-])(?:\+\d{1,3}[ \t.-]?)?(?:\(\d{2,4}\)[ \t.-]?|\d{2,4}[ \t.-])\d{3,5}[ \t.-]\d{3,5}(?![\w\d/-])|(?<!\w)\+\d{8,15}(?!\w)')

def redact(data, mappings=None):
    mappings=mappings or {}
    if not isinstance(mappings,dict) or any(not isinstance(a,str) or not a.strip() or not isinstance(b,str) or not b.strip() for a,b in mappings.items()):
        raise ValueError('Mappings must be nonempty original strings to replacement strings')
    terms={k.casefold():v for k,v in mappings.items()}
    if len(terms)!=len(mappings): raise ValueError('A mapping repeats a term with different casing')
    pattern=re.compile('|'.join(r'(?<!\w)'+re.escape(k)+r'(?!\w)' for k in sorted(mappings,key=len,reverse=True)),re.I) if mappings else None
    def transform(s):
        s=EMAIL.sub('[email removed]',s)
        s=PHONE.sub('[phone removed]',s)
        return pattern.sub(lambda m:terms[m.group().casefold()],s) if pattern else s
    if data.get('mode') not in ('audit','findings') or not isinstance(data.get('excerpts'),list):
        raise ValueError('Use only verified JSON from verify.py')
    result=copy.deepcopy(data)
    # Report offsets refer to quote interiors in the original summary. Redact
    # each segment separately and recompute indexes so overlays cannot drift.
    if result['mode']=='audit':
        source=data['summary']; parts=[]; cursor=0; position=0
        for q in result['excerpts']:
            left,right=q['offset']
            if not (cursor<=left<right<=len(source)): raise ValueError('Invalid audit quote span')
            lead=transform(source[cursor:left]); quote=transform(source[left:right])
            parts.extend([lead,quote]); position+=len(lead)
            q['offset']=[position,position+len(quote)];position+=len(quote);cursor=right
        parts.append(transform(source[cursor:])); result['summary']=''.join(parts)
    def walk(value):
        if isinstance(value,list): return [walk(v) for v in value]
        if isinstance(value,dict):
            return {k: (v if k in ('mode','status','codes','match_mode','offset','summary') else walk(v)) for k,v in value.items() if k!='diff'}
        return transform(value) if isinstance(value,str) else value
    result=walk(result)
    result['redacted_view']=True
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--verified',required=True);p.add_argument('--mapping',help='JSON object of names/companies or other exact terms to pseudonyms');p.add_argument('--out',required=True)
    a=p.parse_args()
    try:
        raw=json.loads(Path(a.verified).read_text(encoding='utf-8'))
        mapping=json.loads(Path(a.mapping).read_text(encoding='utf-8')) if a.mapping else None
        result=redact(raw,mapping)
        with Path(a.out).open('x',encoding='utf-8') as f: f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    except (KeyError,TypeError,ValueError,OSError) as e: p.error(str(e))
    print('Redacted copy created. Review for identifying detail before sharing; do not verify against it.')
if __name__=='__main__': main()
