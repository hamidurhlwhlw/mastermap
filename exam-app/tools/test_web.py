"""Headless UI test for the offline web bundle. Not an Android device test."""
import asyncio, json, sys
from pathlib import Path
from playwright.async_api import async_playwright

BASE = 'http://127.0.0.1:8099/index.html'
OUT = Path('/home/user/exam-app/test-output')
OUT.mkdir(exist_ok=True)
errors = []
results = {}


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=['--no-sandbox'])
        page = await b.new_page(viewport={'width': 412, 'height': 892}, device_scale_factor=2,
                                locale='bn-BD')
        page.set_default_timeout(90000)
        page.on('console', lambda m: errors.append(('console', m.type, m.text)) if m.type == 'error' else None)
        page.on('pageerror', lambda e: errors.append(('pageerror', str(e))))
        await page.goto(BASE)
        await page.wait_for_selector('.statgrid', timeout=20000)
        results['home_stats'] = await page.locator('.stat .n').all_inner_texts()
        await page.screenshot(path=str(OUT/'01-home.png'), full_page=True)

        # search across books (loads both book bundles)
        await page.fill('#searchInput', 'বিসিএস')
        await page.click('#searchForm button')
        await page.wait_for_selector('#q2', timeout=5000)
        await page.click('text=বইয়ের পৃষ্ঠাও খুঁজুন')
        await page.wait_for_timeout(6000)
        results['search_groups'] = await page.locator('.sec-title h2').all_inner_texts()
        await page.screenshot(path=str(OUT/'02-search.png'))

        # open a known page with OCR text
        await page.goto(BASE + '#page/shekor:2')
        await page.wait_for_selector('.longtext', timeout=20000)
        results['page2_chars'] = len(await page.locator('.longtext').inner_text())
        results['page2_badge'] = await page.locator('.card .badge').first.inner_text()
        await page.screenshot(path=str(OUT/'03-page.png'), full_page=True)

        # books grid
        await page.goto(BASE + '#book/shekor')
        await page.wait_for_selector('.tocgrid', timeout=20000)
        results['toc_buttons'] = await page.locator('.tocgrid button').count()
        await page.screenshot(path=str(OUT/'04-book-toc.png'))

        # words
        await page.goto(BASE + '#words')
        await page.wait_for_selector('#wq', timeout=10000)
        results['word_items'] = await page.locator('.item').count()
        await page.fill('#wq', 'সমার্থক')
        await page.wait_for_timeout(400)
        results['word_items_after_filter'] = await page.locator('.item').count()
        await page.screenshot(path=str(OUT/'05-words.png'))

        # exams tabs
        await page.goto(BASE + '#exams')
        await page.wait_for_selector('.item', timeout=20000)
        results['book_citation_items'] = await page.locator('.item').count()
        results['citation_examples'] = (await page.locator('.item h3').all_inner_texts())[:5]
        await page.screenshot(path=str(OUT/'06-exams.png'))
        await page.click('text=পরীক্ষার ধরন')
        await page.wait_for_selector('.card', timeout=10000)
        results['taxonomy_cards'] = await page.locator('.card').count()
        await page.click('text=নিয়োগ বিজ্ঞপ্তি')
        await page.wait_for_timeout(500)
        results['post_items'] = await page.locator('.item').count()
        await page.screenshot(path=str(OUT/'07-posts.png'))

        # draft question index
        await page.goto(BASE + '#qindex')
        await page.wait_for_selector('.item', timeout=30000)
        results['qindex_items'] = await page.locator('.item').count()
        results['qindex_first'] = (await page.locator('.item h3').all_inner_texts())[:2]
        await page.screenshot(path=str(OUT/'11-qindex.png'))

        # page bookmark then bookmarks list
        await page.goto(BASE + '#page/shekor:2')
        await page.wait_for_selector('.longtext', timeout=20000)
        await page.click('text=বুকমার্ক')
        await page.goto(BASE + '#marks')
        await page.wait_for_timeout(300)
        results['bookmarks'] = await page.locator('.item').count()

        # local page correction
        await page.goto(BASE + '#page/shekor:3')
        await page.wait_for_selector('.longtext', timeout=20000)
        await page.click('text=সংশোধন করুন')
        await page.fill('#editArea', 'পরীক্ষামূলক সংশোধিত পাঠ')
        await page.click('text=সংরক্ষণ')
        await page.wait_for_timeout(300)
        results['edit_saved'] = 'পরীক্ষামূলক সংশোধিত পাঠ' in (await page.locator('.longtext').inner_text())

        # quiz answer flow
        await page.goto(BASE + '#quiz')
        await page.wait_for_selector('.opt', timeout=10000)
        await page.locator('.opt').first.click()
        await page.wait_for_timeout(300)
        results['quiz_revealed'] = await page.locator('.qa').count()
        await page.screenshot(path=str(OUT/'08-quiz.png'), full_page=True)

        # status + dark mode + font size
        await page.goto(BASE + '#status')
        await page.wait_for_selector('.statgrid', timeout=10000)
        await page.screenshot(path=str(OUT/'09-status.png'), full_page=True)
        await page.click('#themeBtn')
        results['theme'] = await page.evaluate("document.documentElement.dataset.theme")
        await page.screenshot(path=str(OUT/'10-dark.png'))

        # offline behaviour: every non-local request is aborted, then the app is reloaded.
        external = []

        async def guard(route, request):
            if '127.0.0.1' in request.url or 'appassets.androidplatform.net' in request.url:
                await route.continue_()
            else:
                external.append(request.url)
                await route.abort()

        await page.route('**/*', guard)
        await page.reload()
        await page.wait_for_selector('.statgrid', timeout=20000)
        await page.goto(BASE + '#page/shekor:2')
        await page.wait_for_selector('.longtext', timeout=20000)
        results['offline_reload_ok'] = True
        results['external_requests_blocked'] = external
        await b.close()


asyncio.run(main())
results['errors'] = errors
print(json.dumps(results, ensure_ascii=False, indent=1))
sys.exit(1 if errors else 0)
