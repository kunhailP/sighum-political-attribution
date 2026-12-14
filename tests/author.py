"""Offline round trip with temporary inputs, in a disposable browser."""
import tempfile,json
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
 b=p.chromium.launch(args=['--no-sandbox'])
 page=b.new_page(viewport={'width':390,'height':820})
 page.set_default_timeout(4000)
 errors=[]
 page.on('dialog',lambda msg:msg.accept())
 page.on('pageerror',lambda exc:errors.append(str(exc)))
 page.goto((Path(__file__).resolve().parents[1]/'review/Author.html').as_uri())
 assert page.locator('section').count()==11
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 s=page.locator('section').first
 s.locator('select').select_option(index=2)
 s.locator('input').fill('TEMP')
 for t in s.locator('textarea').all():t.fill('TEST <span>')
 assert '1 / 11' in page.locator('#count').inner_text()
 with page.expect_download() as dl:page.locator('#save').click()
 out=Path(tmp)/'worksheet.json';dl.value.save_as(out)
 assert json.loads(out.read_text())['entries']['H1']['loc']=='TEMP'
 page.reload()
 assert s.locator('input').input_value()=='TEMP'
 s.locator('input').fill('')
 page.locator('#openFile').set_input_files(out)
 page.wait_for_function('document.querySelector("section input").value==="TEMP"')
 assert not errors,errors
 print('Author form | 11 items | mobile layout, reload and JSON round trip passed')
 b.close()
