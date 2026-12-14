"""Disposable A/B form smoke tests. Generates no research data."""
from playwright.sync_api import sync_playwright
from tempfile import TemporaryDirectory
from pathlib import Path
import json
with sync_playwright() as p,TemporaryDirectory() as tmp:
 browser=p.chromium.launch(args=['--no-sandbox'])
 for who,width in [('A',390),('B',1200)]:
  ctx=browser.new_context(viewport={'width':width,'height':860},accept_downloads=True)
  page=ctx.new_page();page.set_default_timeout(3500)
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
  page.goto((Path(__file__).resolve().parent/('Reader-'+who+'.html')).as_uri())
  assert page.locator('section').count()==15 and page.locator('#next').is_disabled()
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  assert not page.locator('#source a').count()
  def fld(key):return page.locator('[data-key='+key+']').first
  fld('access').select_option(index=1)
  for key in ['where','voice','what','how','why']:fld(key).fill('TEST')
  fld('use').select_option(index=1)
  for i in range(1,15):page.locator('[data-key=access]').nth(i).select_option(index=3)
  with page.expect_download() as evt:page.locator('#next').click()
  f=Path(tmp)/(who+'-1.json');evt.value.save_as(f)
  assert json.loads(f.read_text())['phase']==1
  assert fld('where').is_disabled() and page.locator('#source a').count()==1
  for k in 'R H V W compare'.split():fld(k).select_option(index=2)
  for k in ['cite','limits']:fld(k).fill('TEST')
  assert page.locator('#next').is_enabled()
  page.reload()
  assert fld('limits').input_value()=='TEST'
  with page.expect_download() as evt:page.locator('#next').click()
  f=Path(tmp)/(who+'-2.json');evt.value.save_as(f)
  assert json.loads(f.read_text())['phase']==2
  fld('limits').fill('')
  page.locator('#file').set_input_files(f)
  page.wait_for_function("document.querySelector('[data-key=limits]').value==='TEST'")
  if who=='B':
   page.locator('#file').set_input_files(Path(tmp)/'A-2.json')
   page.get_by_text('판독자와 버전이 일치하는지 확인하세요.').wait_for()
  assert not errors,errors
  print('smoke passed',who,width)
  ctx.close()
 from compare import run
 run(Path(tmp)/'A-2.json',Path(tmp)/'B-2.json')
 browser.close()
