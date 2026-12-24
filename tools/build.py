"""_posts/의 글과 _pages/의 안내 페이지로 산재 소식 목록, 글 페이지, 안내 페이지,
첫 화면의 최신 글과 검색엔진용 정보, sitemap.xml, llms.txt를 만든다.
사용: python3 tools/build.py (저장소 맨 위 폴더에서)
글 형식: _posts/YYYY-MM-DD-slug.html, 첫 줄들 "title:" "summary:", "---" 다음에 본문 HTML.
안내 페이지 형식: _pages/slug.html, 첫 줄들 "title:" "summary:" "updated: YYYY-MM-DD", "---" 다음에 본문 HTML. 주소는 /slug/ 가 된다."""
import glob, html, json, os, re
BASE = "https://xn--o80bq8pka007cqa248hvra.kr"
BLOG = "https://blog.naver.com/sungnamlabor"
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
read = lambda p: open(p, encoding="utf8").read()
def write(p, s):
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True); open(p, "w", encoding="utf8").write(s)
def load(p):
    head, body = read(p).split("\n---\n", 1)
    return dict((l.split(": ", 1) for l in head.splitlines()), body=body)
posts = []
for p in sorted(glob.glob("_posts/*.html"), reverse=True):
    name = os.path.basename(p)
    y, mo, d = name[:10].split("-")
    posts.append(dict(load(p), url=f"/news/{name}", date=name[:10], kdate=f"{y}년 {int(mo)}월 {int(d)}일"))
pages = [dict(load(p), url=f"/{os.path.basename(p)[:-5]}/") for p in sorted(glob.glob("_pages/*.html"))]

# 검색엔진과 AI가 읽는 사무소 정보(schema.org). 화면에 적힌 내용과 같아야 한다.
OFFICE = {"@type": "LegalService", "@id": BASE + "/#office", "name": "노동법률사무소 성남", "url": BASE + "/", "logo": BASE + "/logo.png", "image": BASE + "/og.png",
    "description": "경기도 성남시 분당구에 있는 공인노무사 사무소입니다. 대표 공인노무사 김민기가 산재 신청과 불승인 심사청구·재심사청구를 상담하고 대리합니다. 산재 상담은 365일 가능합니다.",
    "telephone": "+82-10-9466-6137",
    "address": {"@type": "PostalAddress", "addressCountry": "KR", "addressRegion": "경기도", "addressLocality": "성남시 분당구", "streetAddress": "돌마로 80, 318호"},
    "areaServed": {"@type": "City", "name": "성남시"},
    "knowsAbout": ["산업재해보상보험(산재보험)", "산재 신청", "요양급여·휴업급여·장해급여·유족급여", "업무상 사고", "뇌심혈관 질환·과로", "근골격계 질환", "소음성 난청", "폐질환·직업성 암", "업무상 정신질환", "출퇴근 재해", "산재 불승인 심사청구·재심사청구"],
    "founder": {"@id": BASE + "/#kim"}, "sameAs": [BLOG]}
KIM = {"@type": "Person", "@id": BASE + "/#kim", "name": "김민기", "jobTitle": "공인노무사", "url": BASE + "/#about",
    "description": "노동법률사무소 성남 대표 공인노무사(제6317호). 산재 상담과 사건을 다수 진행했습니다.",
    "worksFor": {"@id": BASE + "/#office"}, "hasCredential": {"@type": "EducationalOccupationalCredential", "name": "공인노무사 제6317호"},
    "award": ["고용노동부 장관상", "교육부 장관상"], "sameAs": [BLOG]}
SITE = {"@type": "WebSite", "@id": BASE + "/#site", "url": BASE + "/", "name": "산재전문노무사 김민기", "alternateName": "산재전문노무사.kr", "inLanguage": "ko", "publisher": {"@id": BASE + "/#office"}}
def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()
def faq(src):
    """화면의 <details> 질문과 답을 그대로 FAQPage 정보로 옮긴다."""
    qa = re.findall(r"<details[^>]*><summary>(.*?)</summary><p>(.*?)</p></details>", src, re.S)
    return [{"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": text(q), "acceptedAnswer": {"@type": "Answer", "text": text(a)}} for q, a in qa]}] if qa else []
def ld(*nodes):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": list(nodes)}, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"

index = read("index.html")
header = re.search(r"<header>.*?</header>", index, re.S)[0].replace('href="#', 'href="/#').replace('src="logo', 'src="/logo').replace('href="/#main"', 'href="/"')
footer = re.search(r"<footer>.*?</footer>", index, re.S)[0].replace('src="logo', 'src="/logo')
fonts = "\n".join(re.findall(r'<link rel="preconnect".*?>|<link rel="stylesheet" href="https://fonts.*?>', index))
def page(title, desc, url, main, extra="", kind="article"):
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
<meta property="og:type" content="{kind}">
<meta property="og:locale" content="ko_KR">
<meta property="og:url" content="{BASE}{url}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:site_name" content="산재전문노무사 김민기">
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
    post = {"@type": "BlogPosting", "headline": p["title"], "datePublished": p["date"], "description": p["summary"], "mainEntityOfPage": BASE + p["url"], "inLanguage": "ko", "image": BASE + "/og.png",
        "author": {"@type": "Person", "@id": BASE + "/#kim", "name": "김민기", "jobTitle": "공인노무사", "url": BASE + "/#about"},
        "publisher": {"@type": "LegalService", "@id": BASE + "/#office", "name": "노동법률사무소 성남", "url": BASE + "/"}}
    main = f'''<article class="post">
<p class="crumb"><a href="/news/">산재 소식</a></p>
<h1>{html.escape(p["title"])}</h1>
<p class="meta"><time datetime="{p["date"]}">{p["kdate"]}</time> · 공인노무사 김민기</p>
{p["body"].strip()}
<aside><h2>내 경우도 산재가 될까요?</h2><p>하던 일과 병원 진단 내용을 알려주시면 함께 살펴보겠습니다. 산재 상담은 365일 가능합니다.</p>
<div class="actions"><a class="btn" href="tel:010-9466-6137">010-9466-6137 전화하기</a><a class="btn line" href="sms:010-9466-6137">문자 보내기</a></div></aside>
<p class="note">이 글은 작성일 기준의 일반적인 안내입니다. 법령은 바뀔 수 있고, 실제 인정 여부는 사안에 따라 달라집니다.</p>
</article>'''
    write(p["url"][1:], page(p["title"], p["summary"], p["url"], main, ld(post)))
write("news/index.html", page("산재 소식", "산재 관련 뉴스와 법령, 판결을 공인노무사가 쉽게 풀어 설명합니다.", "/news/",
    f'<section class="band"><div class="wrap"><div class="head"><h1>산재 소식</h1><p class="lead">산재 관련 뉴스와 법령, 판결을 쉽게 풀어 설명합니다.</p></div>\n      <ul class="posts">\n{items(posts)}\n      </ul></div></section>', kind="website"))
for p in pages:
    web = {"@type": "WebPage", "@id": BASE + p["url"], "url": BASE + p["url"], "name": p["title"], "description": p["summary"], "dateModified": p["updated"], "inLanguage": "ko", "isPartOf": {"@id": BASE + "/#site"}, "about": {"@id": BASE + "/#office"}}
    write(p["url"][1:] + "index.html", page(p["title"], p["summary"], p["url"], p["body"].strip(), ld(web, OFFICE, KIM, *faq(p["body"])), kind="website"))
index = re.sub(r"(<!-- posts -->).*?(\s*<!-- /posts -->)", lambda m: m[1] + "\n" + items(posts[:5]) + m[2], index, flags=re.S)
index = re.sub(r"(<!-- ld -->\n).*?(<!-- /ld -->)", lambda m: m[1] + ld(SITE, OFFICE, KIM, *faq(index)) + m[2], index, flags=re.S)
write("index.html", index)
latest = posts[0]["date"] if posts else None
urls = [("/", latest)] + [(p["url"], p["updated"]) for p in pages] + [("/news/", latest)] + [(p["url"], p["date"]) for p in posts]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{BASE}{u}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>\n" for u, d in urls) + "</urlset>\n")
# llms.txt: AI가 사이트를 한 번에 파악하도록 쓰는 요약(https://llmstxt.org 형식)
write("llms.txt", f"""# 산재전문노무사 김민기 (노동법률사무소 성남)

> 경기도 성남시 분당구에 있는 공인노무사 사무소의 산재(산업재해) 안내 사이트입니다. 대표 공인노무사 김민기가 산재 신청과 불승인 심사청구·재심사청구를 상담하고 대리합니다. 사이트 주소는 산재전문노무사.kr ({BASE}/) 입니다.

- 사무소: 노동법률사무소 성남
- 대표: 공인노무사 김민기 (공인노무사 제6317호)
- 주소: 경기도 성남시 분당구 돌마로 80 (구미동), 318호
- 전화: 010-9466-6137
- 상담 시간: 산재 상담은 365일 가능합니다. 전화를 받지 못할 때는 문자나 카카오톡 메시지에 답합니다.
- 다루는 일: 업무상 사고, 뇌심혈관 질환·과로, 근골격계 질환, 소음성 난청, 폐질환·직업성 암, 정신질환, 출퇴근 재해의 산재 신청과 불승인 심사청구·재심사청구
- 수상: 고용노동부 장관상, 교육부 장관상
- 블로그: {BLOG}

이 사이트의 내용은 일반적인 안내입니다. 실제 인정 여부와 보상 범위는 사안에 따라 달라집니다.

## 안내

- [첫 화면]({BASE}/): 산재가 되는 경우, 받는 급여와 청구 기한, 진행 절차, 노무사 소개, 수행 사례, 자주 묻는 질문
""" + "".join(f"- [{p['title']}]({BASE}{p['url']}): {p['summary']}\n" for p in pages) + f"- [산재 소식]({BASE}/news/): 산재 관련 뉴스와 법령, 판결 해설 모음\n\n## 산재 소식\n\n" + "".join(f"- [{p['title']}]({BASE}{p['url']}): {p['summary']}\n" for p in posts))
print(len(posts), "posts,", len(pages), "pages")
