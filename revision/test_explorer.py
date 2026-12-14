"""Test the public computed visualization, without reader inputs or a network."""
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for width in [375,1160]:
  pg=b.new_page(viewport={'width':width,'height':1020})
  errors=[];pg.on('pageerror',lambda error:errors.append(str(error)))
  pg.goto((Path(__file__).parent.resolve()/'Review.html').as_uri())
  pg.set_default_timeout(2500)
  assert '99.25%' in pg.locator('#matches').inner_text()
  pg.locator('#threshold').fill('21')
  assert '96 / 134' in pg.locator('#matches').inner_text()
  pg.locator('#threshold').fill('8')
  for name in 'ABCDE FGJM'.replace(' ',''):
   pg.locator('#pick'+name).click()
   assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth')
  pg.locator('#pickE').click()
  assert '212' in pg.locator('#case').inner_text()
  assert pg.locator('#scores b').all_text_contents()==['6/6','6/6','6/6','5/6','0/6','6/6']
  pg.locator('#scoreType').select_option('majority')
  assert pg.locator('#scores b').all_text_contents()[3]=='4/6'
  pg.locator('#scoreType').select_option('mean')
  pg.locator('#wording').select_option('2')
  assert '대안 23건' in pg.locator('#wordScore').inner_text()
  assert pg.locator('#pairedRows tbody tr').count()==3
  assert pg.locator('#pairedRows tbody tr').first.locator('td').all_text_contents()==['Qwen','인과','대안']
  pg.locator('#scoreType').select_option('majority')
  assert pg.locator('#pairedRows tbody tr').nth(1).locator('td').all_text_contents()==['Phi','미결정','미결정']
  assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth')
  assert not errors,errors
  pg.locator('#experiment').screenshot(path='/tmp/kexpl'+str(width)+'.png')
  print('Explorer passed',width)
  pg.close()
 b.close()
