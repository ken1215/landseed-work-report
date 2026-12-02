"""工程進度專區：把進行中工程的每日施工日報網站收在同一頁 web/r/<key>.html，各期報告頁的章節列掛入口。

用法：python tools/build_projects.py "<專區資料夾>"
- 專區資料夾＝「個人工作日報(2日)\\_工程進度專區」，內含 projects.json、zone_key.txt。
- projects.json：
  {"title": "工程進度專區", "intro": "一句說明",
   "projects": [{"id": "lab12f", "name": "工程名稱", "site": "場域", "status": "施工中",
                 "start": "2026/12/01", "end": "2027/01/15", "desc": "一句範圍",
                 "url": "https://…/（日報網站外網址）"}]}
  status 為「已完工」者排最後、工期列顯示完工。新案排最前。
- 工期進度（已歷／總日數、距完工）由瀏覽器依當天日期即時計算，不用每天重建；
  出工、照片等最新內容一律點進各案日報網站看（該站每日更新）。
- 網址固定：key 存專區資料夾 zone_key.txt，並同步寫 tools/projects_key.txt 供 build_static.py 掛入口。
"""
import html, json, secrets, sys
from pathlib import Path

sys.argv.append("--projects")
from build_static import CSS, DEXIN_MARK, FLOWER, PETALS, ROOT, SITE, TOKENS, md

EXTRA = """
.zone{display:flex;flex-direction:column;gap:24px;padding-top:40px}
.pj{background:var(--white);border-radius:16px;padding:26px 28px;display:flex;flex-direction:column;gap:14px;scroll-margin-top:16px}
.pj-meta{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.pj-h{font-size:24px;line-height:1.35;font-weight:900;color:var(--ink-strong)}
.pj-d{font-size:16px;color:var(--ink2);text-wrap:pretty}
.pj-bar{height:12px;border-radius:999px;background:var(--pill-line);overflow:hidden}
.pj-bar i{display:block;height:100%;background:var(--navy);border-radius:999px}
.pj-ends{display:flex;justify-content:space-between;gap:12px;font-size:14px;color:var(--mute);flex-wrap:wrap}
.pj-ends b{color:var(--ink-strong);font-weight:700}
.pj-left{font-size:18px;color:var(--ink2)}.pj-left em{font-style:normal;font-size:30px;font-weight:900;color:var(--navy);margin:0 4px}
.pj-go{align-self:flex-start;display:inline-flex;align-items:center;gap:8px;min-height:48px;padding:10px 24px;border-radius:999px;background:var(--navy);color:var(--white);text-decoration:none;font-weight:700;font-size:16px}
.pj-go svg{width:18px;height:18px;stroke:currentColor;fill:none;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}
.back{display:none;align-self:flex-start;align-items:center;gap:8px;min-height:48px;padding:10px 22px;border-radius:999px;background:var(--navy);color:var(--white);text-decoration:none;font-weight:700;font-size:16px}
.back.show{display:inline-flex}
.back-fix{position:fixed;left:16px;bottom:20px;z-index:6;box-shadow:var(--card-shadow)}
.toc{display:flex;flex-wrap:wrap;gap:8px}
.toc a{min-height:44px;padding:9px 18px;border-radius:999px;background:var(--white);border:1px solid var(--pill-line);color:var(--ink2);text-decoration:none;font-weight:500;font-size:15px}
.pj-note{font-size:14px;color:var(--mute)}
@media (max-width:820px){.pj{padding:20px}.pj-h{font-size:21px}}
"""
GO = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'


def main():
    zone = Path(sys.argv[1])
    c = json.loads((zone / "projects.json").read_text(encoding="utf-8"))
    kf = zone / "zone_key.txt"
    key = kf.read_text().strip() if kf.exists() else secrets.token_urlsafe(16)
    kf.write_text(key)
    (ROOT / "tools/projects_key.txt").write_text(key)
    pjs = sorted(c["projects"], key=lambda p: p.get("status") == "已完工")
    cards, toc = [], []
    for p in pjs:
        url = p["url"] + ("&" if "?" in p["url"] else "?") + "from=" + key
        done = p.get("status") == "已完工"
        cards.append(
            f'<article class="pj" id="{html.escape(p["id"])}" data-s="{html.escape(p["start"])}" data-e="{html.escape(p["end"])}"{" data-done" if done else ""}>'
            f'<div class="pj-meta"><span class="chip t-navy">{md(p["site"])}</span>'
            f'<span class="flag {"flag-ok" if done else "t-blue"}">{md(p["status"])}</span></div>'
            f'<h2 class="pj-h">{md(p["name"])}</h2><p class="pj-d">{md(p["desc"])}</p>'
            f'<div class="pj-left"></div><div class="pj-bar"><i style="width:0"></i></div>'
            f'<div class="pj-ends"><span>{md(p["start"])} 起</span><b class="pj-el"></b><span>{md(p["end"])} 完工</span></div>'
            f'<a class="pj-go" href="{html.escape(url)}">看每日施工日報{GO}</a></article>')
        toc.append(f'<a href="#{html.escape(p["id"])}">{md(p["name"])}</a>')
    n_live = sum(1 for p in pjs if p.get("status") != "已完工")
    petals = "".join(f'<svg viewBox="0 0 24 24" style="top:{t}px;left:{l}%;width:{z}px;height:{z}px;animation-duration:{d}s">{FLOWER}</svg>'
                     for t, l, z, d in PETALS)
    page = f"""<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<meta name="referrer" content="no-referrer">
<title>{html.escape(c["title"])}｜德新物業</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700;900&display=swap">
<style>{TOKENS}{CSS}{EXTRA}</style></head>
<body class="s-wi" id="top">
<header class="brand"><div class="in"><img src="../img/logo-cis.png" alt="LANDSEED 聯新國際醫療集團"><div class="dx" aria-label="報告單位 德新物業">{DEXIN_MARK}<b>德新物業</b></div></div></header>
<section class="hero"><div class="petals" aria-hidden="true">{petals}</div>
<div class="in hero-in"><div class="hero-t">
<div class="tags"><span class="kind">林踐宇個人工作報告</span></div>
<h1>{html.escape(c["title"])}</h1>
<p>{md(c["intro"])}</p></div>
<div class="tiles"><div class="tile"><span class="tile-l">施工中工程</span><span class="tile-v navy"><b>{n_live}</b> <i>案</i></span></div></div></div></section>
<main class="in zone">
<a class="back" href="#">← 回到工作報告</a>
<nav class="toc" aria-label="工程清單">{"".join(toc)}</nav>
{"".join(cards)}
<p class="pj-note">工期進度依今日日期計算；出工人數、施工照片與各區進度請點各案「看每日施工日報」（每日更新）。</p>
</main>
<a class="back back-fix" href="#">← 回到工作報告</a>
<footer class="copy"><div class="in">報告單位：德新物業 LANDSEED PROPERTY　｜　Copyright © Landseed International Medical Group　本頁僅供提報對象閱覽</div></footer>
<script>(function(){{
function d(s){{var a=s.split('/');return new Date(+a[0],+a[1]-1,+a[2]);}}
var t=new Date();t=new Date(t.getFullYear(),t.getMonth(),t.getDate());
document.querySelectorAll('.pj').forEach(function(el){{
var s=d(el.dataset.s),e=d(el.dataset.e),tot=Math.round((e-s)/864e5)+1,el2=Math.round((t-s)/864e5)+1,left=Math.round((e-t)/864e5);
if(el.hasAttribute('data-done')){{el2=tot;left=0;}}
el2=Math.max(0,Math.min(tot,el2));var pct=Math.round(el2/tot*100);
el.querySelector('.pj-bar i').style.width=pct+'%';
el.querySelector('.pj-el').textContent='工期已歷 '+el2+'／'+tot+' 日（'+pct+'%）';
el.querySelector('.pj-left').innerHTML=el.hasAttribute('data-done')?'已完工':(left>=0?'距完工<em>'+left+'</em>日':'已逾預定完工 <em>'+(-left)+'</em> 日');
}});
var m=/[?&]from=([\\w-]{{10,40}})/.exec(location.search),bs=document.querySelectorAll('.back'),fx=bs[1];
if(!m)return;bs[0].href=fx.href=m[1]+'.html';bs[0].classList.add('show');
addEventListener('scroll',function(){{fx.classList.toggle('show',scrollY>500);}},{{passive:true}});}})();</script>
</body></html>"""
    out = ROOT / "web/r" / f"{key}.html"
    out.write_text(page, encoding="utf-8")
    print(out)
    print(SITE + key + ".html")


if __name__ == "__main__":
    main()
