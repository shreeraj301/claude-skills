"""Synthetic and explicitly labeled. This suite is not participant research."""
from pathlib import Path
import json
import os
import sys
import subprocess
from tempfile import TemporaryDirectory
import unittest

SCRIPTS=Path(os.environ.get('RECEIPTS_SCRIPT_DIR',Path(__file__).resolve().parents[2]/'plugins/receipts/skills/receipts/scripts'))
sys.path.insert(0,str(SCRIPTS))
from parse import parse_files
from verify import Verifier
from build_report import report, proof_counts
from redact import redact

TEXTS = [
 'I open the spending chart each Friday after lunch.',
 'I check outstanding invoices before I leave my desk.',
 'I needed both dates to locate a duplicate charge.',
 'Our balance updates after the bank approves transfers.',
 'The export button lets me send records to finance.',
 'I save the last statement in a work folder.',
 'I wanted the date picker to start this month.',
 'The account badge changes when a balance gets low.',
 'I look for charges right after I receive alerts.',
 'The chart hides small entries in the overview screen.',
 'I named the folder to match our payment cycle.',
 'The totals card was enough to verify this transfer.',
 'I preferred to sort my statements by newest date.',
 'The report updates every Monday before the team meets.',
 'It takes three clicks to find the monthly overview.',
 'The queue shows pending payments when I need them.',
 'I open the folder only after the approval comes in.',
 'I wanted the report to show the previous cycle.',
 'My working notes show the balance after every close.',
 'I search by invoice number to avoid duplicate payments.',
]

class Cases(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.p=Path(self.tmp.name)
        self.p.joinpath('speakers.csv').write_text('participant_id,speaker,segment,interviewer\n'+''.join(f'P0{i},P0{i},{("small" if i<4 else "large")},no\n' for i in range(1,7))+'H,Host,,yes\n')
    def corpus(self,values):
        paths=[]
        for name,text in values.items():
            p=self.p.joinpath(name); p.write_text(text,encoding='utf-8'); paths.append(p)
        return parse_files(paths,self.p/'speakers.csv')
    def proposal(self,text,participant='P01',line=1,source='one.txt',ident='q'):
        return dict(id=ident,quote=text,participant=participant,line=line,source=source)
    def test_e1_twenty_quotes(self):
        corpus=self.corpus({'one.txt':'\n'.join(f'{"Host" if i==6 else "P01"}: {x}' for i,x in enumerate(TEXTS))})
        versions=TEXTS[:]
        versions[0]=versions[0].replace('Friday','Tuesday')
        versions[1]=versions[1].replace('outstanding','missing')
        versions[2]=versions[2].replace('duplicate','recurring')
        versions[3]='Clouds shaped like lanterns passed over enormous old vines.'
        versions[4]='A violet hummingbird perched beside a silver telescope.'
        versions[5]=versions[5].replace('statement in','statement which contains every refund in')
        summary='\n'.join(f'“{q}”' for q in versions)+'\nMost users want it.\nMany participants requested changes.'
        result=Verifier(corpus).audit(summary,{'quotes':[dict(index=i+1,participant='P01',source='one.txt',line=i+1) for i in range(20)]})
        fail=[code for q in result['excerpts'] for code in q['codes']]
        self.assertCountEqual(fail,['PARAPHRASED']*3+['NOT_FOUND']*2+['SPLICED','INTERVIEWER_QUOTED'])
        self.assertEqual(len(result['excerpts']),20)
        self.assertEqual(sum(q['status']=='PASS' for q in result['excerpts']),13)
        self.assertEqual(sum('VAGUE_QUANTIFIER' in c['codes'] for c in result['claims']),2)
        self.assertFalse(any(q['warnings'] for q in result['excerpts']))
        self.p.joinpath('e1.json').write_text(json.dumps(result))
    def test_e2_clean(self):
        corpus=self.corpus({'one.txt':f'P01: {TEXTS[0]}\nP02: {TEXTS[1]}\n'})
        summary=f'2 of 6 participants preferred the review workflow.\n“{TEXTS[0]}”\n“{TEXTS[1]}”'
        result=Verifier(corpus).audit(summary,{'quotes':[dict(index=i,participant=f'P0{i}',source='one.txt',line=i) for i in [1,2]],'claims':[{'sentence_index':1,'quote_indexes':[1,2]}]})
        self.assertTrue(all(e['status']=='PASS' and not e['warnings'] for e in result['excerpts']))
        self.assertEqual(result['claims'][0]['codes'],[])
        self.assertEqual(proof_counts(result)['Verbatim (literal, continuous)'],2)
    def test_e3_dedup_and_segment(self):
        source={f't{i}.txt':f'P0{i}: {TEXTS[i-1]}' for i in range(1,7)}
        source['repeat.txt']=f'P01: {TEXTS[9]}'
        corpus=self.corpus(source)
        proposals=[self.proposal(TEXTS[i-1],f'P0{i}',1,f't{i}.txt',f'q{i}') for i in range(1,7)]
        proposals.append(self.proposal(TEXTS[9],source='repeat.txt',ident='q7'))
        item=dict(id='A',claim='Two of us agreed (2 of 3 participants).',evidence=['q1','q2','q7'],
                  segment='small',counter_search={'outcome':'none_found','terms':['not needed'],'codes':['opposition']})
        result=Verifier(corpus).findings(dict(excerpts=proposals,findings=[item]))
        self.assertEqual((result['findings'][0]['status'],result['findings'][0]['n'],result['findings'][0]['N']),('PASS',2,3))
        self.assertTrue(all(q['status']=='PASS' for q in result['excerpts']))
        report(result,self.p/'reports',example=True)
        self.assertIn('Synthetic fixture',(self.p/'reports'/'receipts.html').read_text())
    def test_e4_formats(self):
        values={'clip.vtt':'WEBVTT\n\n00:00:03.000 --> 00:00:06.000\n<v P01>Test starts here.\n',
                'clip.srt':'1\n00:00:03,000 --> 00:00:06,000\nP01: Test starts here.\n',
                'zoom.txt':'00:00:03 From P01 to Everyone: Test starts here.\n',
                'plain.txt':'P01 [00:00:03]: Test starts here.\n'}
        out=self.corpus(values)
        self.assertEqual([(t['participant'],t['start_ms'],t['text']) for t in out['turns']],[('P01',3000,'Test starts here.')]*4)
    def test_e5_caveat(self):
        out=self.corpus({'one.txt':"P01: I would certainly use the product at home, but I'd never pay for it.\n"})
        q=Verifier(out).excerpt(self.proposal('I would certainly use the product at home'))
        self.assertEqual(q['status'],'PASS')
        self.assertEqual(q['warnings'],['CONTEXT_RISK'])
    def test_privacy_and_markup(self):
        out=self.corpus({'one.txt':'P01: Please write <script> tags to testing@example.org for Jim North.\n'})
        q='Please write <script> tags to testing@example.org for Jim North.'
        result=Verifier(out).audit('“'+q+'”',{'quotes':[dict(index=1,participant='P01',source='one.txt',line=1)]})
        masked=redact(result,{'Jim North':'P07'})
        lo,hi=masked['excerpts'][0]['offset']; content=masked['summary'][lo:hi]
        self.assertIn('P07',content); self.assertNotIn('testing@example.org',content)
        self.assertEqual(content,masked['excerpts'][0]['quote'])
        report(masked,self.p/'reports')
        html=(self.p/'reports'/'audit.html').read_text()
        self.assertNotIn('<script>',html); self.assertIn('&lt;script&gt;',html)
        self.assertIn("default-src &#x27;none&#x27;",html)
    def test_location_and_identity(self):
        out=self.corpus({'one.txt':f'P01: {TEXTS[0]}\nP02: {TEXTS[0]}\nP01: {TEXTS[0]}\n'})
        v=Verifier(out)
        self.assertEqual(v.excerpt({'quote':TEXTS[0],'participant':'P01'})['codes'],['AMBIGUOUS_MATCH'])
        self.assertEqual(v.excerpt(self.proposal(TEXTS[0],line=99))['codes'],['AMBIGUOUS_MATCH'])
        self.assertEqual(v.excerpt(self.proposal(TEXTS[0],line=3))['match']['line'],3)
        self.assertEqual(v.excerpt(self.proposal(TEXTS[0],participant='P03'))['codes'],['WRONG_SPEAKER'])
    def test_exact_normalized_and_clean(self):
        out=self.corpus({'one.txt':"P01: Um, I’ll keep the old plan.\n"})
        self.assertEqual(Verifier(out).excerpt(self.proposal("Um, I'll keep the old plan."))['match_mode'],'normalized')
        self.assertEqual(Verifier(out,clean=True).excerpt(self.proposal("I'll keep the old plan."))['match_mode'],'normalized')
        self.assertFalse(Verifier(out).excerpt(self.proposal('I’ll keep'))['warnings']==[])
        out=self.corpus({'one.txt':"P01: I will um, always keep the old plan.\n"})
        self.assertNotEqual(Verifier(out).excerpt(self.proposal('I will always keep the old plan.'))['status'],'PASS')
        self.assertEqual(Verifier(out,clean=True).excerpt(self.proposal('I will always keep the old plan.'))['match_mode'],'clean')

    def test_refined_caption_speakers(self):
        out=self.corpus({'two.srt':'1\n00:00:14,000 --> 00:00:30,000\nP01: The old checkout works well.\nHost: What did you not enjoy about using checkout?\n',
                         'two.txt':'P01:\nI did enjoy it.\nHost:\nWhat did you not enjoy about using checkout?\n'})
        self.assertEqual([(t['participant'],t['role']) for t in out['turns']],[('P01','participant'),('H','interviewer'),('P01','participant'),('H','interviewer')])
        q=Verifier(out).excerpt(dict(quote='What did you not enjoy about using checkout?',participant='P01',source='two.srt',timestamp='00:00:14'))
        self.assertEqual(q['codes'],['INTERVIEWER_QUOTED'])

    def test_refined_counts_in_later_sentence(self):
        from verify import count_checks
        self.assertEqual(count_checks('2 of 9 participants asked for help. Most users preferred new tools.',2,9,True),
                         ['VAGUE_QUANTIFIER','QUANTIFIER_MISMATCH'])

    def test_refined_ellipsis_and_word_boundary(self):
        out=self.corpus({'one.txt':"P01: I still need the export not now but later because the old system changes.\nP02: I can't deploy the updated system.\n"})
        v=Verifier(out)
        result=v.excerpt(self.proposal('I still need the export ... because the old system changes.'))
        self.assertEqual(result['status'],'PASS');self.assertIn('TRUNCATED',result['warnings'])
        self.assertNotEqual(v.excerpt(self.proposal('I can',participant='P02',line=2))['status'],'PASS')

    def test_final_tampered_turn_cannot_verify(self):
        source=self.p/'corpus';source.mkdir()
        path=source/'clean.txt';path.write_text('P01: It is expensive and difficult.\n')
        turns=parse_files([path],self.p/'speakers.csv')
        turns['turns'][0]['text']='It is low cost and easy to learn.'
        (self.p/'turns.json').write_text(json.dumps(turns))
        (self.p/'claims.json').write_text(json.dumps({'excerpts':[self.proposal('It is low cost and easy to learn.',source='clean.txt')]}))
        script=SCRIPTS/'verify.py'
        r=subprocess.run([sys.executable,str(script),'findings','--source-dir',str(source),'--turns',str(self.p/'turns.json'),
            '--input',str(self.p/'claims.json'),'--out',str(self.p/'output.json')],capture_output=True,text=True)
        self.assertNotEqual(r.returncode,0);self.assertIn('no longer match',r.stderr)
        self.assertFalse((self.p/'output.json').exists())

    def test_final_redacted_warnings_and_compact_phone(self):
        data={'mode':'findings','excerpts':[], 'corpus_warnings':['Jim North.txt is missing. Call +919123456789 for help.']}
        result=redact(data,{'Jim North':'P09'})
        self.assertEqual(result['corpus_warnings'],['P09.txt is missing. Call [phone removed] for help.'])

    def test_final_heldout_hinglish_and_unknown_speaker(self):
        data=self.corpus({'one.vtt':'WEBVTT\n\n00:00:01.000 --> 00:00:03.000\n<v P01>मुझे export अभी नहीं चाहिए। 🙂\n\n00:00:04.000 --> 00:00:08.000\nThis unsourced caption has no speaker.\n'})
        v=Verifier(data)
        q=dict(quote='मुझे export अभी नहीं चाहिए। 🙂',participant='P01',source='one.vtt',timestamp='00:00:01')
        self.assertEqual(v.excerpt(q)['match_mode'],'exact')
        q.update(quote='This unsourced caption has no speaker.',timestamp='00:00:04')
        self.assertEqual(v.excerpt(q)['status'],'UNVERIFIED')

if __name__=='__main__': unittest.main()
