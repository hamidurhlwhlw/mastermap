import asyncio,json,re
from pathlib import Path
from playwright.async_api import async_playwright
P=Path('/home/user/shobdokosh-android')
async def main():
 async with async_playwright() as p:
  b=await p.chromium.launch(args=['--disable-dev-shm-usage'])
  page=await b.new_page(viewport={'width':393,'height':851})
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  async def serve(route):
   name=route.request.url.split('/assets/',1)[-1].split('?',1)[0].split('#',1)[0]
   f=P/'app/src/main/assets'/name
   await route.fulfill(path=str(f)) if f.is_file() else await route.fulfill(status=404,body='')
  await page.route('**/*',serve)
  await page.goto('https://appassets.androidplatform.net/assets/index.html')
  screens={}
  for name in ['ekkotha','somarthok','biporit','poribhasha','shongkhipto','prashno','quiz','exam']:
   await page.evaluate('(n)=>go(n)',name)
   t=await page.locator('#screen-'+name).inner_text()
   assert 'undefined' not in t and 'NaN' not in t,(name,t)
   screens[name]=len(t)
  for name in ['ekkotha','somarthok','biporit','poribhasha','shongkhipto','prashno']:
   await page.evaluate('(n)=>{state.query="অমিল-অনুসন্ধান-xyz";go(n);rerender()}',name)
  await page.evaluate('state.query="";go("quiz")')
  for i in range(100):
   await page.evaluate('newQuizQuestion()')
   handlers=await page.locator('#quizOpts .opt').evaluate_all('(bs)=>bs.map(b=>b.getAttribute("onclick"))')
   # Correct key should always correspond to a displayed option.
   assert len(handlers)==4
   # Extract answer from handlers by temporarily replacing answerQuiz and invoking each button.
   result=await page.evaluate('''()=>{
    const old=window.answerQuiz; const answers=[];
    window.answerQuiz=(button,chosen,correct)=>answers.push({chosen,correct});
    document.querySelectorAll('#quizOpts .opt').forEach(b=>b.click());
    window.answerQuiz=old;
    return answers;
   }''')
   assert len({r['correct'] for r in result})==1
   assert result[0]['correct'] in [r['chosen'] for r in result],result
  await page.evaluate('newQuizQuestion()')
  await page.locator('#quizOpts .opt').first.click()
  total=await page.evaluate('state.quizStats.total')
  await page.reload()
  assert await page.evaluate('state.quizStats.total')==total
  await page.evaluate('go("ekkotha")')
  await page.screenshot(path=str(P/'Android-layout.png'),full_page=True)
  assert not errors,errors
  report={'screens':screens,'randomQuizKeyChecks':100,'localStoragePersistence':True,'javascriptErrors':errors,'scope':'Desktop Chromium mobile viewport; not Android emulator or real phone'}
  (P/'WEB-TEST-RESULTS.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
  print(json.dumps(report,ensure_ascii=False,indent=2))
  await b.close()
asyncio.run(main())
