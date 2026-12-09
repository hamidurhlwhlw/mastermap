import asyncio,json
from pathlib import Path
from playwright.async_api import async_playwright
async def main():
 async with async_playwright() as p:
  b=await p.chromium.launch()
  page=await b.new_page(viewport={'width':393,'height':851})
  errors=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  base=Path('/home/user/shobdokosh-android/app/src/main/assets')
  async def serve(route):
   name=route.request.url.split('/assets/',1)[-1].split('?',1)[0].split('#',1)[0]
   f=base/name
   if f.is_file(): await route.fulfill(path=str(f))
   else: await route.fulfill(status=404,body='Not found')
  await page.route('https://appassets.androidplatform.net/assets/**',serve)
  await page.goto('https://appassets.androidplatform.net/assets/index.html')
  await page.wait_for_timeout(500)
  screens={}
  for name in ['ekkotha','somarthok','biporit','poribhasha','shongkhipto','prashno','quiz','exam']:
   await page.evaluate('(n)=>go(n)',name)
   screens[name]=len(await page.locator('#screen-'+name).inner_text())
  data=await page.evaluate('({questions:REAL_QS.length,oneWord:ONE_WORD.length})')
  await b.close()
  report='# Verification\n\nStructural source checks: PASS.\n\nDesktop Chromium at Android-sized viewport with mocked local assets (NOT Android WebView):\n\n```json\n'+json.dumps({'screenTextLengths':screens,'data':data,'javascriptErrors':errors},ensure_ascii=False,indent=2)+'\n```\n\nNo APK compilation, GitHub Actions run, Android installation, or real-device offline testing has been performed.\n'
  Path('/home/user/shobdokosh-android/VERIFICATION.md').write_text(report)
  print(report)
asyncio.run(main())
