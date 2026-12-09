"""Collect allowed public exam pages; parse data only, never execute remote JS.
Raw candidates are NOT automatically approved question-bank records.
"""
import concurrent.futures,urllib.request,re,html,json,time,hashlib
from pathlib import Path
ROOT=Path('/home/user/research');CACHE=ROOT/'source-pages';CACHE.mkdir(exist_ok=True)
urls=json.loads((ROOT/'w3-urls.json').read_text())
urls=[u for u in urls if re.search(r'primary|registration-exam|bank|lged|officer|bcs|revenue|agricultural|protocol|ministry|secretariat|engineer|administrative|statistic|assistant|inspector|auditor',u,re.I) and ' ' not in u]
# Limit request volume; prioritize diverse recent exam types, then older papers.
urls=list(dict.fromkeys(urls))[:240]
TR=str.maketrans('০১২৩৪৫৬৭৮৯','0123456789')
def clean(s):return re.sub(r'\s+',' ',re.sub('<[^>]*>',' ',html.unescape(s))).strip()
def decode(s):
 s=re.sub(r'\r?\n',r'\\n',s)
 return clean(json.loads('"'+s+'"'))
def get(u):
 try:
  key=hashlib.sha256(u.encode()).hexdigest()[:16];p=CACHE/(key+'.html')
  if p.exists():raw=p.read_text()
  else:
   req=urllib.request.Request(u,headers={'User-Agent':'ExamSourceResearch/1.0'})
   with urllib.request.urlopen(req,timeout=25) as r:raw=r.read().decode()
   p.write_text(raw);time.sleep(.15)
  title=re.search('<title>(.*?)</title>',raw,re.S)
  title=clean(title[1]) if title else ''
  text=clean(raw)
  date=re.search(r'পরীক্ষার\s*তারিখ\s*[:ঃ]?\s*([০-৯0-9]{1,2}\s+[^\s]+\s+[০-৯0-9]{4})',text)
  date=date[1] if date else ''
  year=re.search(r'(?:19|20)\d{2}',date.translate(TR))
  if not year or not 2013<=int(year[0])<=2026:return {'url':u,'title':title,'date':date,'status':'outside-range-or-undated','questions':[]}
  section=re.search(r'window.quizQuestions\s*=\s*(\[.*?\]);',raw,re.S)
  qs=[];parse_errors=0
  if section:
   pattern=r'text:\s*"((?:\\.|[^"\\])*)",\s*options:\s*(\[.*?\]),\s*correct:\s*(\d+)'
   for b in re.finditer(pattern,section[1],re.S):
    try:
     q=decode(b[1]);opts=[clean(v) for v in json.loads(re.sub(r'\r?\n',r' ',b[2]))];i=int(b[3])
     if len(opts)!=4 or not 0<=i<4:raise ValueError('invalid choices')
     cat=next((c for c,pat in [('এককথায় প্রকাশ',r'এক\s*কথা|এককথা|বাক্য\s*সংকোচ|বাক্য\s*সংক্ষেপ|বাক্যাংশের\s*সংক্ষিপ্ত|এক\s*শব্দে'),('সমার্থক',r'সমার্থ|প্রতিশব্দ|সমার্থবোধক'),('বিপরীত',r'বিপরীত|বিপরীতার্থ|বিপরীতার্থক'),('পরিভাষা',r'পরিভাষ|পারিভাষ'),('সংক্ষিপ্ত রূপ',r'পূর্ণরূপ|পূর্ণ\s*রূপ|পূর্ণাঙ্গ\s*রূপ|full\s*form|stands?\s*for'),('শব্দার্থ ও বাগধারা',r'শব্দটির অর্থ|শব্দের অর্থ|বাগধারা|বাগ্‌ধারা'),('শুদ্ধ বানান',r'বানান|spelling') ] if re.search(pat,q,re.I)), 'অন্যান্য')
     qs.append({'sourceQuestion':q,'options':opts,'correctIndex':i,'answer':opts[i],'category':cat,'reviewStatus':'candidate-unreviewed','sourceUrl':u,'sourceExamTitle':title,'sourceReportedDate':date})
    except Exception:parse_errors+=1
  status='parsed-unreviewed'
  # Known obvious copy/paste mismatch. Other dates still require corroboration.
  if '18th-' in u and int(year[0])!=2024:status='quarantined-title-date-conflict'
  return {'url':u,'title':title,'date':date,'year':int(year[0]),'status':status,'questionCount':len(qs),'vocabularyCount':sum(q['category']!='অন্যান্য' for q in qs),'parseErrors':parse_errors,'questions':qs}
 except Exception as e:return {'url':u,'status':'fetch-or-parse-error','error':str(e),'questions':[]}
if __name__=='__main__':
 results=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  for i,res in enumerate(pool.map(get,urls)):
   results.append(res)
   if (i+1)%20==0:print('scanned',i+1,'questions',sum(len(r['questions']) for r in results),flush=True)
 (ROOT/'exam-source-candidates.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
 summary={'pagesScanned':len(results),'parsedExamPages':sum(bool(r['questions']) for r in results),'candidateQuestions':sum(len(r['questions']) for r in results),'candidateVocabularyQuestions':sum(q['category']!='অন্যান্য' for r in results for q in r['questions']),'quarantinedPages':sum(r['status'].startswith('quarantined') for r in results),'status':'Candidates only; not an approved or fully verified dataset.'}
 (ROOT/'collection-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2));print(json.dumps(summary,indent=2))
