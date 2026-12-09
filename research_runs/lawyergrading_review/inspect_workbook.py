from zipfile import ZipFile
from xml.etree import ElementTree as ET
from pathlib import Path
import csv,collections,json,hashlib,posixpath
NS={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
REL='http://schemas.openxmlformats.org/officeDocument/2006/relationships'

def read_sheet(path,name='Part A - judgments'):
    with ZipFile(path) as z:
        ss=[]
        if 'xl/sharedStrings.xml' in z.namelist():
            ss=[''.join(t.text or '' for t in x.findall('.//m:t',NS)) for x in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',NS)]
        wb=ET.fromstring(z.read('xl/workbook.xml'))
        sheet=next(s for s in wb.findall('m:sheets/m:sheet',NS) if s.get('name')==name)
        relationships=ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
        target=next(r.get('Target') for r in relationships if r.get('Id')==sheet.get('{'+REL+'}id'))
        target=target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target)
        data=[]
        for row in ET.fromstring(z.read(target)).findall('m:sheetData/m:row',NS):
            values={}
            for c in row.findall('m:c',NS):
                col=''.join(x for x in c.get('r') if x.isalpha());v=c.find('m:v',NS)
                text=v.text if v is not None else ''.join(t.text or '' for t in c.findall('.//m:t',NS))
                if c.get('t')=='s':text=ss[int(text)]
                if c.find('m:f',NS) is not None:raise ValueError('Formula cells require separate review')
                values[col]=text or ''
            data.append(values)
        header=data[0]
        return [{header[col]:row.get(col,'') for col in header} for row in data[1:] if row.get('A')]

if __name__=='__main__':
    source=Path('/Users/chandanls/Documents/Lawyergrading.xlsx');rows=read_sheet(source)
    keys=list(csv.DictReader(open('integrated/evaluation/corpus4210/part1_methods/_reveal_key_DO_NOT_SHARE.csv')))
    known={r['pair_id'] for r in keys};ids=[r['pair_id'] for r in rows]
    summary={'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'rows':len(rows),
        'duplicate_pair_ids':[k for k,v in collections.Counter(ids).items() if v>1],
        'missing_pair_ids':sorted(known-set(ids)),'extra_pair_ids':sorted(set(ids)-known),'columns':{}}
    for col in ['GRADE','Rating']:
        summary['columns'][col]={'counts':dict(collections.Counter(r[col] for r in rows)),
            'invalid':[r['pair_id'] for r in rows if r[col] not in ['0','1','2','3']]}
    summary['columns_disagree']=sum(r['GRADE']!=r['Rating'] for r in rows)
    for n in [1,2]:
        old={r['pair_id']:r for r in read_sheet(f'integrated/evaluation/corpus4210/graded/part1/Lawyer{n}.xlsx')}
        summary[f'comparison_with_original_lawyer{n}']={col:sum(r[col]==old[r['pair_id']]['GRADE'] for r in rows) for col in ['GRADE','Rating']}
        summary[f'identity_mismatch_lawyer{n}']=[r['pair_id'] for r in rows if any(r[c]!=old[r['pair_id']][c] for c in ['fir','judgment','judgment_title'])]
    Path('research_runs/lawyergrading_review/inspection.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2))
