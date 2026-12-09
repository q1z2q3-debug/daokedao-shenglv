# -*- coding: utf-8 -*-
"""声律启蒙音轨装配：一段一条，报题一遍＋分段慢读，段间 0.8 秒、末尾留白 2.8 秒。

用法：python3 scripts/assemble.py 1 2 3
中间件在 音频/中间/NNN-{t,a,b,c,...}.wav，成片 音频/第NNN课-<题名>-朗诵.mp3。
"""
import os, sys, subprocess, json
from pydub import AudioSegment

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MID = os.path.join(ROOT, "音频", "中间")
OUT = os.path.join(ROOT, "音频")
TITLES = {1: "一东上", 2: "一东中", 3: "一东下",
          4: "二冬上", 5: "二冬中", 6: "二冬下",
          7: "三江上", 8: "三江中", 9: "三江下",
          10: "四支上", 11: "四支中", 12: "四支下",
          13: "五微上", 14: "五微中", 15: "五微下",
          16: "六鱼上", 17: "六鱼中", 18: "六鱼下",
          19: "七虞上", 20: "七虞中", 21: "七虞下",
          22: "八齐上", 23: "八齐中", 24: "八齐下",
          25: "九佳上", 26: "九佳中", 27: "九佳下",
          28: "十灰上", 29: "十灰中", 30: "十灰下",
          31: "十一真上", 32: "十一真中", 33: "十一真下",
          34: "十二文上", 35: "十二文中", 36: "十二文下",
          37: "十三元上", 38: "十三元中", 39: "十三元下",
          40: "十四寒上", 41: "十四寒中", 42: "十四寒下",
          43: "十五删上", 44: "十五删中", 45: "十五删下",
          46: "一先上", 47: "一先中", 48: "一先下",
          49: "二萧上", 50: "二萧中", 51: "二萧下",
          52: "三肴上", 53: "三肴中", 54: "三肴下",
          55: "四豪上", 56: "四豪中", 57: "四豪下",
          58: "五歌上", 59: "五歌中", 60: "五歌下",
          61: "六麻上", 62: "六麻中", 63: "六麻下",
          64: "七阳上", 65: "七阳中", 66: "七阳下",
          67: "八庚上", 68: "八庚中", 69: "八庚下",
          70: "九青上", 71: "九青中", 72: "九青下",
          73: "十蒸上", 74: "十蒸中", 75: "十蒸下",
          88: "十五咸上", 89: "十五咸中", 90: "十五咸下",
          85: "十四盐上", 86: "十四盐中", 87: "十四盐下",
          82: "十三覃上", 83: "十三覃中", 84: "十三覃下",
          79: "十二侵上", 80: "十二侵中", 81: "十二侵下",
          76: "十一尤上", 77: "十一尤中", 78: "十一尤下"}
GAP, TAIL, HEAD_GAP = 800, 2800, 1200


def trim(a, thr=-45, pad=180):
    """切掉 TTS 自带的头尾静默，只留 180ms，段间节奏由装配统一给。"""
    from pydub.silence import detect_leading_silence
    lead = detect_leading_silence(a, silence_threshold=thr, chunk_size=10)
    tail = detect_leading_silence(a.reverse(), silence_threshold=thr, chunk_size=10)
    s = max(0, lead - pad)
    e = max(0, tail - pad)
    return a[s:len(a) - e]


def cues(no):
    files = sorted(f for f in os.listdir(MID) if f.startswith(f"{no:03d}-") and "-raw" not in f)
    order = {k: i for i, k in enumerate("tabcdefgh")}
    return sorted(files, key=lambda f: order.get(f.split("-")[1][0], 9))


def build(no, loudnorm=True):
    seg = AudioSegment.silent(duration=0)
    silent8 = AudioSegment.silent(duration=GAP)
    for i, f in enumerate(cues(no)):
        a = AudioSegment.from_wav(os.path.join(MID, f))
        a = a.set_frame_rate(44100).set_channels(1)
        a = trim(a)
        if i:
            seg += AudioSegment.silent(duration=HEAD_GAP if i == 1 else GAP)
        seg += a
    seg += AudioSegment.silent(duration=TAIL)
    raw = os.path.join(MID, f"{no:03d}-raw.wav")
    seg.export(raw, format="wav")

    mp3 = os.path.join(OUT, f"第{no:03d}课-{TITLES[no]}-朗诵.mp3")
    if loudnorm:
        # 响度统一到 -18 LUFS，峰值压到 -1.5 dB
        cmd = ["ffmpeg", "-y", "-i", raw, "-af",
               "rubberband=tempo=0.70,loudnorm=I=-18:TP=-1.5:LRA=11", "-ar", "44100", "-ac", "1",
               "-b:a", "96k", mp3]
    else:
        cmd = ["ffmpeg", "-y", "-i", raw, "-ar", "44100", "-ac", "1", "-b:a", "96k", mp3]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return mp3


def probe(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "format=duration,size", "-of", "json", p],
                         capture_output=True, text=True).stdout
    return json.loads(out)["format"]


def peak(p):
    out = subprocess.run(["ffmpeg", "-i", p, "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    for line in out.splitlines():
        if "max_volume" in line:
            return line.strip()
    return "peak ?"


if __name__ == "__main__":
    for a in sys.argv[1:]:
        no = int(a)
        p = build(no)
        info = probe(p)
        print("ok", os.path.basename(p), f'{float(info["duration"]):.1f}s',
              f'{int(info["size"])/1024:.0f}KB', peak(p))
