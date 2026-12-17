import json,sys,collections,re,math,os,hashlib,time,subprocess,io,csv,zipfile,random,urllib.parse
from pathlib import Path
def get(url):
    cache=Path('.cache');cache.mkdir(exist_ok=True)
    f=cache/hashlib.sha256(url.encode()).hexdigest()
    if not f.exists():
        data=subprocess.check_output(['curl','--fail','-LsS','--max-time','120','--retry','3',url])
        if len(data)<10: raise ValueError('Empty response at '+url)
        f.write_bytes(data)
    return f.read_bytes()
def summarise(input_label,pulled,reasons,rows,cols,source,method,scope,sort,actions,headline,summary,extra=''):
    assert len(rows)>=10 and len(actions)==3 and len(rows)==len(set(r[0] for r in rows))
    assert all(len(r)==len(cols) and all(str(v).strip() for v in r) for r in rows)
    assert pulled==sum(reasons.values())+len(rows),(pulled,dict(reasons),len(rows))
    dest=Path('.')
    with open('data.csv','w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f);writer.writerow(cols);writer.writerows(rows)
    sample=random.Random(161226).sample(list(enumerate(rows,1)),10)
    report=[input_label+' pulled: '+str(pulled),'Ranked rows kept: '+str(len(rows)),'Removed or consolidated (first applicable reason):']+['  '+k+': '+str(v) for k,v in reasons.items()]
    report+=['',extra,'Ranking: '+sort,'Method: '+method,'Limits: '+scope,'','10 random ranked rows, without replacement. Python seed 161226.','Rank | '+' | '.join(cols)]
    report.extend(' | '.join(map(str,[i]+list(r))) for i,r in sample)
    report+=['','Sources']+[a+' '+b for a,b in source]
    Path('quality-report.txt').write_text('\n'.join(report)+'\n')
    print('\n'.join(report[:3]),headline,summary,sep='\n')
    Path('analysis.json').write_text(json.dumps(dict(label=input_label,pulled=pulled,reasons=reasons,cols=cols,source=source,method=method,scope=scope,sort=sort,actions=actions,headline=headline,summary=summary,extra=extra,sample=sample),ensure_ascii=False))
query='https://clinicaltrials.gov/api/v2/studies?query.term=%22flow+diverter%22+OR+%22flow+diversion%22+OR+%22flow-diverting%22+OR+%22pipeline+embolization%22&countTotal=true&pageSize=1000&fields=NCTId%2CBriefTitle%2CCondition%2CInterventionName%2CInterventionType%2CStudyType%2CPhase%2COverallStatus%2CLeadSponsorName%2CStartDate%2CEnrollmentCount%2CEnrollmentType%2CPrimaryCompletionDate%2CPrimaryCompletionDateType%2CResultsFirstPostDate%2CPrimaryOutcomeMeasure%2CPrimaryOutcomeTimeFrame%2CSecondaryOutcomeMeasure%2CSecondaryOutcomeTimeFrame%2CMinimumAge%2CMaximumAge%2CSex%2CLocationCountry%2CStudyFirstPostDate&query.cond=Intracranial+Aneurysm'
registry=json.loads(get(query))
studies=registry['studies']
assert len(studies)==registry['totalCount'] and 'nextPageToken' not in registry, 'Split a result above 1,000 records before comparing.'
src=[('ClinicalTrials.gov structured records',query)]
seen=set()
discard=collections.Counter()
rows=[]
def match(pattern,text):
    return re.search(pattern,text,re.I) is not None
def join(values):
    return ' | '.join(dict.fromkeys(s.strip() for s in values if s.strip()))
def bad(test,reason):
    if test:discard[reason]+=1
    return test
def count(col,value='Yes'):
    return sum(r[col]==value for r in rows)
def finish(cols,method,scope,order,actions,headline,summary):
    summarise('Registry records',len(studies),discard,rows,cols+['Source URL'],src,method,scope,order,actions,headline,summary,'All searches used the US National Library of Medicine registry. Terms can miss synonyms. Each NCT identifier counts once. The query returns live records that may change after this extract.')
for study in studies:
    p=study['protocolSection']
    ids=p['identificationModule']
    n=ids['nctId']
    t=ids.get('briefTitle','').strip()
    st=p['statusModule']
    if bad(n in seen,'Duplicate identifier') or bad(not t or st.get('studyFirstPostDateStruct',{}).get('date','9999')>'2026-12-16','Missing title or not posted by 16 December 2026'):continue
    seen.add(n)
    link='https://clinicaltrials.gov/study/'+n
    c=join(p.get('conditionsModule',{}).get('conditions',[]))
    ivs=p.get('armsInterventionsModule',{}).get('interventions',[])
    iv=join(u['name'] for u in ivs)
    types=join(u['type'] for u in ivs)
    body=join([t,c,iv])
    sponsor=p['sponsorCollaboratorsModule']['leadSponsor']['name']
    des=p.get('designModule',{})
    size=des.get('enrollmentInfo',{})
    age=p.get('eligibilityModule',{})
    om=p.get('outcomesModule',{})
    first=om.get('primaryOutcomes',[])
    measures=first+om.get('secondaryOutcomes',[])
    ms=join(a.get('measure','') for a in measures)
    if bad('aneurysm' not in c.lower() or not match(r'intracranial|cerebral|brain|carotid|neurovascular',c),'No brain or carotid aneurysm wording in conditions'):continue
    if bad(not match('flow.divert|flow diversion|pipeline embolization|pipeline flex',t),'Flow diversion or a named Pipeline device is not explicit in the title'):continue
    if bad(not size.get('count') or st['overallStatus']=='WITHDRAWN','Zero, missing enrolment or withdrawn'):continue
    maximum=age.get('maximumAge','')
    if bad(bool(maximum) and not re.fullmatch(r'\d+ Years?',maximum),'Upper age not given in whole years'):continue
    limit=int(maximum.split()[0]) if maximum else None
    rows.append([n,t,limit if maximum else 'Unstated',age.get('minimumAge','Unstated'),size['count'],size['type'].lower(),st['overallStatus'].replace('_',' ').lower(),sponsor,link])
rows.sort(key=lambda r:(r[2] if isinstance(r[2],int) else math.inf,r[5]!='actual',-r[4],r[0]))
below=sum(type(r[2])==int and r[2]<80 for r in rows)
num=sum(type(r[2])==int for r in rows)
assert below>=3
finish(['Trial','Flow diversion study','Maximum age','Minimum age','Enrolment','Count type','Status','Lead sponsor'],
'The search covered intracranial aneurysm records. Conditions had to name an aneurysm and a cerebral, intracranial, brain, carotid or neurovascular term. The title had to name flow diversion, a flow diverter or a Pipeline embolisation or Flex device. This avoids counting a comparator mentioned only in an intervention list. Withdrawn studies and missing or zero enrolment were excluded.',
'These are protocol limits. They do not tell us the ages of enrolled patients, anatomy, risk or suitability for treatment. An unstated ceiling does not imply that older adults enrolled. The age of 80 is a comparison point, not a clinical threshold. Enrolment counts are for the whole study.',
'Lower stated maximum age first, unstated limits last. Ties favour actual counts, then larger studies and trial ID.',
[f'{rows[0][0]} · The ceiling is {rows[0][2]} years. Check whether the published baseline table describes the oldest patients separately.',
 f'{rows[1][0]} · A limit of {rows[1][2]} leaves age 80 outside the protocol. Look for a complementary source of anatomy data above that boundary.',
 f'{rows[2][0]} · Compare the age range with its {rows[2][4]} participants ({rows[2][5]}) before choosing reference cases for a virtual cohort.'],
f'{below} of {len(rows)} flow diversion studies set an upper age below 80',
f'{num} studies give an upper age in years. Of those, {count(2,75)} set it at 75 and {count(2,80)} at 80. A further {len(rows)-num} give no upper limit in the structured field. The table identifies where a virtual population team would need additional evidence about older adults.')
