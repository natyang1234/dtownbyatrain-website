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
    assert 'dining-budget' not in page.content()
    assert page.locator('.budget-controls').count() == 0
    assert 'NT$2,750' in page.locator('#faq').text_content()
    assert 'NT$600' in page.locator('#menu .menu-header').text_content()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert page.locator('a[href*="inline.app/booking/"]').count() > 0
    page.close()
    print('PASS', language or 'zh', width, 'calculator removed, menu and booking facts intact')

if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for language in ['', 'en']:
            for width in [390,1440]:
                check(browser, language, width)
        browser.close()
