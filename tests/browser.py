"""UI smoke test in a new browser using disposable inputs. Never read or write research labels."""
import json,tempfile
from playwright.sync_api import sync_playwright
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def run(p,tmp,who,width):
 b=p.chromium.launch(args=['--no-sandbox'])
 ctx=b.new_context(viewport={'width':width,'height':820},accept_downloads=True);page=ctx.new_page();errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('dialog',lambda d:d.accept())
 page.goto((root/f'reading/reader-{who}.html').as_uri())
 page.set_default_timeout(3000)
 assert page.locator('nav button').count()==7
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 assert not page.locator('aside').count()
 def field(k):return page.locator('[data-kind='+k+']').first
 field('status').select_option('yes')
 for k,t in [('voice','report'),('controller','unknown'),('object','other'),('mood','possible')]:field(k).select_option(t)
 field('loc').fill('TEST');field('reason').fill('temporary <script> data')
 page.get_by_text('+ 근거 추가').click()
 assert page.locator('fieldset').count()==2
 page.get_by_text('이 근거 삭제').last.click()
 assert page.locator('fieldset').count()==1
 assert page.locator('#advance').is_disabled()
 page.reload()
 assert field('loc').input_value()=='TEST'
 for j in range(1,7):
  page.locator('#next').click()
  if j==1:
   field('status').select_option('none');field('note').fill('TEST')
  else:field('status').select_option('skip')
 with page.expect_download() as dl:page.locator('#advance').click()
 f=tmp/'first.json';dl.value.save_as(f)
 assert json.load(f.open())['phase']==1
 assert page.locator('aside a').count()==3 and field('status').is_disabled()
 field('para').fill('TEST');field('relation').select_option('alternative');field('eligible').select_option('no')
 assert not page.locator('[data-kind=change]').count()
 field('eligible').select_option('yes');field('why').fill('TEST')
 assert page.locator('#advance').is_disabled()
 field('change').select_option('unknown')
 with page.expect_download() as dl:page.locator('#advance').click()
 out=tmp/(who+'.json');dl.value.save_as(out)
 assert json.loads(out.read_text())['phase']==2
 page.locator('#clear').click()
 assert page.locator('#advance').is_disabled()
 page.locator('#upload').set_input_files(out)
 page.get_by_text('불러왔습니다.').wait_for()
 assert field('loc').input_value()=='TEST' and page.locator('#advance').is_enabled()
 if who=='B':
  page.locator('#upload').set_input_files(tmp/'A.json');page.get_by_text('이 판독자와 버전에 해당하는 JSON인지 확인하세요.').wait_for()
 assert not errors,errors
 print('Smoke check',who,width,'passed');b.close()
if __name__=='__main__':
 with sync_playwright() as p,tempfile.TemporaryDirectory() as tmp:
  for who,width in [('A',1260),('B',390)]:run(p,Path(tmp),who,width)
