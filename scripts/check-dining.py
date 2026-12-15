"""Run with python3 scripts/check-dining.py. Local pages only, no analytics."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

def check(browser, language, width):
    en = language == 'en'
    folder = ROOT / language
    page = browser.new_page(viewport={'width': width, 'height': 844}, reduced_motion='reduce')
    page.route('https://**/*', lambda route: route.abort())
    page.set_default_timeout(5000)
    url = (folder / 'index.html').as_uri()
    page.goto(url)
    schema = [json.loads(tag) for tag in page.locator('script[type="application/ld+json"]').all_text_contents()]
    restaurant = next(obj for obj in schema if 'Restaurant' in obj['@type'])
    menu = restaurant['hasMenu']
    assert menu['url'].endswith('/en/#menu' if en else '.com/#menu')
    tea = next(group['hasMenuItem'] for group in menu['hasMenuSection'] if 'Tea Highball' in group['name'])
    assert len(tea) == 11 and all(int(item['offers']['price']) == 280 for item in tea)
    count = format(restaurant['aggregateRating']['ratingCount'], ',')
    for selector in ['.hero-rating', '.reviews-badge']:
        page.locator(selector).scroll_into_view_if_needed()
        page.wait_for_function("([sel, n]) => document.querySelector(sel).innerText.includes(n)", arg=[selector, count])
    assert count in page.locator('.reviews-badge').get_attribute('aria-label')
    for file in ['llms.txt', 'llms-full.txt']:
        data = (folder / file).read_text()
        assert any('NT$280' in line and ('Tea Highball' if en else '茶嗨波') in line for line in data.splitlines())
        for phrase in ['2–14', 'NT$2,640', 'NT$6,600', '5:30 PM' if en else '5 點半後',
                       '4 or more' if en else '含 4 人']:
            assert phrase in data, (file, phrase)
        assert 'after 4:00 PM' not in data
    link = page.locator('a[href="#dining-budget"]')
    page.locator("#faq").scroll_into_view_if_needed()
    if not link.evaluate("a => a.closest('details').open"):
        page.locator('details:has(a[href="#dining-budget"]) summary').click()
    link.click()
    panel = page.locator('#dining-budget')
    panel.locator('output').wait_for(state='visible')
    assert 'NT$2,640' in panel.locator('output').inner_text()
    assert 'NT$2,750' in panel.inner_text()
    selects = panel.locator('select')
    for n in range(2,15):
        selects.first.select_option(str(n))
        for price in [600,800,1000,1200,1500]:
            selects.last.select_option(str(price))
            result = panel.locator('output').inner_text()
            for value in (n*price, n*price//10, n*price*11//10):
                assert f'NT${value:,}' in result, (n, price, result)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert panel.evaluate('el => el.scrollWidth <= el.clientWidth')
    page.goto(url + '#dining-budget')
    page.reload()
    panel.locator('output').wait_for(state='visible')
    assert page.locator('a[href*="inline.app/booking/"]').count() > 0
    page.close()
    print('PASS', language or 'zh', width, '65 combinations, deep link, menu and booking facts')

if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for language in ['', 'en']:
            for width in [390,1440]:
                check(browser, language, width)
        browser.close()
