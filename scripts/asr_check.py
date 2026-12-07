# -*- coding: utf-8 -*-
"""ASR 拼音复核：不看字，只看拼音。

ASR 把「宿」听成「溯」、「濯」听成「卓」都是同音误听，按字比对会误判；
按拼音序列对齐，只报真正读错的音节。真值取页面线谱读音（build_shenglv.phrases_of）。

用法：
    python3 scripts/asr_check.py 001     # 读 音频/中间/asr-001.txt
"""
import os, re, sys, json
from pypinyin import pinyin, Style

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build_shenglv as B
import importlib, difflib

HAN = re.compile(r"[\u4e00-\u9fff]")


def py_seq(text):
    """返回 [(字, 无声调音节)]。ASR 只给字，多音字取第一个读音，另存全部读音供宽松比对。"""
    out = []
    for ch, o in zip(text, pinyin(text, style=Style.TONE3, neutral_tone_with_five=False, heteronym=True)):
        if not o:
            continue
        alts = [x.rstrip("012345").replace("ü", "v") for x in o]
        out.append((ch, alts[0], alts))
    return out


def load(no):
    path = os.path.join(ROOT, "音频", "中间", f"asr-{no}.txt")
    return open(path, encoding="utf-8").read()


def lesson(no):
    import glob, os.path as osp
    for f in sorted(glob.glob(osp.join(ROOT, "scripts", "data_*.py"))):
        mod = importlib.import_module(osp.basename(f)[:-3])
        for x in mod.LESSONS:
            if x["no"] == int(no):
                return x
    raise KeyError(no)


def truth(no):
    d = lesson(no)
    rows = B.phrases_of(d["lines"], int(no))
    seq = []
    for row in rows:
        for ch, p, tone in row:
            seq.append((ch, p.rstrip("012345").replace("v", "v")))
    return d, seq


def main(no):
    d, want = truth(no)
    got = py_seq("".join(HAN.findall(load(no))))
    wa = "".join(x[1] for x in want)
    ga = "".join(x[1] for x in got)
    sm = difflib.SequenceMatcher(None, wa, ga, autojunk=False)
    # 逐音节对齐：开阔窗口内按字级 allot
    wa_s = [x[1] for x in want]
    ga_s = [x[1] for x in got]
    print(f"== {no} {d['title']}  线谱 {len(wa_s)} 音节 / 回读 {len(ga_s)} 音节")
    ops = difflib.SequenceMatcher(None, wa_s, ga_s, autojunk=False).get_opcodes()
    bad = 0
    for tag, i1, i2, j1, j2 in ops:
        if tag == "equal":
            continue
        w = "".join(f"{want[k][0]}({want[k][1]})" for k in range(i1, i2))
        g = "".join(f"{got[k][0]}({got[k][1]})" for k in range(j1, j2))
        def same(k):
            want_k = wa_s[i1 + k]
            got_k = got[j1 + k]
            # ASR 给的是字，多音字只要任一读音对得上就算过（声调另有探针把关）
            return want_k == got_k[1] or want_k in got_k[2]

        diff = [k for k in range(min(i2 - i1, j2 - j1)) if not same(k)]
        if diff:
            bad += len(diff)
            print(f"  异音 线谱[{w}] ← 回读[{g}]")
    print("  结论：", "过（差异皆为同音误听）" if not bad else f"{bad} 处异音，需重录")


if __name__ == "__main__":
    for a in sys.argv[1:]:
        main("%03d" % int(a))
