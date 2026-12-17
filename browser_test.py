"""Run with Python Playwright and installed Chromium."""
import shutil
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from demo import build

with tempfile.TemporaryDirectory() as folder, sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=shutil.which('chromium'))
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    for width in (1200, 375):
        page.goto('about:blank')
        page.set_viewport_size({'width': width, 'height': 840})
        page.set_content(Path('example/index.html').read_text())
        assert page.locator('.bar').count() == 5
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.screenshot(path=f'.runs/{width}.png', full_page=True)
        page.locator('select').select_option(label='Highest first')
        assert page.locator('.bar span').first.inner_text() == 'Thursday'
        field = page.locator('input').first
        field.fill('-1')
        assert page.locator('#export').is_disabled()
        field.fill('500')
        assert page.locator('.bar b').first.inner_text() == '500'
        with page.expect_download() as download:
            page.locator('#export').click()
        assert download.value.path().read_text().splitlines()[1] == '"Monday",500'
        page.locator('#reset').press('Enter')
        assert field.input_value() == '146'
        assert page.locator('select').input_value() == 'Input order'
    build('Chart: </script> 0, =A1 0', folder)
    page.goto('about:blank')
    page.set_content((Path(folder)/'index.html').read_text())
    assert page.locator('.fill').first.bounding_box()['width'] == 0
    assert page.locator('.bar span').first.inner_text() == '</script>'
    with page.expect_download() as download:
        page.locator('#export').click()
    assert '"\'=A1",0' in download.value.path().read_text()
    assert not errors, errors
    browser.close()
    print('Chromium passed at 1200 and 375 px')
