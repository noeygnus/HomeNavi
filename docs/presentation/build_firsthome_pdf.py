from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "presentation"
RENDER = OUT / "rendered"
OUT.mkdir(parents=True, exist_ok=True)
RENDER.mkdir(parents=True, exist_ok=True)

W, H = 1600, 900
FONT = Path(r"C:\Windows\Fonts\malgun.ttf")
FONT_B = Path(r"C:\Windows\Fonts\malgunbd.ttf")

C = {
    "bg": "#071018", "panel": "#0D1822", "panel2": "#122231", "line": "#22384A",
    "teal": "#25C3A8", "teal2": "#0F766E", "mint": "#7CEAD8", "blue": "#52A7FF",
    "amber": "#F6B94A", "red": "#FF6B6B", "white": "#F5F9FC", "text": "#D8E4EC",
    "muted": "#8EA4B5", "green_dim": "#103C36", "amber_dim": "#3A2A10", "red_dim": "#3A1820",
}


def font(size, bold=False):
    return ImageFont.truetype(str(FONT_B if bold else FONT), size)


def wrap(draw, text, fnt, max_width):
    lines = []
    for paragraph in str(text).split("\n"):
        if not paragraph:
            lines.append("")
            continue
        words = paragraph.split(" ")
        line = words[0]
        for word in words[1:]:
            test = line + " " + word
            if draw.textbbox((0, 0), test, font=fnt)[2] <= max_width:
                line = test
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return lines


def txt(img, text, x, y, size=28, color=None, bold=False, max_width=None,
        anchor="la", spacing=1.25, align="left"):
    d = ImageDraw.Draw(img)
    f = font(size, bold)
    color = color or C["text"]
    if max_width:
        lines = wrap(d, text, f, max_width)
        line_h = int(size * spacing)
        for i, line in enumerate(lines):
            if align == "center":
                bbox = d.textbbox((0, 0), line, font=f)
                xx = x + (max_width - (bbox[2] - bbox[0])) / 2
            elif align == "right":
                bbox = d.textbbox((0, 0), line, font=f)
                xx = x + max_width - (bbox[2] - bbox[0])
            else:
                xx = x
            d.text((xx, y + i * line_h), line, font=f, fill=color)
        return len(lines) * line_h
    d.text((x, y), text, font=f, fill=color, anchor=anchor)
    return size


def box(img, xy, fill="panel", outline="line", radius=18, width=2):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(xy, radius=radius, fill=C.get(fill, fill),
                        outline=None if outline is None else C.get(outline, outline), width=width)


def line(img, xy, fill="line", width=2):
    ImageDraw.Draw(img).line(xy, fill=C.get(fill, fill), width=width)


def pill(img, label, x, y, w, fill="green_dim", color="mint"):
    box(img, (x, y, x+w, y+38), fill, None, 14)
    txt(img, label, x+w/2, y+19, 16, C[color], True, anchor="mm")


def title(img, kicker, heading, subtitle=""):
    txt(img, kicker, 58, 36, 17, C["teal"], True)
    txt(img, heading, 58, 72, 44, C["white"], True, 1480)
    if subtitle:
        txt(img, subtitle, 60, 138, 20, C["muted"], False, 1450)
    line(img, (58, 198, 1542, 198))


def footer(img, number, source=""):
    ImageDraw.Draw(img).rectangle((0, 845, W, H), fill=C["bg"])
    if source:
        txt(img, "근거 · " + source, 58, 860, 13, C["muted"], False, 1370)
    txt(img, f"{number:02}", 1505, 868, 15, C["teal"], True, anchor="mm")


def card(img, x, y, w, h, heading, body, badge=None, accent="teal"):
    box(img, (x, y, x+w, y+h))
    tx = x + 28
    if badge:
        ImageDraw.Draw(img).ellipse((x+25, y+23, x+71, y+69), fill=C[accent])
        txt(img, badge, x+48, y+46, 15, C["bg"], True, anchor="mm")
        tx = x + 88
    txt(img, heading, tx, y+25, 24, C["white"], True, w-(tx-x)-24)
    txt(img, body, x+28, y+82, 17, C["muted"], False, w-56, spacing=1.35)


def stat(img, x, y, w, value, label, accent="teal"):
    box(img, (x, y, x+w, y+112))
    ImageDraw.Draw(img).rounded_rectangle((x, y, x+8, y+112), radius=4, fill=C[accent])
    txt(img, value, x+30, y+18, 36, C["white"], True)
    txt(img, label, x+30, y+72, 16, C["muted"])


def arrow(img, x1, y1, x2, y2, color="teal"):
    d = ImageDraw.Draw(img)
    d.line((x1, y1, x2, y2), fill=C[color], width=4)
    d.polygon([(x2, y2), (x2-12, y2-8), (x2-12, y2+8)], fill=C[color])


def screenshot(img, rel, x, y, w, h, label=None):
    source = Image.open(ROOT / rel).convert("RGB")
    target_ratio = w / h
    src_ratio = source.width / source.height
    if src_ratio > target_ratio:
        crop_w = int(source.height * target_ratio)
        left = (source.width - crop_w) // 2
        source = source.crop((left, 0, left+crop_w, source.height))
    else:
        crop_h = int(source.width / target_ratio)
        source = source.crop((0, 0, source.width, min(source.height, crop_h)))
    source = source.resize((w, h), Image.Resampling.LANCZOS)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w, h), 14, fill=255)
    img.paste(source, (x, y), mask)
    ImageDraw.Draw(img).rounded_rectangle((x, y, x+w, y+h), 14, outline=C["line"], width=3)
    if label:
        pill(img, label, x+18, y+18, 150)


def progress(img, x, y, w, label, value, max_v, accent):
    txt(img, label, x, y, 21, C["text"], True)
    txt(img, f"{value}/{max_v}", x+w, y, 21, C["white"], True, anchor="ra")
    box(img, (x, y+45, x+w, y+59), "panel2", None, 7)
    box(img, (x, y+45, x+w*value/max_v, y+59), accent, None, 7)


def new_slide():
    return Image.new("RGB", (W, H), C["bg"])


slides = []

# 1 Cover
im = new_slide()
ImageDraw.Draw(im).rectangle((1040, 0, 1600, 900), fill=C["green_dim"])
ImageDraw.Draw(im).ellipse((1190, 90, 1480, 380), fill=C["teal2"])
txt(im, "FH", 1335, 235, 84, C["white"], True, anchor="mm")
pill(im, "PROJECT PRESENTATION", 62, 64, 270)
txt(im, "첫 집 준비를\n판단 가능한 흐름으로", 62, 150, 64, C["white"], True, 850, spacing=1.2)
txt(im, "FirstHome Navigator AI", 64, 390, 34, C["teal"], True)
txt(im, "실제 LH 공고와 공식 PDF를 기반으로\n추천 · 주택형 · 자금 · AI 코칭을 하나의 의사결정 흐름으로 연결", 64, 450, 25, C["text"], False, 830, spacing=1.4)
stat(im, 64, 650, 245, "37", "비즈니스 API 경로", "teal")
stat(im, 328, 650, 245, "133", "백엔드 테스트 함수", "blue")
stat(im, 592, 650, 285, "270/270", "30명 부하 점검 성공", "amber")
txt(im, "2026. 06. 23", 1335, 765, 20, C["muted"], True, anchor="mm")
footer(im, 1, "README.md · backend/apps/* · docs/test/*")
slides.append(im)

# 2 Problem
im = new_slide(); title(im, "WHY", "청약 정보는 많지만, 결정은 여전히 어렵다", "FirstHome은 흩어진 공고·자격·가격·일정을 ‘다음 행동’으로 번역합니다.")
items = [
    ("공고가 흩어짐", "LH 목록, 상세 페이지, PDF가 분리되어\n주택형과 공식 근거를 함께 보기 어렵다."),
    ("조건 판단이 수작업", "무주택·소득·자산·지역·청약통장 조건을\n공고마다 다시 대조해야 한다."),
    ("금액이 일정으로 안 보임", "계약금·중도금·잔금과 현재 현금의 간극을\n사용자가 직접 계산해야 한다."),
    ("AI 답변의 근거가 약함", "일반적인 설명이 아니라 내가 고른 공고와\n주택형 기준의 행동이 필요하다."),
]
for i, (h, b) in enumerate(items):
    card(im, 58+(i%2)*470, 245+(i//2)*215, 430, 180, h, b, f"0{i+1}", "amber" if i==3 else "teal")
box(im, (1035, 245, 1542, 700), "panel", "teal")
pill(im, "SERVICE PROMISE", 1075, 280, 220)
txt(im, "한 번 입력한 조건으로", 1075, 350, 28, C["white"], True)
for y, a, b in [(420,"공고 추천","옵션 비교"),(500,"자금 로드맵","AI 코치")]:
    txt(im, a, 1075, y, 23, C["mint"], True); arrow(im, 1255, y+15, 1325, y+15); txt(im, b, 1350, y, 23, C["mint"], True)
line(im, (1075, 555, 1495, 555)); txt(im, "결과가 아니라 ‘확인할 근거와\n다음 행동’을 제공", 1075, 575, 24, C["white"], True, 390)
footer(im, 2, "README.md · docs/detail/rules_detail.txt")
slides.append(im)

# 3 Journey
im = new_slide(); title(im, "USER JOURNEY", "조건 입력에서 이번 주 행동까지, 하나의 맥락을 유지", "로그인 사용자는 조건·선택 공고·옵션·관심목록·AI 캐시를 계정 기준으로 이어갑니다.")
steps = [("조건 입력","소득 · 현금 · 부채\n희망 지역 · 면적"),("추천 후보","100점 점수 분해\nTop-N 주택형"),("공식 근거","PDF 페이지 · 서류\n자격 체크리스트"),("자금 로드맵","계약금 부족액\n납부 타임라인"),("AI 코치","이번 주 할 일\n선택 판단 기준")]
for i,(h,b) in enumerate(steps):
    x=58+i*304; box(im,(x,260,x+250,510)); ImageDraw.Draw(im).ellipse((x+25,285,x+75,335),fill=C["amber" if i==4 else "teal"]); txt(im,str(i+1),x+50,310,18,C["bg"],True,anchor="mm"); txt(im,h,x+25,365,25,C["white"],True); txt(im,b,x+25,420,17,C["muted"],False,200)
    if i<4: arrow(im,x+250,385,x+295,385,"teal")
box(im,(58,565,1542,755),"panel2",None)
pill(im,"STATE",85,595,110); txt(im,"비로그인: Django session + client id",230,595,21,C["text"],True); txt(im,"로그인: UserProfile + AccountState + Favorite + AI cache",760,595,21,C["text"],True)
txt(im,"화면을 이동해도 notice_id / option_id가 유지되어 추천·자금·AI가 같은 대상을 설명합니다.",230,675,19,C["muted"],False,1200)
footer(im,3,"frontend/router · profileStore · backend/apps/profiles")
slides.append(im)

# 4 Product proof
im=new_slide(); title(im,"PRODUCT","핵심 화면은 ‘비교 → 근거 → 행동’에 집중","긴 공고문을 그대로 보여주는 대신 지금 판단해야 할 단위로 재구성합니다.")
shots=[("docs/test/member_screenshots/02_recommendations_after_profile.png","추천 청약","총점과 세부 점수, 우선 검토 옵션"),("docs/test/member_screenshots/04_funding_page.png","자금 로드맵","현금 대비 부족액과 납부 일정"),("docs/test/member_screenshots/05_ai_coach_loaded.png","AI 코치","선택 공고·옵션 기준의 이번 주 행동")]
for i,(p,h,b) in enumerate(shots):
    x=58+i*510; screenshot(im,p,x,240,450,370,h); txt(im,h,x,635,25,C["white"],True); txt(im,b,x,680,17,C["muted"],False,450)
footer(im,4,"docs/test/member_screenshots: 실제 회원 E2E 캡처")
slides.append(im)

# 5 Architecture
im=new_slide(); title(im,"ARCHITECTURE","Vue 프론트와 Django API 사이에 판단 규칙을 독립 계층으로 분리","UI는 흐름을 조합하고, 서버는 수집·정규화·판단·근거를 일관된 계약으로 제공합니다.")
cols=[("CLIENT","Vue 3 · Pinia\nRouter · Axios","15개 화면 라우트","blue"),("API","Django 5 · DRF\nSession · OpenAPI","37개 비즈니스 경로","teal"),("RULES","추천 · 자금 · 지역\n분류 · PDF · 안전","설명 가능한 규칙","amber"),("DATA","SQLite · Cache\nfixture 보강","실데이터 우선","mint")]
for i,(k,b,tag,ac) in enumerate(cols):
    x=58+i*380; box(im,(x,255,x+320,535)); pill(im,k,x+25,280,125,"panel2",ac); txt(im,b,x+25,355,24,C["white"],True,270); line(im,(x+25,455,x+295,455)); txt(im,tag,x+25,480,17,C[ac],True)
    if i<3: arrow(im,x+320,395,x+370,395,"teal")
box(im,(58,590,1542,745),"panel2",None); pill(im,"EXTERNAL",85,620,145); txt(im,"LH / 공공데이터포털",260,625,18,C["text"],True); txt(im,"금융감독원 · 온통청년",570,625,18,C["text"],True); txt(im,"Kakao Local / Map",910,625,18,C["text"],True); txt(im,"GMS · OpenAI-compatible",1200,625,18,C["text"],True); txt(im,"브라우저는 외부 API를 직접 호출하지 않고, 관리 명령으로 수집·검증한 DB 데이터를 조회합니다.",260,690,17,C["muted"],False,1200)
footer(im,5,"backend/README.md · config/urls.py · frontend/router/index.js")
slides.append(im)

# 6 Data pipeline
im=new_slide(); title(im,"DATA PIPELINE","실제 데이터 우선, fixture는 비어 있는 지역만 보강","발표 안정성과 데이터 진실성을 동시에 지키기 위해 우선순위와 표시 규칙을 명시했습니다.")
nodes=[("수집","LH · 금융 · 정책\n공식 상세 API"),("정규화","단위 · 지역 · 유형\n중복 상품 병합"),("분류","소유형 공공분양\n임대·상가 제외"),("PDF 분석","주택형 · 금액 · 일정\n서류 · 근거 페이지"),("서비스","추천 · 지도 · 자금\nAI 코치")]
for i,(h,b) in enumerate(nodes):
    x=58+i*300; card(im,x,250,245,210,h,b,str(i+1),"amber" if i==3 else "teal")
    if i<4: arrow(im,x+245,355,x+292,355,"teal")
box(im,(58,520,770,740),"green_dim","teal2"); txt(im,"1순위 · 실제 DB 데이터",90,555,28,C["mint"],True); txt(im,"실제 공고와 공식 분석 결과를 먼저 사용\nactive=1로 마감 공고를 기본 후보에서 제외",90,620,19,C["text"],False,620)
box(im,(830,520,1542,740),"amber_dim","amber"); txt(im,"2순위 · 지역별 fixture 안전망",862,555,28,C["amber"],True); txt(im,"활성 공고가 적은 지역만 보충\nFixture 라벨·점수 감점·공식 링크 미제공",862,620,19,C["text"],False,620)
footer(im,6,"fixture_store.py · import_lh · analyze_notice_pdfs · notice_classification.py")
slides.append(im)

# 7 Scoring
im=new_slide(); title(im,"RECOMMENDATION","추천 점수는 100점, 이유까지 분해해서 보여준다","불투명한 AI 점수가 아니라 자격·자금·지역·일정의 합으로 설명 가능합니다.")
progress(im,80,270,570,"자격 적합도",35,35,"blue"); progress(im,80,365,570,"자금 준비도",25,25,"amber"); progress(im,80,460,570,"지역·공급유형",30,30,"teal"); progress(im,80,555,570,"일정 여유",10,10,"mint")
box(im,(750,245,1542,650)); txt(im,"점수 안에서 실제로 보는 것",790,280,28,C["white"],True)
checks=["자격 · 무주택, 청약통장, 나이, 소득·자산, 특별조건","자금 · 계약금 준비율, 부족액, 월 준비 가능성","지역 · 선호 권역과 공급 유형의 문자열 매칭","일정 · 접수/계약/입주까지 남은 시간"]
for i,t in enumerate(checks): txt(im,"●",790,355+i*60,16,C["mint"],True); txt(im,t,830,355+i*60,18,C["text"],False,650)
box(im,(80,700,1542,790),"panel2",None); txt(im,"옵션 추천",110,730,18,C["teal"],True); txt(im,"면적 35 + 가격 35 + 계약금/중도금/입주 전 현금/융자 부담",250,725,20,C["white"],True); pill(im,"Fixture: 자격 -10 · 자금 -4 · 일정 -8",1125,720,360,"amber_dim","amber")
footer(im,7,"rules_detail.txt §3~4 · recommendations/services/ranking.py")
slides.append(im)

# 8 Document intelligence
im=new_slide(); title(im,"DOCUMENT INTELLIGENCE","공식 PDF는 rule-first, LLM은 빈칸을 보조","가격표·납부일정·서류를 구조화하면서 원문 페이지와 confidence를 함께 보존합니다.")
pipe=[("문서 탐색","공고문 PDF 우선"),("텍스트·표","pypdf + pdfplumber"),("규칙 추출","주택형·금액·일정"),("검증","합계·형식·경고"),("LLM 보조","누락 필드 backfill"),("근거 제공","페이지·체크리스트")]
for i,(h,b) in enumerate(pipe):
    x=58+i*252; card(im,x,250,205,190,h,b,str(i+1),"amber" if i==4 else "teal")
    if i<5: arrow(im,x+205,345,x+245,345,"teal")
cards=[("문서 후보 랭킹","공고문 가중치\n팸플릿·서식 감점"),("안전한 재분석","원문 실패 시\n이전 성공 결과 보존"),("비동기 실행","async pending\n배치 dry-run"),("근거 중심 UX","확정 대신 확인 필요\n페이지·confidence")]
for i,(h,b) in enumerate(cards): card(im,58+i*380,510,335,190,h,b,chr(65+i),["blue","teal","amber","mint"][i])
footer(im,8,"rules/document_* · notice_docs/services/analysis.py · notice_docs/tests.py")
slides.append(im)

# 9 Funding
im=new_slide(); title(im,"FUNDING ENGINE","분양가를 ‘내가 감당할 일정’으로 바꾼다","공식 일정이 있으면 우선 사용하고, 없을 때만 10%·60%·30% 기본 규칙을 적용합니다.")
segments=[("10%","teal",0.1),("중도금 60%","blue",0.6),("잔금 30%","amber",0.3)]; x=80
for label,ac,ratio in segments:
    ww=int(850*ratio); ImageDraw.Draw(im).rectangle((x,265,x+ww,350),fill=C[ac]); txt(im,label,x+ww/2,307,15 if ratio==0.1 else 22,C["bg"],True,anchor="mm"); x+=ww
txt(im,"계약금",80,225,17,C["teal"],True)
box(im,(1000,245,1542,370)); txt(im,"핵심 출력",1035,270,17,C["teal"],True); txt(im,"부족액 · 월 목표 · 입주 전 필요액",1035,315,23,C["white"],True)
card(im,80,425,430,200,"부채 reserve","available cash = 자산 - 부채 × 30%\n월 부담 = 부채 ÷ 60","01","amber")
card(im,535,425,430,200,"직업 상태 계수","직장인 1.0 · 자영업 0.95\n학생 0.90 · 구직 중 0.85","02","blue")
card(im,990,425,552,200,"옵션별 현금흐름","주택형마다 계약금·회차·융자금이 달라\nnotice_id + option_id로 계산","03","teal")
box(im,(80,680,1542,770),"green_dim","teal2"); txt(im,"표시 원칙",110,712,18,C["mint"],True); txt(im,"융자금은 잔금과 분리하고, 결과는 참고 정보로 명시 — 실제 계약·대출 심사는 공식 기관 기준이 우선",250,707,19,C["text"],True,1240)
footer(im,9,"rules/funding.py · funding/services/calculator.py")
slides.append(im)

# 10 API
im=new_slide(); title(im,"API DESIGN","11개 도메인을 하나의 /api 계약으로 정리","Swagger · ReDoc · OpenAPI schema를 제공하고, 프론트 wrapper가 상태 무효화를 일관되게 처리합니다.")
groups=[("AUTH / PROFILE","/auth/* · /profile · /account-state · /favorites"),("HOUSING","/notices · /notices/map · /notices/{id}"),("DOCUMENTS","/documents/status · /analyze · /unit-options"),("RECOMMEND","/recommendations/housing · products · loans · policies"),("FUNDING / AI","/funding/{noticeId} · /ai/coach-summary · /ai/chat"),("FINANCE","/products · /joined · /market/assets · /summary"),("EXPANSION","/places · /videos · /agora/posts · comments"),("DOCS","/schema · /docs · /redoc")]
for i,(g,e) in enumerate(groups):
    col=i%2; row=i//2; x=58+col*770; y=245+row*115; box(im,(x,y,x+710,y+88)); txt(im,g,x+24,y+18,15,C["teal"],True); txt(im,e,x+220,y+16,16,C["text"],True,460)
box(im,(58,720,1542,790),"panel2",None); txt(im,"프론트 최적화",85,743,16,C["mint"],True); txt(im,"GET 60초 캐시 · 동일 요청 Promise 공유 · mutation 후 캐시 무효화 · ngrok 경고 우회 헤더",255,738,17,C["text"],True,1230)
footer(im,10,"backend/apps/*/urls.py · frontend/src/api/firsthome.js")
slides.append(im)

# 11 AI safety
im=new_slide(); title(im,"AI WITH GUARDRAILS","LLM은 판단자가 아니라 ‘근거를 읽어 행동으로 정리하는 보조자’","GMS/OpenAI 호환 provider를 분리하고, 실패 시 template fallback으로 흐름을 유지합니다.")
for x,w,k,head,body,ac in [(58,410,"CONTEXT","선택 공고 + 옵션","사용자 조건 · 자금 플랜\nPDF 근거 · 현재 화면 context","blue"),(595,420,"ORCHESTRATION","Prompt template","Provider adapter\nSafety filter\nInput hash cache\nTimeout 30s","teal"),(1142,400,"OUTPUT","이번 주 할 일","공식 확인 포인트\n선택 판단 기준\n근거 출처 표시","amber")]:
    box(im,(x,250,x+w,610),"panel","teal" if k=="ORCHESTRATION" else "line"); pill(im,k,x+30,280,190,"panel2",ac); txt(im,head,x+30,360,25,C["white"],True); txt(im,body,x+30,420,20,C["text"],False,w-60)
arrow(im,468,430,580,430); arrow(im,1015,430,1127,430); pill(im,"template fallback",1180,555,250,"amber_dim","amber")
box(im,(58,665,1542,765),"red_dim","red"); txt(im,"안전 원칙",90,700,18,C["red"],True); txt(im,"청약 가능·당첨·대출 승인·정책 수급을 확정하지 않으며, 공식 공고와 기관 심사가 항상 우선",245,692,20,C["white"],True,1230)
footer(im,11,"ai_coach/services/ai_client.py · safety_filter.py · prompt_templates.py")
slides.append(im)

# 12 Troubleshooting 1
im=new_slide(); title(im,"TROUBLESHOOTING ①","동시 접속에서 세션 쿠키와 요청 중 쓰기가 병목이 됐다","증상과 원인을 수치로 확인하고, 상태 저장 경로와 실행 방식을 바꿨습니다.")
box(im,(58,245,500,670),"red_dim","red"); pill(im,"BEFORE",90,275,125,"red_dim","red"); txt(im,"30명 · 240 요청",90,350,34,C["white"],True); txt(im,"148 성공 / 92 실패",90,405,28,C["red"],True); line(im,(90,465,460,465)); txt(im,"signed-cookie session\nSet-Cookie 최대 9,023 bytes\n개발 서버 + tunnel에서 502",90,500,20,C["text"],False,350)
arrow(im,500,455,580,455,"amber")
box(im,(580,245,1010,670),"panel","amber"); pill(im,"CHANGE",615,275,135,"amber_dim","amber"); changes=["DB session으로 전환","fixture write-on-read 비활성","Waitress WSGI 사용","서버 캐시 TTL 적용","프론트 GET 중복 요청 공유"]
for i,t in enumerate(changes): pill(im,str(i+1),620,350+i*55,42,"amber_dim","amber"); txt(im,t,685,354+i*55,18,C["text"],True)
arrow(im,1010,455,1090,455,"teal")
box(im,(1090,245,1542,670),"green_dim","teal"); pill(im,"AFTER",1125,275,120); txt(im,"30명 · 270 요청",1125,350,34,C["white"],True); txt(im,"270 성공 / 0 실패",1125,405,28,C["mint"],True); line(im,(1125,465,1505,465)); txt(im,"기능 안정성은 확보\n단, p95 41.8초·max 52.6초로\n성능 개선 과제는 남음",1125,500,20,C["text"],False,350)
box(im,(58,710,1542,790),"panel2",None); txt(im,"핵심 교훈",85,735,17,C["teal"],True); txt(im,"세션은 작은 식별자만, 조회는 읽기 전용으로, 외부 AI는 캐시와 timeout을 전제로 설계",245,730,19,C["white"],True,1250)
footer(im,12,"concurrent_smoke_report.md · cloudflare_ai_load_report.md · config/settings.py")
slides.append(im)

# 13 Troubleshooting 2
im=new_slide(); title(im,"TROUBLESHOOTING ②","외부 API의 실패를 사용자 화면의 실패로 전파하지 않는다","지도·AI·공식 문서처럼 통제할 수 없는 경계에는 fallback과 상태 표현을 둡니다.")
card(im,58,245,470,360,"Kakao 키 혼동","증상 · 지도 SDK가 비어 있음\n원인 · REST 키와 JavaScript 키 역할 혼동\n조치 · 프론트 JS 키/도메인, 백엔드 REST 키/IP 분리","01","blue")
card(im,565,245,470,360,"지구명 geocoding 실패","증상 · 단지가 지역 중심에 표시\n원인 · LH가 도로명 없이 지구명만 제공\n조치 · 좌표 보강 + 지역 fallback + 정확도 안내","02","teal")
card(im,1072,245,470,360,"LLM·tunnel timeout","증상 · Cloudflare 524, AI 지연\n원인 · 동시 외부 호출과 120초 proxy 한계\n조치 · 30초 timeout, hash cache, template fallback","03","amber")
box(im,(58,660,1542,770),"panel2",None); txt(im,"공통 패턴",85,690,18,C["mint"],True); txt(im,"‘실제 데이터 / Fixture / 공식 분석 / 확인 필요’를 노출하고, 실패 시 마지막 성공 결과·보강 좌표·템플릿 답변으로 최소 기능을 유지",250,682,19,C["white"],True,1240)
footer(im,13,"README.md §14 · map_locations.py · ai_client.py")
slides.append(im)

# 14 Verification
im=new_slide(); title(im,"VERIFICATION","코드 테스트, 브라우저 여정, 동시 접속을 함께 검증","상태 지속·관심목록·AI 변화·공식 근거 화면까지 확인했습니다.")
for i,(v,l,a) in enumerate([("133","backend test functions","blue"),("10/10","회원 E2E 단계 통과","teal"),("270/270","30명 AI 포함 부하 성공","amber"),("0","console / page / HTTP errors","mint")]): stat(im,58+i*380,245,325,v,l,a)
box(im,(58,410,770,730)); txt(im,"회원 시나리오",90,445,27,C["white"],True); txt(im,"회원가입 → 조건 저장 → 추천 이동\n공고 저장 → 자금 로드맵 → AI 코치\n챗봇 응답 변화 → 로그아웃 → 재로그인\n프로필·관심목록 지속 여부 확인",90,510,20,C["text"],False,620)
box(im,(830,410,1542,730)); txt(im,"검증 결과를 읽는 법",862,445,27,C["white"],True); txt(im,"안정성 · 모든 요청 성공\n정합성 · 동일 option_id 기준 화면 연결\n회귀성 · PDF 샘플 manifest와 스냅샷\n잔여 위험 · 외부 AI/지도 tail latency",862,510,20,C["text"],False,620)
footer(im,14,"backend/apps/*/tests.py · member_e2e_result.json · cloudflare_ai_load_result.json")
slides.append(im)

# 15 Demo
im=new_slide(); title(im,"DEMO SCENARIO","5분 시연은 ‘점수’보다 ‘근거와 행동’에 초점을 맞춘다","외부 호출 지연을 피하도록 실제 데이터와 AI 캐시를 사전에 준비합니다.")
demo=[("00:00","조건 입력","인천 · 현금 1,200만원 · 월 120만원"),("00:35","추천 확인","총점 분해와 Top 3 주택형 비교"),("01:20","공고 상세","공식 PDF 페이지·서류·일정 확인"),("02:15","자금 로드맵","선택 옵션의 계약금 부족액 확인"),("03:10","AI 코치","이번 주 할 일 3개와 판단 기준"),("04:10","관심목록","저장 후 재로그인 지속 확인")]
for i,(tm,h,b) in enumerate(demo): y=240+i*82; pill(im,tm,70,y,110,"panel2","amber" if i==4 else "teal"); line(im,(200,y+19,250,y+19)); txt(im,h,280,y-2,22,C["white"],True); txt(im,b,500,y-2,18,C["text"],False,610)
box(im,(1190,240,1542,740),"green_dim","teal2"); txt(im,"발표 전 체크",1230,275,28,C["mint"],True); pre=["실데이터 import","PDF 분석 완료","fixture 선반영","Waitress 실행","AI 캐시 1회 생성","Kakao 도메인 확인"]
for i,t in enumerate(pre): txt(im,"●",1230,350+i*55,16,C["mint"],True); txt(im,t,1275,350+i*55,18,C["white"],True)
footer(im,15,"README.md 실행 가이드 · docs/test/member_e2e_report.md")
slides.append(im)

# 16 Roadmap
im=new_slide(); title(im,"NEXT","현재의 한계를 다음 아키텍처 과제로 연결","기능 범위를 넓히기보다 데이터 정확도와 tail latency를 먼저 개선하는 것이 우선입니다.")
road=[("NOW","SQLite + LocMem","발표 규모에서 단순한 운영","teal"),("NEXT 1","PostgreSQL + Redis","동시 쓰기·프로세스 간 캐시","blue"),("NEXT 2","Worker queue","PDF·AI 비동기 실행","amber"),("NEXT 3","Observability","p95·외부 API·cache hit","mint")]
for i,(k,h,b,a) in enumerate(road):
    x=58+i*380; box(im,(x,255,x+320,520)); pill(im,k,x+25,280,125,"panel2",a); txt(im,h,x+25,355,24,C["white"],True,270); txt(im,b,x+25,430,17,C["muted"],False,270)
    if i<3: arrow(im,x+320,385,x+370,385,"teal")
box(im,(58,585,1542,750),"amber_dim","amber"); txt(im,"제품 경계",90,620,20,C["amber"],True); txt(im,"추천·자금·AI 답변은 참고 정보이며, 신청 가능 여부·당첨·대출 승인·정책 수급을 보장하지 않습니다.",250,615,21,C["white"],True,1240); txt(im,"실제 신청 전에는 공식 공고문과 기관 기준을 다시 확인하도록 UI·API·AI 응답에서 반복 안내합니다.",250,680,18,C["text"],False,1240)
footer(im,16,"rules_detail.txt · README.md 운영/보안 주의사항")
slides.append(im)

# 17 Closing
im=new_slide(); ImageDraw.Draw(im).rectangle((1050,0,1600,900),fill=C["green_dim"]); pill(im,"FIRSTHOME NAVIGATOR AI",62,70,300); txt(im,"정보를 모으는 서비스에서\n결정을 돕는 서비스로",62,160,58,C["white"],True,900,spacing=1.2)
txt(im,"실제 데이터",70,480,30,C["teal"],True); txt(im,"+",360,480,30,C["muted"],True); txt(im,"설명 가능한 규칙",430,480,30,C["blue"],True); txt(im,"+",780,480,30,C["muted"],True); txt(im,"근거 기반 AI",850,480,30,C["amber"],True)
line(im,(62,560,970,560)); txt(im,"사용자가 ‘어떤 집을 볼까?’에서 멈추지 않고\n‘이번 주에 무엇을 확인하고 준비할까?’까지 가도록 설계했습니다.",62,615,26,C["text"],False,900)
txt(im,"Q&A",1325,365,70,C["white"],True,anchor="mm"); txt(im,"감사합니다",1325,455,24,C["mint"],True,anchor="mm"); footer(im,17,"FirstHome Navigator AI")
slides.append(im)


pdf_path = OUT / "FirstHome_Navigator_AI_프로젝트_발표자료.pdf"
for idx, slide in enumerate(slides, 1):
    slide.save(RENDER / f"slide_{idx:02}.png", optimize=True)

slides[0].save(
    pdf_path,
    "PDF",
    resolution=150.0,
    save_all=True,
    append_images=slides[1:],
    quality=88,
    optimize=True,
)

print(f"PDF={pdf_path}")
print(f"SLIDES={len(slides)}")
