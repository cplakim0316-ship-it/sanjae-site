"""_posts/의 글로 산재 소식 목록, 글 페이지, 첫 화면 최신 글, sitemap을 만든다.
사용: python3 tools/build.py (저장소 맨 위 폴더에서)
글 형식: 파일명 YYYY-MM-DD-slug.html, 첫 줄들 "title:" "summary:", "---" 다음에 본문 HTML."""
import glob, html, json, os, re
BASE = "https://xn--o80bq8pka007cqa248hvra.kr"
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
read = lambda p: open(p, encoding="utf8").read()
def write(p, s):
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True); open(p, "w", encoding="utf8").write(s)
posts = []
for p in sorted(glob.glob("_posts/*.html"), reverse=True):
    head, body = read(p).split("\n---\n", 1)
    m = dict(l.split(": ", 1) for l in head.splitlines())
    name = os.path.basename(p)
    y, mo, d = name[:10].split("-")
    posts.append(dict(m, url=f"/news/{name}", date=name[:10], kdate=f"{y}년 {int(mo)}월 {int(d)}일", body=body))
index = read("index.html")
header = re.search(r"<header>.*?</header>", index, re.S)[0].replace('href="#', 'href="/#').replace('src="logo', 'src="/logo').replace('href="/#main"', 'href="/"')
footer = re.search(r"<footer>.*?</footer>", index, re.S)[0].replace('src="logo', 'src="/logo')
fonts = "\n".join(re.findall(r'<link rel="preconnect".*?>|<link rel="stylesheet" href="https://fonts.*?>', index))
def page(title, desc, url, main, extra=""):
    e = html.escape
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} | 산재전문노무사 김민기</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{BASE}{url}">
<link rel="icon" href="/favicon.png" type="image/png">
<meta property="og:type" content="article">
<meta property="og:locale" content="ko_KR">
<meta property="og:url" content="{BASE}{url}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{BASE}/og.png">
<meta name="theme-color" content="#071538">
{fonts}
<link rel="stylesheet" href="/style.css">
{extra}</head>
<body ontouchstart="">
<a class="skip" href="#main">본문 바로가기</a>
{header}
<main id="main">
{main}
</main>
{footer}
</body>
</html>
'''
def items(ps):
    return "\n".join(f'        <li><a href="{p["url"]}"><time datetime="{p["date"]}">{p["kdate"]}</time><h3>{html.escape(p["title"])}</h3><p>{html.escape(p["summary"])}</p></a></li>' for p in ps)
for p in posts:
    ld = json.dumps({"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"], "datePublished": p["date"], "description": p["summary"], "mainEntityOfPage": BASE + p["url"], "author": {"@type": "Person", "name": "김민기", "jobTitle": "공인노무사"}}, ensure_ascii=False)
    main = f'''<article class="post">
<p class="crumb"><a href="/news/">산재 소식</a></p>
<h1>{html.escape(p["title"])}</h1>
<p class="meta"><time datetime="{p["date"]}">{p["kdate"]}</time> · 공인노무사 김민기</p>
{p["body"].strip()}
<aside><h2>내 경우도 산재가 될까요?</h2><p>하던 일과 병원 진단 내용을 알려주시면 함께 살펴보겠습니다. 산재 상담은 365일 가능합니다.</p>
<div class="actions"><a class="btn" href="tel:010-9466-6137">010-9466-6137 전화하기</a><a class="btn line" href="sms:010-9466-6137">문자 보내기</a></div></aside>
<p class="note">이 글은 작성일 기준의 일반적인 안내입니다. 법령은 바뀔 수 있고, 실제 인정 여부는 사안에 따라 달라집니다.</p>
</article>'''
    write(p["url"][1:], page(p["title"], p["summary"], p["url"], main, f'<script type="application/ld+json">{ld}</script>\n'))
write("news/index.html", page("산재 소식", "산재 관련 뉴스와 법령, 판결을 공인노무사가 쉽게 풀어 설명합니다.", "/news/",
    f'<section class="band"><div class="wrap"><div class="head"><h1>산재 소식</h1><p class="lead">산재 관련 뉴스와 법령, 판결을 쉽게 풀어 설명합니다.</p></div>\n      <ul class="posts">\n{items(posts)}\n      </ul></div></section>'))
index = re.sub(r"(<!-- posts -->).*?(\s*<!-- /posts -->)", lambda m: m[1] + "\n" + items(posts[:5]) + m[2], index, flags=re.S)
write("index.html", index)
urls = [("/", posts[0]["date"] if posts else None), ("/news/", posts[0]["date"] if posts else None)] + [(p["url"], p["date"]) for p in posts]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{BASE}{u}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>\n" for u, d in urls) + "</urlset>\n")
print(len(posts), "posts")
