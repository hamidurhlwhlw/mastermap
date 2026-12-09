"""Only the public GET endpoint used by Teletalk's public job-detail page.
No accounts, applicant data, authenticated endpoints or applications involved.
"""
from pathlib import Path
import urllib.request,json,concurrent.futures,time
P=Path('/home/user/research/official');P.mkdir(exist_ok=True)
orgs=json.loads((P/'teletalk-public-orgs.json').read_text());jobs=[(org,j) for org in orgs for j in org['govt_jobs']]
def fetch(pair):
 org,job=pair;u=f'https://alljobs.teletalk.com.bd/api/v1/govt-jobs/public-details?id={job["id"]}'
 try:
  with urllib.request.urlopen(u,timeout=25) as res:r=json.loads(res.read()).get('details',{})
  time.sleep(.15)
  return {'issuing_organization':org.get('name_bn') or org['name'],'organization_name_en':org['name'],'organization_source_id':org['id'],'post_title_bn':r.get('job_title_bn') or job.get('job_title_bn'),'post_title_en':r.get('job_title') or job.get('job_title'),'post_source_id':job['id'],'sector':None,'sector_status':'public-sector catalogue; exact legal category not yet classified','rank_or_grade':None,'entry_qualification':None,'experience_required':None,'core_function':None,'circular_memo':r.get('advertisement_no'),'circular_date':r.get('advertisement_published_date'),'application_start':r.get('published_date'),'application_deadline':r.get('deadline_date'),'application_portal':r.get('application_site'),'organization_website':org.get('website'),'circular_pdf_url':('https://alljobs.teletalk.com.bd/media/'+r['advertisement_file']) if r.get('advertisement_file') else None,'source_url':u,'source_type':'official public recruitment catalogue','exam_date':None,'question_appearance_evidence':False,'coverage':'current public listing snapshot, not an exhaustive historical catalogue','status':'public metadata collected; original circular table and service-rule verification pending'}
 except Exception as e:return {'post_source_id':job['id'],'issuing_organization':org['name'],'post_title_bn':job.get('job_title_bn'),'post_title_en':job.get('job_title'),'source_url':u,'status':'detail-fetch-failed','error':str(e)}
if __name__=='__main__':
 results=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
  for i,item in enumerate(pool.map(fetch,jobs)):
   results.append(item)
   if (i+1)%25==0:print('Collected',i+1,'of',len(jobs),flush=True)
 (P/'official-post-catalogue.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
 print('DONE',len(results),'positions',len(orgs),'organizations',flush=True)
