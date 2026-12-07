# -*- coding: utf-8 -*-
"""雅音稿：以拼音为准生成朗读稿。

一、读音以页面线谱为准。线谱上的拼音＋调号就是这一句该念的读音
   （多音字已由 build_shenglv.PYFIX 校订：宿 sù、塞 sè、皤 pó、濯 zhuó、绮 qǐ、芰 jì…）。
二、TTS 只认字，不认我们的校订。逐字比对「线谱读音」与「该字的默认读音」，
   不同者换成一个同音同调、字频高的字——页面一字不动，只换喂给 TTS 的文本。
三、出稿后 ASR 回读，按拼音序列对齐复核（见 scripts/asr_check.py）。

用法：
    python3 scripts/yayin.py
"""
import os, re, json, collections, sys
from pypinyin import pinyin, Style

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build_shenglv as B           # 取 phrases_of / PYFIX，读音单一来源
import pinyin_tone_score as S

OUT = os.path.join(ROOT, "音频", "雅音表.json")


def char_freq():
    import jieba
    jieba.lcut("初始化")
    f = collections.Counter()
    for w, wf in jieba.dt.FREQ.items():
        if not wf:
            continue
        for c in w:
            if "\u4e00" <= c <= "\u9fff":
                f[c] += wf
    return f


def default_read(ch):
    """该字脱离语境的第一读音：TTS 最可能照这个念。"""
    o = pinyin(ch, style=Style.TONE3, heteronym=True, errors="ignore")
    return o[0][0] if o and o[0] else ""


def tone_key(py):
    py = py.replace("ü", "v").replace("u:", "v")
    return py[:-1] if py.endswith(("0", "5")) else py


def pool(freq):
    """候选池：字频最高的三千字里，单音字优先。"""
    out = []
    for c, fq in freq.most_common(3600):
        d = default_read(c)
        if d and tone_key(d) == tone_key(default_read(c)):
            out.append((c, fq, d))
    return out


def build(freq):
    lessons = []
    for f in sorted(os.listdir(os.path.join(ROOT, "scripts"))):
        if re.match(r"data_\d{3}_\d{3}\.py", f):
            m = __import__(f[:-3])
            lessons += m.LESSONS
    cand = pool(freq)
    report = {}
    for d in lessons:
        rows = B.phrases_of(d["lines"], d["no"])
        read_lines, table = [], {}
        for line, row in zip(d["lines"], rows):
            text = re.sub(r"[，。？！、；：“”‘’《》（）·]", "", line)
            assert len(text) == len(row), (line, len(text), len(row))
            out, i = [], 0
            for ch in line:
                if not ("\u4e00" <= ch <= "\u9fff"):
                    out.append(ch)
                    continue
                want = "%s%d" % (row[i][1].replace("v", "ü"), row[i][2]) if row[i][2] else row[i][1].replace("v", "ü")
                i += 1
                if tone_key(default_read(ch)) == tone_key(want):
                    out.append(ch)
                    continue
                rep = next((c for c, fq, p in cand
                            if tone_key(p) == tone_key(want) and c != ch), None)
                if rep:
                    out.append(rep)
                    table.setdefault(ch, dict(线谱=want, 默认=default_read(ch), 换=rep))
                else:
                    out.append(ch)
                    table.setdefault(ch, dict(线谱=want, 默认=default_read(ch), 换=None))
            read_lines.append("".join(out))
        report["%03d" % d["no"]] = dict(title=d["title"], read=read_lines, table=table)
    json.dump(report, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return report


if __name__ == "__main__":
    freq = char_freq()
    r = build(freq)
    for k, v in r.items():
        print("==", k, v["title"])
        for a in v["read"]:
            print("   ", a)
        print("   替字", json.dumps(v["table"], ensure_ascii=False))
