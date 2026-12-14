"""Offline Korean glyph fallback. See font/OFL.txt and font/README.md."""
from pathlib import Path
from base64 import b64encode
import html
def embed(page):
 folder=Path(__file__).parent/'font'
 binary=b64encode((folder/'Korean.woff').read_bytes()).decode('ascii')
 legal=html.escape((folder/'OFL.txt').read_text())
 css='@font-face{font-family:KoreanPage;src:url(data:font/woff;base64,'+binary+') format("woff");font-weight:100 900;unicode-range:U+AC00-D7A3,U+3000,U+300E-300F,U+FF5C;}'
 page=page.replace('system-ui,sans-serif','KoreanPage,system-ui,sans-serif').replace('<style>','<style>'+css,1)
 return page.replace('</html>','<details style="max-width:670px;margin:32px auto 10px;font-size:12px"><summary>Noto Sans KR · SIL Open Font License 1.1</summary><pre style="white-space:pre-wrap">'+legal+'</pre></details></html>')
