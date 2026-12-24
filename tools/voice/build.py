"""미니앱이 읽어 줄 소리 만들기. GitHub Actions(.github/workflows/voice.yml)에서 실행

  python build.py --out OUT [--old OLD]     # 공개 자료(영상 요약·차트·줍줍 위치) → OUT/d/*.mp3 · OUT/index.json
  python build.py --bank DIR [--names JSON] # 자산 화면용 토막 소리 → DIR/*.mp3 · DIR/bank.json (목록이 바뀔 때만)

- 목소리: Supertonic 3(공개 모델, OpenRAIL-M)의 여성 앵커 목소리 F3. API 키 없음, 서버 없음.
- 같은 글은 다시 만들지 않음: 파일 이름이 글·목소리의 해시라서 OLD에 있으면 그대로 옮김.
- 잔고·보유 수량 같은 개인 자료는 여기 들어오지 않음. 이 스크립트가 읽는 것은 공개 사이트의 JSON뿐.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile, urllib.request
from datetime import datetime, timezone
from pathlib import Path

import speech

BASE = "https://uio412-source.github.io/my-website/data/ungjup/"
VOICE, SPEED, STEPS = "F3", 1.1, 10
CHARTS = ["ndx", "spy", "gld", "ks200", "btc"]      # easystock.html의 PUB과 같은 종목
_tts = None


def pull(name):
    req = urllib.request.Request(BASE + name + ".json", headers={"User-Agent": "mini-app voice", "Cache-Control": "no-cache"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def name_of(text, speed=SPEED):
    return hashlib.sha1(f"{VOICE}|{speed}|{STEPS}|{text}".encode()).hexdigest()[:14] + ".mp3"


def record(text, path, speed=SPEED):
    """글 하나 → mp3(모노). 앞뒤 빈 소리를 잘라 냄. 길이(초)를 돌려줌.
    짧은 말은 가끔 비거나 늘어지게 나와서, 음절 수에 맞는 길이가 나올 때까지 씨앗을 바꿔 다시 만듦"""
    global _tts
    import numpy as np
    if _tts is None:
        from supertonic import TTS
        t = TTS()
        _tts = (t, t.get_voice_style(voice_name=VOICE))
    tts, style = _tts
    syllables, x, rate = max(1, sum("가" <= c <= "힣" for c in text)), None, tts.sample_rate
    for seed in range(8):
        np.random.seed(seed)
        wav, _ = tts.synthesize(text, voice_style=style, lang="ko", total_steps=STEPS, speed=speed, silence_duration=0.18)
        y = np.asarray(wav, dtype=np.float32).reshape(-1)
        loud = np.flatnonzero(np.abs(y) > 0.008)
        if not len(loud) or float(np.abs(y).max()) < 0.05:
            continue
        y = y[max(0, loud[0] - int(rate * .015)):loud[-1] + int(rate * .03)]
        if .07 * syllables < len(y) / rate < .3 * syllables + .45:
            x = y
            break
    if x is None:
        raise RuntimeError("소리가 제대로 안 나옴: " + text)
    x = x / max(1e-6, float(np.abs(x).max())) * 0.89
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(rate), "-ac", "1", "-i", "-", "-ac", "1", "-ar", "24000", "-b:a", "48k", str(path)],
                   input=x.astype("<f4").tobytes(), check=True)
    return round(len(x) / rate, 2)


def scripts():
    """{화면 열쇠: 읽을 글}. 열쇠에 날짜·LV가 들어 있어 화면과 자료가 다르면 옛 소리를 틀지 않음"""
    out = {}
    for c in pull("youtube_live").get("channels", []):
        for v in c.get("items", [])[:4]:
            out["v|" + v["id"]] = speech.video(c["name"], v)
    for a in pull("index").get("assets", [])[:6]:
        if a.get("last", {}).get("lv") and len(a.get("stats", {}).get("by_level", [])) == 4:
            lv = min(1000, a["last"]["lv"])
            out[f"l|{a['name']}|{lv}"] = speech.level(a["name"], lv, a["stats"]["by_level"])
    for k in CHARTS:
        j = pull(k)
        if len(j["rows"]["c"]) > 60:
            out[f"c|{j['meta']['name']}|{j['rows']['d'][-1][2:].replace('-', '.')}"] = speech.chart(j["meta"]["name"], j["rows"], j["meta"]["unit"])
    return out


def daily(out, old):
    todo, clips = scripts(), {}
    known = {}
    if old and (old / "index.json").exists():
        known = {f: s for f, s, *_ in json.loads((old / "index.json").read_text("utf-8"))["clips"].values()}
    (out / "d").mkdir(parents=True, exist_ok=True)
    made = 0
    for key, text in todo.items():
        f = name_of(text)
        if f in known and (old / "d" / f).exists():
            shutil.copy2(old / "d" / f, out / "d" / f)
            clips[key] = [f, known[f], text]
            continue
        try:
            clips[key] = [f, record(text, out / "d" / f), text]
            made += 1
        except Exception as e:      # 한 편이 안 되어도 나머지는 만듦
            print("::warning::못 만든 소리", key, e)
    if not clips:
        sys.exit("소리를 하나도 못 만듦")
    (out / "index.json").write_text(json.dumps({"v": 1, "at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "voice": VOICE, "clips": clips},
                                               ensure_ascii=False, separators=(",", ":")), "utf-8")
    print(f"소리 {len(clips)}편, 새로 만든 것 {made}편, {sum(c[1] for c in clips.values()):.0f}초")
    changed = made or set(known) != {c[0] for c in clips.values()}
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as o:
            o.write(f"changed={'true' if changed else 'false'}\n")


def bank(folder, names):
    folder.mkdir(parents=True, exist_ok=True)
    at = folder / "bank.json"
    old = json.loads(at.read_text("utf-8")) if at.exists() else {}
    out = {}
    for key, text in speech.bank(names).items():
        f = name_of(text)
        try:
            out[key] = [f, old[key][1]] if old.get(key, [""])[0] == f and (folder / f).exists() else [f, record(text, folder / f)]
        except RuntimeError as e:      # 빠진 토막은 화면이 건너뛰고 읽음
            print("::warning::", e)
    keep = {f for f, _ in out.values()}
    for f in folder.glob("*.mp3"):
        if f.name not in keep:
            f.unlink()
    at.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), "utf-8")
    print(f"토막 {len(out)}개, {sum(s for _, s in out.values()):.0f}초, {sum(f.stat().st_size for f in folder.glob('*.mp3')) / 1e6:.1f}MB")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--out", type=Path); a.add_argument("--old", type=Path)
    a.add_argument("--bank", type=Path); a.add_argument("--names", type=Path)
    a = a.parse_args()
    if a.bank:
        bank(a.bank, json.loads(a.names.read_text("utf-8")) if a.names else [])
    if a.out:
        daily(a.out, a.old)
