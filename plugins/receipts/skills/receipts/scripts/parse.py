"""Parse local transcript text into source-anchored turns. Standard library only."""
import argparse
import csv
import hashlib
import html
import io
import json
import re
from pathlib import Path

TIME = r'(?:\d{1,3}:)?\d{1,2}:\d{2}(?:[.,]\d{1,3})?'
MARK = re.compile(rf'^\s*(?P<start>{TIME})\s*-->\s*(?P<end>{TIME})(?:\s|$)')
VOICE = re.compile(r'<v(?:\.[^\s>]+)*\s+([^>]+)>(.*?)(?:</v>|(?=<v(?:[.\s]))|\Z)', re.I|re.S)
PLAIN = re.compile(rf'^\s*(?:\[?(?P<pre>{TIME})\]?\s+)?(?P<name>[\w][\w .\'’()-]{{0,68}}?)(?:\s+\[?(?P<at>{TIME})\]?)?(?::\s*| +(?={TIME}\s*$))(?P<speech>.*)$')
ZOOM = re.compile(rf'^\s*(?P<start>{TIME})\s+(?:From\s+)?(?P<speaker>.+?)\s+to\s+.*?:\s*(?P<speech>.*)$', re.I)
AFTER = re.compile(rf'^\s*(?P<speaker>[\w][\w .\'’()-]{{0,68}}?)\s+\[?(?P<start>{TIME})\]?:?\s*$')
TAG = re.compile(r'</?(?:[bui]|ruby|rt|lang|c|v)(?:[.\s][^>]*)?>|<\d[\d:.,]*>', re.I)
HEADER = re.compile(r'^\s*(?:WEBVTT\b|NOTE(?:\s|$)|STYLE\s*$|REGION\s*$)', re.I)
BOOL = {'1','true','yes','y','interviewer'}
FALSE = {'','0','false','no','n','participant'}

def time_ms(v):
    if v is None: return None
    if isinstance(v, int) and not isinstance(v,bool): return v if v>=0 else None
    if not re.fullmatch(TIME,str(v)): return None
    base, _, sub = str(v).replace(',','.').partition('.')
    bits=list(map(int,base.split(':')))
    if bits[-1]>59 or (len(bits)==3 and bits[-2]>59): return None
    out=0
    for x in bits: out=out*60+x
    return out*1000+int(sub.ljust(3,'0') or '0')

def stamp(ms):
    if ms is None: return None
    secs, rem=divmod(ms,1000); mins, seconds=divmod(secs,60); hrs, minutes=divmod(mins,60)
    return f'{hrs:02d}:{minutes:02d}:{seconds:02d}'+(f'.{rem:03d}' if rem else '')

def clean_markup(s):
    return html.unescape(TAG.sub('',s)).strip()

def labeled(line):
    m=ZOOM.fullmatch(line) or AFTER.fullmatch(line)
    if m:
        d=m.groupdict()
        return d['speaker'].strip(),d['start'],d.get('speech','').strip()
    m=PLAIN.fullmatch(line)
    if not m: return None
    return m['name'].strip(), m['pre'] or m['at'], m['speech'].strip()

def text_rows(content):
    rows=[]; current=None
    for n, line in enumerate(content.splitlines(),1):
        if not line.strip(): continue
        if re.fullmatch(TIME,line.strip()):
            if current: rows.append(current); current=None
            rows.append(dict(speaker=None, text='', line=n, end_line=n, at=line.strip()))
            continue
        parsed=labeled(line)
        if parsed:
            if current: rows.append(current)
            speaker,at,speech=parsed
            if not at and rows and not rows[-1]['text'] and rows[-1]['speaker'] is None:
                at=rows.pop()['at']
            current=dict(speaker=speaker,text=speech,line=n,end_line=n,at=at)
        elif current:
            current['text']+=('\n' if current['text'] else '')+line.strip()
            current['end_line']=n
        else:
            current=dict(speaker=None,text=line.strip(),line=n,end_line=n,at=None)
    if current: rows.append(current)
    return [r for r in rows if r['text']]

def timed_rows(content):
    lines=content.splitlines(); rows=[]
    for n,line in enumerate(lines):
        m=MARK.match(line)
        if not m: continue
        # Even malformed exports without blank separators stop at the next cue.
        body=[]
        for part in lines[n+1:]:
            if not part.strip() or MARK.match(part): break
            body.append(part)
        if body and body[-1].strip().isdigit() and n+len(body)+1<len(lines) and MARK.match(lines[n+len(body)+1]):
            body.pop()
        t='\n'.join(body)
        voices=list(VOICE.finditer(t))
        if voices:
            for match in voices:
                rows.append(dict(speaker=html.unescape(match[1]),text=clean_markup(match[2]),line=n+1,end_line=n+len(body)+1,at=m['start'],until=m['end']))
            continue
        # A cue can contain more than one labelled speaker. Never attach a
        # second labelled speaker's words to the first speaker.
        chunks=text_rows('\n'.join(body))
        for chunk in chunks:
            speech=clean_markup(chunk['text'])
            if speech:
                rows.append(dict(speaker=chunk['speaker'],text=speech,line=n+1,
                    end_line=n+len(body)+1,at=m['start'],until=m['end']))
    return [r for r in rows if r['text']]

def csv_rows(content):
    reader=csv.DictReader(io.StringIO(content))
    fields={n.strip().casefold().replace(' ','_'):n for n in reader.fieldnames or []}
    def find(names): return next((fields[n] for n in names if n in fields),None)
    s=find(('speaker','participant','name','voice','speaker_name'))
    t=find(('text','transcript','quote','content','utterance','excerpt'))
    at=find(('timestamp','time','start','start_time','start_ms'))
    if not t: raise ValueError('CSV requires a text/transcript/quote/content/utterance/excerpt column')
    rows=[]
    for raw in reader:
        value=(raw.get(at) or '').strip() if at else None
        if at and at.casefold()=='start_ms' and value.isdecimal(): value=int(value)
        body=raw.get(t) or ''
        if body.strip(): rows.append(dict(speaker=(raw.get(s) or '').strip() or None,text=body,line=reader.line_num,end_line=reader.line_num,at=value))
    return rows

def roster(path, interviewers=()):
    speakers={}; aliases={}
    def add(pid, alias, role, segment):
        if not pid or not alias: raise ValueError('speakers.csv requires participant_id and speaker')
        prior=speakers.setdefault(pid, dict(role=role,segments=[]))
        if prior['role']!=role: raise ValueError('Conflicting role for '+pid)
        for name in segment.split('|'):
            if name.strip() and name.strip() not in prior['segments']: prior['segments'].append(name.strip())
        key=alias.casefold()
        if key in aliases and aliases[key]!=pid: raise ValueError('Ambiguous speaker label: '+alias)
        aliases[key]=pid
    for s in interviewers: add(s,s,'interviewer','')
    if path:
        with open(path,encoding='utf-8-sig',newline='') as f:
            for row in csv.DictReader(f):
                pid=(row.get('participant_id') or row.get('id') or '').strip()
                alias=(row.get('speaker') or row.get('display_label') or pid).strip()
                flag=(row.get('interviewer') or '').strip().casefold()
                if flag not in BOOL|FALSE: raise ValueError('Unrecognised interviewer flag: '+flag)
                role='interviewer' if flag in BOOL or alias.casefold() in {s.casefold() for s in interviewers} else 'participant'
                # Reconcile an explicit name with a participant ID in the roster.
                if role=='interviewer' and aliases.get(alias.casefold())==alias and alias!=pid and alias in interviewers:
                    aliases.pop(alias.casefold()); speakers.pop(alias)
                add(pid,alias,role,row.get('segment') or '')
                add(pid,pid,role,'')
    return speakers,aliases

def parse_files(inputs, speakers_path=None, interviewers=(), notes=False):
    speakers,aliases=roster(speakers_path,interviewers)
    files=[]; turns=[]; warnings=[]; paths=[]
    for raw in inputs:
        p=Path(raw)
        if p.is_dir():
            paths.extend(sorted(x for x in p.iterdir() if x.is_file() and x.suffix.casefold() in {'.vtt','.srt','.txt','.csv','.md'} and x.name.casefold()!='speakers.csv'))
        else: paths.append(p)
    if not paths: raise ValueError('No transcript files found')
    observed=set(); file_names=set()
    for path in paths:
        if path.name in file_names: raise ValueError('Duplicate source filename: '+path.name)
        file_names.add(path.name)
        raw=path.read_bytes()
        content=raw.decode('utf-8-sig')
        mode='timed' if path.suffix.casefold() in {'.srt','.vtt'} or any(MARK.match(line) for line in content.splitlines()) else 'csv' if path.suffix.casefold()=='.csv' else 'text'
        parsed=(timed_rows if mode=='timed' else csv_rows if mode=='csv' else text_rows)(content)
        files.append(dict(source=path.name,sha256=hashlib.sha256(raw).hexdigest(),format=mode,turns=len(parsed)))
        if not parsed: warnings.append(path.name+': no speech turns parsed')
        for n,row in enumerate(parsed,1):
            label=row['speaker']
            person=(aliases.get(label.casefold()) or label) if label else None
            if person and person not in speakers: speakers[person]=dict(role='participant' if not speakers_path else 'unknown',segments=[])
            role=speakers[person]['role'] if person else 'unknown'
            if role=='participant': observed.add(person)
            if role=='unknown': warnings.append(path.name+': speaker not identified or not on roster, line '+str(row['line']))
            turns.append(dict(id=f'{path.name}:{n:04d}',source=path.name,ordinal=n,participant=person,role=role,
                speaker_label=label,line=row['line'],end_line=row['end_line'],start_ms=time_ms(row['at']),end_ms=time_ms(row.get('until')),
                text=row['text'],kind='notes' if notes or path.suffix.casefold()=='.md' else 'transcript'))
    participants={k:v for k,v in speakers.items() if v['role']=='participant' and (speakers_path or k in observed)}
    return dict(schema=1, files=files, turns=turns, participants=participants,denominator_basis='explicit_roster' if speakers_path else 'observed_labels',warnings=warnings)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('inputs',nargs='+'); p.add_argument('--speakers'); p.add_argument('--interviewer',action='append',default=[]); p.add_argument('--notes',action='store_true'); p.add_argument('--out',required=True)
    a=p.parse_args()
    try: data=parse_files(a.inputs,a.speakers,a.interviewer,a.notes)
    except (ValueError,OSError) as e: p.error(str(e))
    with Path(a.out).open('x',encoding='utf-8') as f:
        f.write(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__': main()
