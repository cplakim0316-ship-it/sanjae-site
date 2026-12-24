"""바뀐 주소를 IndexNow로 알린다(빙, 네이버 등 참여 검색엔진에 전달된다. 구글은 참여하지 않는다).
사용: python3 tools/indexnow.py 주소 [주소 ...]   (주소를 주지 않으면 sitemap.xml의 모든 주소)
push 한 내용이 실제 사이트에 올라간 것을 확인한 뒤에 실행한다. 내용이 바뀌지 않은 주소를 되풀이해 보내지 않는다."""
import glob, json, os, re, subprocess, sys
HOST = "xn--o80bq8pka007cqa248hvra.kr"
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
# 저장소 맨 위의 <키>.txt 파일(내용이 파일 이름과 같은 것)이 사이트 주인임을 증명하는 열쇠다
key = next(k for k in (os.path.basename(p)[:-4] for p in glob.glob("*.txt")) if re.fullmatch(r"[0-9a-f]{32}", k) and open(k + ".txt").read().strip() == k)
urls = sys.argv[1:] or re.findall(r"<loc>(.*?)</loc>", open("sitemap.xml", encoding="utf8").read())
bad = [u for u in urls if not u.startswith(f"https://{HOST}/")]
if bad: sys.exit(f"이 사이트 주소가 아닙니다: {bad}")
body = json.dumps({"host": HOST, "key": key, "keyLocation": f"https://{HOST}/{key}.txt", "urlList": urls}).encode()
# 이 맥의 파이썬은 인증서 확인에 실패하므로(2026-12-24 확인) curl 로 보낸다
r = subprocess.run(["curl", "-sS", "-o", os.devnull, "-w", "%{http_code}", "--max-time", "30", "-X", "POST",
    "-H", "Content-Type: application/json; charset=utf-8", "--data-binary", "@-", "https://api.indexnow.org/indexnow"], input=body, capture_output=True)
if r.returncode != 0: sys.exit("보내지 못했습니다: " + r.stderr.decode(errors="replace").strip())
code = int(r.stdout.decode().strip() or 0)
print(code, {200: "접수됨", 202: "접수됨(열쇠 확인 대기)", 400: "형식 오류", 403: "열쇠 파일을 확인하지 못함", 422: "주소나 열쇠가 맞지 않음", 429: "너무 자주 보냄"}.get(code, ""), f"- 주소 {len(urls)}개")
sys.exit(0 if code in (200, 202) else 1)
