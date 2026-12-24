import re
import unittest

from speech import bank, chart, level, say, sino, title, video


class Numbers(unittest.TestCase):
    def test_sino(self):
        for n, s in {0: "영", 10: "십", 11: "십일", 100: "백", 1500: "천오백", 10000: "만", 6237042: "육백이십삼만 칠천사십이", 110000000: "일억 천만"}.items():
            self.assertEqual(sino(n), s)

    def test_say(self):
        for a, b in {
            "1.2% 상승": "일 점 이 퍼센트 상승", "0.82%": "영 점 팔이 퍼센트", "2,500억 달러": "이천오백억 달러", "-3.3%": "마이너스 삼 점 삼 퍼센트",
            "S&P 500": "에스앤피 오백", "S&P500": "에스앤피 오백", "AI 소프트웨어": "에이아이 소프트웨어", "미·중 무역": "미중 무역",
            "6개월": "육개월", "5배": "다섯 배", "6거래일 중에 5거래일": "육거래일 중에 오거래일", "20일선, 50일선": "이십일선, 오십일선",
            "3분의 1": "삼분의 일", "$6.5억": "육 점 오억 달러", "3회": "삼회", "85%로": "팔십오 퍼센트로", "30대라면": "삼십대라면", "시장 3곳": "시장 세 곳",
            "CES 2027": "씨이에스 이천이십칠", "200일선": "이백일선", "🔥 오늘": "오늘", "1.3%p": "일 점 삼 퍼센트포인트", "24%, 33%": "이십사 퍼센트, 삼십삼 퍼센트",
        }.items():
            self.assertEqual(say(a), b, a)


class Scripts(unittest.TestCase):
    item = {"date": "2026-12-23", "title": "【미국 증시 오늘의 요약】 미·중 무역 휴전 6개월 연장! 엔비디아 4.4% 반등…산타 랠리 올까? - 2026/12/23",
            "summary": ["금일 미국 증시는 상승 마감했습니다.", "이날 알센표 지수는 0.82% % 나스닥 지수는 1.2% 상세했습니다.", "금일 미국 증시는 상승 마감했습니다!", "셋째 줄", "넷째 줄"]}

    def test_title(self):
        self.assertEqual(title(self.item["title"]), "미·중 무역 휴전 6개월 연장! 엔비디아 4.4% 반등…산타 랠리 올까?")

    def test_video(self):
        t = video("오선의 미국 증시", self.item)
        self.assertEqual(t, "오선의 미국 증시, 십이월 이십삼일. 미중 무역 휴전 육개월 연장! 엔비디아 사 점 사 퍼센트 반등, 산타 랠리 올까? "
                            "금일 미국 증시는 상승 마감했습니다. 이날 에스앤피 오백 지수는 영 점 팔이 퍼센트, 나스닥 지수는 일 점 이 퍼센트 상승했습니다. 셋째 줄.")

    def test_chart(self):
        rows = {"d": ["2026-06-09", "2026-06-10"], "c": [100, 101], "lv": [1, 420], "z": [0, 1]}
        self.assertEqual(chart("QQQ", rows, "$"), "큐큐큐, 유월 십일 종가 백일 점 영영 달러. 전날보다 일 점 영영 퍼센트 올랐어요. 줍줍레벨은 사백이십, 조정. 줍줍 구간, 조금 더 살 자리예요.")

    def test_level(self):
        by = [{"days": 5242, "fwd1y_up": .851}] * 4
        self.assertEqual(level("나스닥100", 120, by), "나스닥백 줍줍레벨은 백이십, 평온. 과거 오천이백사십이일이 지금과 같은 자리였고, 일 년 뒤 팔십오 퍼센트가 올라 있었어요.")

    def test_only_sayable(self):
        for t in bank(["KODEX 200타겟위클리커버드콜", "SK하이닉스"]).values():
            self.assertRegex(t, r"^[가-힣A-Za-z ,.!?]+$")
        self.assertIsNone(re.search(r"[\d%$]", video("위폴 WePoll", self.item)))


if __name__ == "__main__":
    unittest.main()
