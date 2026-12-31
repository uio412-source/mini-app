"""화면 글 → 소리 내어 읽을 글. 네트워크 없는 순수 함수만(시험: test_speech.py)

- say(): 숫자·기호·영문 약자를 한글 소리로. '1.2%' → '일 점 이 퍼센트'
- video() · chart(): 화면 한 장을 요약한 대본
- bank(): 자산 화면용 토막 소리 목록. 잔고는 개인 정보라 소리 파일을 만들지 않고,
  숫자 · 이름 · 말 토막('육백' '이십삼만' …)만 만들어 두면 휴대폰 안에서 이어 붙임(easystock.html의 VOICE)
"""
import re

DIGIT = "영일이삼사오육칠팔구"
NATIVE1 = ["", "한", "두", "세", "네", "다섯", "여섯", "일곱", "여덟", "아홉"]
NATIVE10 = ["", "열", "스물", "서른", "마흔", "쉰", "예순", "일흔", "여든", "아흔"]
LETTER = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ",
                  "에이 비 씨 디 이 에프 지 에이치 아이 제이 케이 엘 엠 엔 오 피 큐 알 에스 티 유 브이 더블유 엑스 와이 지".split()))

# 자동 자막이 자주 틀리는 말. 뜻이 분명한 것만 넣을 것(숫자는 고치지 않음)
CAPTION = [
    (r"알센[표피]|에센피|에스엔피", "S&P 500"),
    (r"(\d+)\.(\d+)%\s+\2%", r"\1.\2%"),          # '0.66% 66%' → 소수점 아래를 한 번 더 받아쓴 것
    (r"%\s+%", "%,"),
    (r"(?:\bSM[PV]|에스엠[프브]이?)(?=\s*지수)", "S&P 500"), (r"나사백(?=\s*지수)", "나스닥 100"), (r"(?<![가-힣])나(?=\s+지수)", "나스닥"),
    (r"^금 미국 증시", "금일 미국 증시"),
    (r"상세했", "상승했"),
    (r"차지를 주", "차질을 주"),
]
WORDS = [
    (r"S&P\s*500", "에스앤피 오백"), (r"S&P", "에스앤피"), (r"WePoll", ""), (r"R&D", "알앤디"), (r"M&A", "엠앤에이"),
    (r"\bNAVER\b", "네이버"), (r"P&G", "피앤지"), (r"\bBRK\.B\b", "버크셔 비"), (r"\bTIGER\b", "타이거"), (r"\bKODEX\b", "코덱스"), (r"\bACE\b", "에이스"), (r"\bSOL\b", "쏠"), (r"\bT-?Bill\b", "티빌"), (r"\bSCHD", "슈드"),
    (r"\bBTC(?:USDT)?", "비트코인"), (r"\bETH\b", "이더리움"), (r"\bUSDT\b", "테더"), (r"\bNVDA\b", "엔비디아"), (r"\bAAPL\b", "애플"), (r"\bMSFT\b", "마이크로소프트"),
    (r"\bGOOGL?\b", "구글"), (r"\bAMZN\b", "아마존"), (r"\bMETA\b", "메타"), (r"\bTSLA\b", "테슬라"), (r"\bAVGO\b", "브로드컴"),
    (r"\bBofA\b", "뱅크오브아메리카"), (r"\bvs\.?(?![a-z])", "대"), (r"\bft\.", ""),
]


def group(n):
    """1~9999 → 한글. 앞의 '일'은 천·백·십에서 뺌"""
    out = ""
    for unit, name in ((1000, "천"), (100, "백"), (10, "십"), (1, "")):
        d, n = divmod(n, unit)
        if d:
            out += ("" if d == 1 and name else DIGIT[d]) + name
    return out


def sino(n):
    if n == 0:
        return "영"
    parts, units, i = [], ["", "만", "억", "조", "경"], 0
    while n:
        n, g = divmod(n, 10000)
        if g:
            parts.append(("" if g == 1 and i == 1 and not n else group(g)) + units[i])
        i += 1
    return " ".join(reversed(parts))


def native(n):
    return "스무" if n == 20 else NATIVE10[n // 10] + NATIVE1[n % 10]


def number(text):
    whole, _, frac = text.replace(",", "").partition(".")
    return sino(int(whole)) + (" 점 " + "".join(DIGIT[int(c)] for c in frac) if frac else "")


COUNTER = r"(종목|건(?!스)|개(?!월|년|국)|배(?!당|럴)|명|번(?!째)|곳|가지|달(?!러)|시간|시(?!장|총|점|대|스)|살|마리|잔)"


def say(text):
    t = str(text)
    t = re.sub(r"[\"'“”‘’「」『』]", "", t)
    for a, b in WORDS:
        t = re.sub(a, b, t)
    t = re.sub(r"[()\[\]<>]", ", ", t)
    t = re.sub(r"(?<=\d)원", " 원", t)
    t = re.sub(r"(?<![가-힣])([가-힣])·([가-힣])(?![가-힣])", r"\1\2", t)          # 미·중 → 미중
    t = re.sub(r"\$\s*([\d,]+(?:\.\d+)?)\s*(만|억|조)?", lambda m: m[1] + (m[2] or "") + " 달러", t)
    t = re.sub(r"(?<=\d)\s*~\s*(?=\d)", "에서 ", t)
    t = re.sub(r"(?<![\w.])[-−–](?=\d)", "마이너스 ", t)
    t = re.sub(r"(?<![\w.])\+(?=\d)", "플러스 ", t)
    t = re.sub(r"(\d{1,2})(?![\d,.])\s*" + COUNTER, lambda m: native(int(m[1])) + " " + m[2] if int(m[1]) else m[0], t)
    t = re.sub(r"(\d[\d,]*(?:\.\d+)?)\s*%\s*(?:p\b|포인트)", lambda m: number(m[1]) + " 퍼센트포인트", t)
    t = re.sub(r"(\d[\d,]*(?:\.\d+)?)\s*%", lambda m: number(m[1]) + " 퍼센트", t)
    t = re.sub(r"\d[\d,]*(?:\.\d+)?", lambda m: number(m[0].rstrip(",")) + (", " if m[0].endswith(",") else ""), t)
    t = re.sub(r"[A-Z]+(?![a-z])", lambda m: "".join(LETTER[c] for c in m[0]), t)
    t = re.sub(r"[…⋯]|\.{2,}", ", ", t)
    t = re.sub(r"[·/|ㅣ:;]", ", ", t)
    t = re.sub(r"[^가-힣A-Za-z .,!?]", " ", t)
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"\s+([.,!?])", r"\1", t)
    t = re.sub(r"([.!?])[.,!?]+", r"\1", t)
    t = re.sub(r",(?:\s*,)+", ",", t)
    t = re.sub(r",(?=\S)", ", ", t)
    t = re.sub(r"([.!?])\s*,", r"\1", t)
    return t.strip(" ,")


def flat(t):
    return re.sub(r"\s+", " ", str(t or "")).strip()


def title(t):
    """easystock.html의 title()과 같은 규칙. 'ㅣ'로 이어진 제목은 앞의 두 토막만"""
    t = flat(t)
    s = re.sub(r"\s*[-–|]\s*\d{4}[./-]\d{1,2}[./-]\d{1,2}\s*$", "", re.sub(r"^[【\[][^】\]]*[】\]]\s*", "", t)) or t
    return ". ".join(x.strip() for x in re.split(r"[ㅣ|]", s)[:2] if x.strip())


def fix(t):
    for a, b in CAPTION:
        t = re.sub(a, b, t)
    return t


def alike(a, b):
    pairs = lambda s: {s[i:i + 2] for i in range(len(s) - 1)}
    x, y = pairs(re.sub(r"\W", "", a)), pairs(re.sub(r"\W", "", b))
    return bool(x and y) and len(x & y) / min(len(x), len(y)) > 0.6


def end(t):
    t = t.rstrip(" ,")
    return t if t[-1:] in ".!?" else t + "."


def day(iso):
    return f"{int(iso[5:7])}월 {int(iso[8:10])}일"


def months(t):
    return re.sub(r"(\d+)월 (\d+)일", lambda m: {6: "유", 10: "시"}.get(int(m[1]), sino(int(m[1])).replace(" ", "")) + "월 " + sino(int(m[2])).replace(" ", "") + "일", t)


def video(channel, item, most=3, long=170):
    """영상 하나: 채널 · 날짜 · 제목 · 요약 앞의 세 줄(제목이나 앞줄과 같은 말은 뺌). 길면 줄을 덜 읽음(약 30초까지)"""
    head, lines = fix(title(item["title"])), []
    for x in item.get("summary") or []:
        x = fix(flat(x))
        if x and not any(alike(x, y) for y in [head, *lines]):
            lines.append(x)
    out = ""
    for i, x in enumerate([f"{channel}, {day(item['date'])}", head, *lines[:most]]):
        x = say(months(x))
        if x and (i < 3 or len(out) + len(x) < long):
            out += " " + end(x)
    return out.strip()


ZONES = ["평소처럼 정해진 만큼만 모아요", "줍줍 구간, 조금 더 살 자리예요", "진한 줍줍 구간, 더 살 자리예요"]
LEVELS = ["평온", "조정", "깊은 조정", "줍줍권"]
rank = lambda lv: (lv >= 400) + (lv >= 700) + (lv >= 900)


def chart(name, rows, unit, by_level=()):
    """차트 하나: 종가 · 등락 · 줍줍LV · 구간 · 이 높이였던 날의 1년 뒤(가운데 값)"""
    c, lv, z = rows["c"], min(1000, rows["lv"][-1] or 0), rows["z"][-1] or 0
    pct = (c[-1] / c[-2] - 1) * 100
    price = f"{c[-1]:.2f}" if unit == "$" and c[-1] < 1000 else f"{c[-1]:.0f}"
    money = {"$": " 달러", "₩": " 원"}.get(unit, "")
    move = "전날과 같아요" if abs(pct) < 0.005 else f"전날보다 {abs(pct):.2f}% " + ("올랐어요" if pct > 0 else "내렸어요")
    past = by_level[rank(lv)].get("fwd1y_median") if len(by_level) == 4 else None
    after = f"지난 기록에서 이 높이였던 날의 일 년 뒤 가운데 값은 {'마이너스' if past < 0 else '플러스'} {abs(past) * 100:.0f}%예요" if past is not None else ""
    return " ".join(end(say(months(x))) for x in (
        f"{name}, {day(rows['d'][-1])} 종가 {price}{money}", move, f"줍줍레벨은 {lv}, {LEVELS[rank(lv)]}", ZONES[z], after) if x)


# 봇이 보내는 계좌 이름 가운데 흔한 것. 목록에 없으면 이름 없이 금액부터 읽음
ACCOUNTS = ["전체", "토스", "토스증권", "바이낸스", "메리츠", "메리츠증권", "빗썸", "업비트", "비트스플릿", "파킹통장", "국내", "미국", "해외", "코인"]
PHRASES = [
    "영", "만", "억", "원", "점", "퍼센트", "달러", "주", "종목", "건", "원, ", "원이에요", "달러예요", "퍼센트예요", "플러스", "마이너스", "계좌", "지금", "등", "모두", "각각", "그리고",
    "지금 총자산은", "보유 주식", "수익은", "손실은", "수익률", "전날보다", "올랐어요", "내렸어요", "줍줍레벨", "평온한 자리예요", "조정 자리예요", "깊은 조정 자리예요", "줍줍권이에요",
    "옅은 줍줍 구간이에요", "짙은 줍줍 구간이에요", "이 요약은 아직 목소리를 만들고 있어요",
    # 홈
    "오늘은 하실 일이 없어요", "지금은 주문이 멈춰 있어요", "줍줍 제안이", "기다리고 있어요", "운용현황에서 확인할 것이 있어요", "가진 종목 가운데 줍줍 구간은", "이에요",
    "가진 종목 가운데 줍줍 구간은 없어요", "무엇이 궁금하세요? 아래에서 골라 주세요",
    "모으기에 쓸 달러가 모자라요", "모으기에 쓸 달러가", "남았어요", "아직 모으지 않는 종목이에요", "한 번에 얼마씩 모을지 정해 주세요",
    # 주문: 화면의 글과 같은 뜻으로만. 금액은 반올림하지 않음
    "살 종목을 골라 주세요", "팔 종목을 골라 주세요", "골랐어요", "고른 종목", "얼마나 살지 정해 주세요", "얼마나 팔지 정해 주세요", "원어치", "달러어치", "삽니다", "팝니다", "모두 팝니다", "절반을 팝니다",
    "장이 열리고 한 시간 뒤에", "이하가 되면", "이상이 되면", "맞으면 주문서 보기를 눌러 주세요", "지금 손실인 종목이에요", "이대로는 주문할 수 없어요. 화면의 안내를 봐 주세요", "화면의 안내도 확인해 주세요",
    # 모으기
    "매일모으기는 하루에", "매일모으기", "한 번에", "원씩 모으고 있어요", "지금은 쉬고 있어요", "줍줍 제안", "오늘은 줍줍 제안이 없어요", "누르셔야만 삽니다",
    "모을 주식을 골라 주세요", "거래일치", "매일", "매주 월요일", "매주 화요일", "매주 수요일", "매주 목요일", "매주 금요일",
    # 종목 한 장 · 관심
    "종가는", "조회한 값은", "전날과 같아요", "화면의 날짜를 확인해 주세요", "관심 주식", "그 가운데 줍줍 구간은", "종목 화면에서 하트를 누르면 여기에 모여요",
    # 마지막 확인: 누르면 정말 나가므로 끝말을 꼭 붙임
    "맞으면 주문 확인하기를 눌러 주세요", "마지막 확인이에요", "가상계좌예요", "지정가", "달러에", "원에", "합계는", "지금 손실인 종목도 들어 있어요", "이대로 팔면 손해가", "원쯤이에요", "이미 예약해 둔 종목이 있어요",
    "누르면 바로 주문이 나가요", "누르면 바로 예약돼요", "원씩 모을게요", "원씩 다시 모아요", "모으기를 멈춰요. 가진 주식은 그대로 남아요", "누르면 바로 바뀌어요", "주문을 취소해요", "누르면 취소 요청이 나가요",
    # 바로가기
    "걸린 주문이 없어요", "걸린 주문이", "있어요", "지금 쓸 수 있는 돈은", "파킹통장에", "스플릿", "차수 가운데", "차수를 갖고 있어요", "주식 비중은", "목표는",
]


def bank(names=()):
    """{토막 글: 읽을 글}. easystock.html의 VOICE와 TELL이 찾는 글과 같아야 함(test_speech.py가 대조)"""
    out = {p: p.strip(" ,") for p in PHRASES}
    out["매월 1일"] = "매월 첫날"
    out |= {f"매주 {d}요일": f"매주 {d}요일마다" for d in "월화수목금"}
    for d in range(1, 10):
        for u in ("천", "백"):
            for s in ("", "만", "억"):
                w = ("" if d == 1 else DIGIT[d]) + u + s
                out[w] = w
    for n in range(1, 100):
        for s in ("", "만", "억"):
            w = group(n) + s
            out[w] = w
    for n in range(0, 100):
        out[(sino(n)) + " 점"] = sino(n) + " 점"
    for d in range(10):
        out[DIGIT[d] + " 퍼센트예요"] = DIGIT[d] + " 퍼센트예요"
        out[DIGIT[d] + " 퍼센트"] = DIGIT[d] + " 퍼센트"
    for n in range(1, 61):
        out[f"{n}종목"] = say(f"{n}종목")
        if n <= 20:
            out[f"{n}건"] = say(f"{n}건")
        if n <= 5:
            out[f"{n}거래일치"] = say(f"{n}거래일치")
    for x in [*ACCOUNTS, *names]:
        if say(x):
            out["@" + x] = say(x)
    return out
