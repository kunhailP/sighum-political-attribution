"""Render the Korean author's guide. No raw text, labels or scripts from third parties."""
from embed import embed
from collate import ROOT
import markdown,base64
content=markdown.markdown((ROOT/'Interpretation.ko.md').read_text(),extensions=['tables'])
img=base64.b64encode((ROOT/'article/positions.png').read_bytes()).decode()
content=content.replace('article/positions.png','data:image/png;base64,'+img)
content=content.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
header="""<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>인용은 어디에서 끝나는가 · 저자 검토</title><style>
:root{--green:#075c55;--warm:#9f4315;--ink:#142f3a}*{box-sizing:border-box}body{font:17px/1.85 system-ui,sans-serif;background:#faf9f5;color:var(--ink);word-break:keep-all;overflow-wrap:anywhere;margin:0}main{max-width:970px;margin:auto;padding:45px 5% 120px}h1,h2{line-height:1.35;letter-spacing:-.045em}h1{font-size:clamp(30px,4.6vw,46px);margin:16px 0}h2{font-size:25px;border-top:2px solid #205d59;margin-top:50px;padding-top:20px}a{color:var(--green);text-underline-offset:4px}small{font-weight:750;letter-spacing:.14em;color:var(--warm)}img{width:100%;height:auto;background:white;border:1px solid #cbd5d0;border-radius:8px;padding:9px}button{font:inherit;font-size:15px;border:1px solid #9ab3ae;background:white;border-radius:7px;padding:6px 11px;cursor:pointer;color:var(--green);margin:2px}button[aria-pressed=true]{background:var(--green);color:white}aside{padding:20px;border:1px solid #a3c4ba;border-radius:9px;background:#eff6f2}#out{margin:16px 2px 4px}li{margin-bottom:12px}.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:15px;line-height:1.65;min-width:530px}th{background:#184743;color:white}td,th{text-align:left;vertical-align:top;padding:11px;border-bottom:1px solid #c0cdca}td:first-child{width:22%;font-weight:650}td:nth-child(2){width:30%}tr:nth-child(2n){background:white}strong{color:#153a37}p{margin:1.1em 0}@media(max-width:540px){main{padding:22px 17px 68px}body{font-size:16px}h2{font-size:21px}img{padding:3px}.scroll{font-size:14px}}@media print{body{font-size:10pt;background:white}aside{display:none}main{padding:0}tr{break-inside:avoid}h2{break-after:avoid}}
</style><main><small>RECEPTION HISTORY　/　AUTHOR REVIEW　/　E</small>"""
panel="""<aside><strong>판독 범위를 바꾸면 무엇이 달라질까</strong><p><button type="button" aria-pressed="true">마지막 한 문장</button><button type="button" aria-pressed="false">인용 전체</button><button type="button" aria-pressed="false">앞뒤 문맥과 결론</button></p><div id="out" aria-live="polite">밀러·커와 퍼소의 인용은 모두 ‘더 나은 결과’로 끝난다. 이 문장만 보면 두 필자가 성과를 높이 평가한다는 추측이 생길 수 있다.</div></aside>"""
js="""</main><script>
const d=document.querySelector('#out'),texts=[d.textContent,'두 글 모두 그보다 앞서 의존으로 실질적 선택의 여지가 사라진다는 대목을 인용했다. 경고가 사라졌다는 해석은 여기서 기각된다. 그러나 판단 능력이 왜 사라지는지를 설명하는 뒤의 문장은 둘 다 인용하지 않았다.','밀러·커는 126쪽에서 의견이 갈릴 때 로봇에 대한 위임을 일반적으로 지지하는 조건부 주장을 편다. 퍼소는 앞서 기술 채택이 강제가 되는 제127절을 배치했다. 후자는 두 대목을 이어 읽을 수 있게 하지만 인과를 직접 단언하지는 않는다.']
const buttons=document.querySelectorAll('button')
buttons.forEach((b,i)=>b.onclick=()=>{buttons.forEach(x=>x.setAttribute('aria-pressed',String(b===x)));d.textContent=texts[i]})
</script></html>"""
content=content.replace('<h2>1　',panel+'<h2>1　')
assert panel in content
(ROOT/'Author-guide.html').write_text(embed(header+content+js))
