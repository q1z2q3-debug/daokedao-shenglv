# -*- coding: utf-8 -*-
"""《润泽说 道可道之声律启蒙》课页装配器。

数据：scripts/data_*.py，暴露 LESSONS = [dict, ...]。
课次：scripts/outline.py，OUTLINE 为全卷九十课骨架。
产物：docs/lessonNNN.html、docs/index.html、docs/课次表.html、docs/fig/线谱-NNN.svg。
版式沿用唐诗、宋诗两卷的 base.css（骨架）+ theme.css（版式层），另加「对句」一层样式。
"""
import os, re, glob, importlib.util, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from pinyin_tone_score import build as build_score  # noqa
from outline import OUTLINE  # noqa
from pypinyin import lazy_pinyin, Style

BOOK = "润泽说 道可道之声律启蒙 · 蒙学"
CN = "〇一二三四五六七八九"


def cn_num(n, width=3):
    s = "".join(CN[int(c)] for c in str(n))
    return "〇" * (width - len(s)) + s


def load_lessons():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, "scripts", "data_*.py"))):
        spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        out.extend(m.LESSONS)
    out.sort(key=lambda d: d["no"])
    return out


def clauses_of(lines):
    out = []
    for line in lines:
        for c in re.findall(r"[^，。？！；、]+[，。？！；]?", line):
            c = c.strip()
            if c:
                out.append(c)
    return out


# 多音字校订：键（课号, 字）→（拼音, 调号）。每课只改第一次出现。
PYFIX = {
    (88, "缄"): ("jiān", 1),
    (88, "睍"): ("xiàn", 4),
    (88, "睆"): ("huǎn", 3),
    (88, "犊"): ("dú", 2),
    (89, "瓘"): ("guàn", 4),
    (89, "瑊"): ("jiān", 1),
    (89, "巘"): ("yǎn", 3),
    (89, "逖"): ("tì", 4),
    (90, "鲠"): ("gěng", 3),
    (90, "毚"): ("chán", 2),
    (90, "缁"): ("zī", 1),
    (85, "飁"): ("xí", 2),
    (85, "槊"): ("shuò", 4),
    (85, "曜"): ("yào", 4),
    (86, "湛"): ("zhàn", 4),
    (86, "邃"): ("suì", 4),
    (86, "弈"): ("yì", 4),
    (87, "闾"): ("lǘ", 2),
    (87, "阎"): ("yán", 2),
    (87, "髯"): ("rán", 2),
    (87, "碏"): ("què", 4),
    (87, "褊"): ("biǎn", 3),
    (82, "挼"): ("ruó", 2),
    (82, "翙"): ("huì", 4),
    (82, "眈"): ("dān", 1),
    (83, "覃"): ("tán", 2),
    (83, "狙"): ("jū", 1),
    (84, "浚"): ("jùn", 4),
    (84, "纻"): ("zhù", 4),
    (84, "骖"): ("cān", 1),
    (79, "砧"): ("zhēn", 1),
    (79, "缶"): ("fǒu", 3),
    (79, "卞"): ("biàn", 4),
    (80, "犍"): ("jiān", 1),
    (80, "牝"): ("pìn", 4),
    (80, "璞"): ("pú", 2),
    (80, "韶"): ("sháo", 2),
    (81, "罕"): ("hǎn", 3),
    (81, "邹"): ("zōu", 1),
    (81, "魄"): ("pò", 4),
    (76, "棹"): ("zhào", 4),
    (76, "猷"): ("yóu", 2),
    (76, "粲"): ("càn", 4),
    (77, "耜"): ("sì", 4),
    (77, "鸠"): ("jiū", 1),
    (77, "鹗"): ("è", 4),
    (78, "豮"): ("fén", 2),
    (78, "豕"): ("shǐ", 3),
    (78, "畴"): ("chóu", 2),
    (78, "阐"): ("chǎn", 3),
    (73, "罾"): ("zēng", 1),
    (73, "鹍"): ("kūn", 1),
    (73, "縢"): ("téng", 2),
    (74, "昶"): ("chǎng", 3),
    (74, "泮"): ("pàn", 4),
    (75, "鹄"): ("hú", 2),
    (75, "襄"): ("xiāng", 1),
    (75, "颠"): ("diān", 1),
    (74, "蔚"): ("yù", 4),
    (70, "扃"): ("jiōng", 1),
    (70, "翎"): ("líng", 2),
    (70, "吮"): ("shǔn", 3),
    (70, "榭"): ("xiè", 4),
    (71, "枰"): ("píng", 2),
    (71, "纡"): ("yū", 1),
    (71, "胤"): ("yìn", 4),
    (71, "蛱"): ("jiá", 2),
    (71, "萤"): ("yíng", 2),
    (72, "荻"): ("dí", 2),
    (72, "蓂"): ("míng", 2),
    (72, "柞"): ("zuò", 4),
    (72, "鹡"): ("jí", 2),
    (72, "鸰"): ("líng", 2),
    (72, "铎"): ("duó", 2),
    (67, "酲"): ("chéng", 2),
    (67, "侈"): ("chǐ", 3),
    (67, "赓"): ("gēng", 1),
    (67, "霓"): ("ní", 2),
    (68, "匼"): ("kē", 1),
    (68, "匝"): ("zā", 1),
    (68, "瑽"): ("cōng", 1),
    (68, "琤"): ("chēng", 1),
    (68, "藜"): ("lí", 2),
    (68, "藿"): ("huò", 4),
    (68, "蟾"): ("chán", 2),
    (69, "雉"): ("zhì", 4),
    (69, "楮"): ("chǔ", 3),
    (69, "遽"): ("jù", 4),
    (69, "浥"): ("yì", 4),
    (69, "哦"): ("é", 2),
    (61, "赪"): ("chēng", 1),
    (61, "衙"): ("yá", 2),
    (61, "笳"): ("jiā", 1),
    (61, "筚"): ("bì", 4),
    (61, "篥"): ("lì", 4),
    (62, "菽"): ("shū", 1),
    (62, "秫"): ("shú", 2),
    (62, "畦"): ("qí", 2),
    (62, "啜"): ("chuò", 4),
    (63, "槎"): ("chá", 2),
    (63, "箧"): ("qiè", 4),
    (63, "谪"): ("zhé", 2),
    (63, "汨"): ("mì", 4),
    (64, "绛"): ("jiàng", 4),
    (64, "眺"): ("tiào", 4),
    (64, "鬓"): ("bìn", 4),
    (65, "卉"): ("huì", 4),
    (65, "塞"): ("sài", 4),
    (65, "衮"): ("gǔn", 3),
    (65, "谏"): ("jiàn", 4),
    (66, "亸"): ("duǒ", 3),
    (66, "梵"): ("fàn", 4),
    (66, "霭"): ("ǎi", 3),
    (66, "煌"): ("huáng", 2),
    (66, "韶"): ("sháo", 2),
    (61, "长"): ("zhǎng", 3),
    (87, "长"): ("cháng", 2),   # 心褊小人长戚戚：长 = 常常
    (63, "还"): ("huán", 2),
    (63, "长"): ("cháng", 2),
    (1, "宿"): ("sù", 4),
    (16, "车"): ("jū", 1),
    (17, "车"): ("jū", 1),
    (18, "车"): ("jū", 1),
    (1, "空"): ("kōng", 1),
    (1, "濯"): ("zhuó", 2),
    (2, "塞"): ("sè", 4),
    (2, "绮"): ("qǐ", 3),
    (2, "巷"): ("xiàng", 4),
    (3, "塞"): ("sè", 4),
    (3, "皤"): ("pó", 2),
    (3, "芰"): ("jì", 4),
    (4, "舂"): ("chōng", 1),
    (4, "螭"): ("chī", 1),
    (4, "调"): ("tiáo", 2),
    (5, "薄"): ("bó", 2),
    (5, "菡"): ("hàn", 4),
    (5, "萏"): ("dàn", 4),
    (5, "饔"): ("yōng", 1),
    (6, "重"): ("chóng", 2),
    (6, "慵"): ("yōng", 1),
    (6, "殛"): ("jí", 2),
    (6, "大"): ("dà", 4),
    (6, "夫"): ("fū", 1),
    (7, "斝"): ("jiǎ", 3),
    (7, "釭"): ("gāng", 1),
    (7, "幢"): ("chuáng", 2),
    (7, "裳"): ("cháng", 2),
    (7, "逄"): ("páng", 2),
    (8, "幢"): ("chuáng", 2),
    (8, "降"): ("xiáng", 2),
    (9, "摐"): ("chuāng", 1),
    (9, "鲋"): ("fù", 4),
    (9, "华"): ("huà", 4),
    (9, "宿"): ("sù", 4),
    (9, "闼"): ("tà", 4),
    (9, "簿"): ("bù", 4),
    (10, "颉"): ("jié", 2),
    (10, "夔"): ("kuí", 2),
    (10, "鸲"): ("qú", 2),
    (10, "鹆"): ("yù", 4),
    (10, "鸶"): ("sī", 1),
    (10, "荼"): ("tú", 2),
    (10, "蘼"): ("mí", 2),
    (10, "菡"): ("hàn", 4),
    (10, "萏"): ("dàn", 4),
    (11, "笺"): ("jiān", 1),
    (11, "罴"): ("pí", 2),
    (11, "汾"): ("fén", 2),
    (11, "岘"): ("xiàn", 4),
    (11, "橹"): ("lǔ", 3),
    (11, "咿"): ("yī", 1),
    (11, "轧"): ("yà", 4),
    (12, "鹂"): ("lí", 2),
    (12, "弄"): ("nòng", 4),
    (12, "龟"): ("guī", 1),
    (13, "欹"): ("qī", 1),
    (13, "矶"): ("jī", 1),
    (13, "玑"): ("jī", 1),
    (13, "莎"): ("suō", 1),
    (13, "坠"): ("zhuì", 4),
    (14, "玳"): ("dài", 4),
    (14, "瑁"): ("mào", 4),
    (14, "灼"): ("zhuó", 2),
    (14, "臻"): ("zhēn", 1),
    (14, "堕"): ("duò", 4),
    (15, "尨"): ("máng", 2),
    (15, "暄"): ("xuān", 1),
    (15, "韡"): ("wěi", 3),
    (16, "弋"): ("yì", 4),
    (16, "蔺"): ("lìn", 4),
    (16, "绰"): ("chuò", 4),
    (16, "胥"): ("xū", 1),
    (16, "靡"): ("mǐ", 3),
    (16, "璧"): ("bì", 4),
    (17, "褐"): ("hè", 4),
    (17, "裾"): ("jū", 1),
    (17, "藻"): ("zǎo", 3),
    (17, "若"): ("ruò", 4),
    (17, "吝"): ("lìn", 4),
    (18, "耒"): ("lěi", 3),
    (18, "耜"): ("sì", 4),
    (18, "畎"): ("quǎn", 3),
    (18, "浍"): ("huì", 4),
    (18, "驷"): ("sì", 4),
    (18, "赦"): ("shè", 4),
    (18, "曳"): ("yè", 4),
    (19, "凫"): ("fú", 2),
    (19, "棹"): ("zhào", 4),
    (19, "颔"): ("hàn", 4),
    (20, "榼"): ("kē", 1),
    (20, "郇"): ("xún", 2),
    (20, "鸜"): ("qú", 2),
    (21, "晡"): ("bū", 1),
    (21, "衢"): ("qú", 2),
    (21, "遁"): ("dùn", 4),
    (21, "股"): ("gǔ", 3),
    (21, "勣"): ("jì", 1),
    (22, "岫"): ("xiù", 4),
    (22, "凫"): ("fú", 2),
    (22, "霓"): ("ní", 2),
    (22, "虞"): ("yú", 2),
    (22, "嘶"): ("sī", 1),
    (22, "绰"): ("chuò", 4),
    (22, "长"): ("cháng", 2),
    (23, "圭"): ("guī", 1),
    (23, "鼙"): ("pí", 2),
    (23, "翥"): ("zhù", 4),
    (23, "鸾"): ("luán", 2),
    (23, "乐"): ("yuè", 4),
    (24, "犀"): ("xī", 1),
    (24, "骢"): ("cōng", 1),
    (24, "欹"): ("qī", 1),
    (24, "闺"): ("guī", 1),
    (25, "钿"): ("diàn", 4),
    (25, "钗"): ("chāi", 1),
    (25, "圉"): ("yǔ", 3),
    (25, "喈"): ("jiē", 1),
    (25, "诙"): ("huī", 1),
    (25, "斋"): ("zhāi", 1),
    (26, "差"): ("chā", 1),
    (26, "荠"): ("jì", 4),
    (26, "哇"): ("wā", 1),
    (26, "行"): ("háng", 2),
    (27, "蜗"): ("wō", 1),
    (27, "髻"): ("jì", 4),
    (27, "沽"): ("gū", 1),
    (27, "簪"): ("zān", 1),
    (27, "犀"): ("xī", 1),
    (28, "曜"): ("yào", 4),
    (28, "召"): ("shào", 4),
    (28, "魋"): ("tuí", 2),
    (28, "阆"): ("làng", 4),
    (28, "薰"): ("xūn", 1),
    (28, "冀"): ("jì", 4),
    (29, "醅"): ("pēi", 1),
    (29, "隈"): ("wēi", 1),
    (29, "糵"): ("niè", 4),
    (29, "庾"): ("yǔ", 3),
    (29, "羯"): ("jié", 2),
    (30, "咎"): ("jiù", 4),
    (30, "箸"): ("zhù", 4),
    (30, "荄"): ("gāi", 1),
    (30, "藓"): ("xiǎn", 3),
    (30, "剜"): ("wān", 1),
    (31, "獬"): ("xiè", 4),
    (31, "豸"): ("zhì", 4),
    (31, "啭"): ("zhuàn", 4),
    (31, "粼"): ("lín", 2),
    (32, "绶"): ("shòu", 4),
    (32, "弹"): ("tán", 2),
    (32, "屐"): ("jī", 1),
    (32, "筠"): ("yún", 2),
    (33, "嫔"): ("pín", 2),
    (33, "钧"): ("jūn", 1),
    (33, "冉"): ("rǎn", 3),
    (33, "绅"): ("shēn", 1),
    (34, "耨"): ("nòu", 4),
    (34, "箓"): ("lù", 4),
    (35, "芸"): ("yún", 2),
    (35, "蕡"): ("fén", 2),
    (35, "侃"): ("kǎn", 3),
    (36, "豕"): ("shǐ", 3),
    (36, "羵"): ("fén", 2),
    (36, "袂"): ("mèi", 4),
    (36, "说"): ("yuè", 4),    (37, "甑"): ("zèng", 4),
    (37, "诣"): ("yì", 4),
    (37, "暄"): ("xuān", 1),
    (38, "邃"): ("suì", 4),
    (38, "匏"): ("páo", 2),
    (38, "埙"): ("xūn", 1),
    (38, "馥"): ("fù", 4),
    (38, "萋"): ("qī", 1),
    (38, "骑"): ("jì", 4),
    (38, "岗"): ("gǎng", 3),
    (39, "豚"): ("tún", 2),
    (39, "唳"): ("lì", 4),
    (39, "筠"): ("yún", 2),
    (40, "踞"): ("jù", 4),
    (40, "漙"): ("tuán", 2),
    (40, "毂"): ("gǔ", 3),
    (40, "蓼"): ("liǎo", 3),
    (40, "铗"): ("jiá", 2),
    (40, "倏"): ("shū", 1),
    (41, "毡"): ("zhān", 1),
    (41, "鄏"): ("rǔ", 3),
    (41, "蟾"): ("chán", 2),
    (42, "辟"): ("bì", 4),
    (42, "般"): ("bān", 1),
    (42, "槛"): ("jiàn", 4),
    (44, "还"): ("huán", 2),
    (46, "朝"): ("zhāo", 1),
    (49, "槛"): ("jiàn", 4),
    (49, "朝"): ("zhāo", 1),
    (50, "骑"): ("jì", 4),
    (51, "兴"): ("xìng", 4),
    (52, "爻"): ("yáo", 2),
    (53, "虺"): ("huǐ", 3),
    (53, "蜃"): ("shèn", 4),
    (53, "难"): ("nàn", 4),
    (53, "洵"): ("xún", 2),
    (54, "藜"): ("lí", 2),
    (54, "蹴"): ("cù", 4),
    (54, "踘"): ("jū", 1),
    (52, "长"): ("cháng", 2),
    (52, "蛸"): ("xiāo", 1),
    (52, "兴"): ("xìng", 4),
    (53, "子"): ("zǐ", 3),
    (53, "甸"): ("diàn", 4),
    (54, "子"): ("zǐ", 3),
    (58, "欹"): ("qī", 1),
    (58, "亸"): ("duǒ", 3),
    (58, "搓"): ("cuō", 1),
    (59, "亸"): ("duǒ", 3),
    (59, "蔺"): ("lìn", 4),
    (59, "沼"): ("zhǎo", 3),
    (60, "阑"): ("lán", 2),
    (60, "叟"): ("sǒu", 3),
    (60, "蓑"): ("suō", 1),
    (55, "兕"): ("sì", 4),
    (55, "猱"): ("náo", 2),
    (55, "缫"): ("sāo", 1),
    (55, "澳"): ("ào", 4),
    (56, "餔"): ("bū", 1),
    (56, "椽"): ("chuán", 2),
    (56, "枳"): ("zhǐ", 3),
    (57, "殚"): ("dān", 1),
    (57, "鹓"): ("yuān", 1),
    (57, "羔"): ("gāo", 1),
    (43, "菅"): ("jiān", 1),
    (43, "镮"): ("huán", 2),
    (43, "灞"): ("bà", 4),
    (44, "悭"): ("qiān", 1),
    (44, "鹇"): ("xián", 2),
    (44, "髻"): ("jì", 4),
    (44, "鬟"): ("huán", 2),
    (44, "窈"): ("yǎo", 3),
    (44, "窕"): ("tiǎo", 3),
    (45, "濮"): ("pú", 2),
    (45, "骁"): ("xiāo", 1),
}


def _plain(py):
    import unicodedata
    out = []
    for ch in py:
        if ch == "ü":
            out.append("v")
            continue
        out.append(unicodedata.normalize("NFD", ch)[0])
    return "".join(out)


def phrases_of(lines, no=None):
    rows = []
    for line in lines:
        text = re.sub(r"[，。？！、；：“”‘’《》（）·]", "", line)
        py = lazy_pinyin(text, style=Style.TONE3, neutral_tone_with_five=False)
        row = []
        for ch, p in zip(text, py):
            tone = 0
            m = re.search(r"([1-5])$", p)
            if m:
                tone = int(m.group(1))
                tone = 0 if tone == 5 else tone
                p = p[:-1]
            fix = PYFIX.get((no, ch))
            if fix:
                p, tone = _plain(fix[0]), fix[1]
            row.append((ch, p, tone))
        for i, (ch, p, tone) in enumerate(row[:-1]):
            nxt = row[i + 1][2]
            if ch == "一" and tone == 1 and nxt == 4:
                row[i] = (ch, "yi", 2)
            elif ch == "不" and tone == 4 and nxt == 4:
                row[i] = (ch, "bu", 2)
        rows.append(row)
    return rows


HEAD = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="base.css">
<link rel="stylesheet" href="theme.css">
<style>
/* 对句层：一段里句长从三字到十一字，字号随行长收放 */
.dui{{text-align:center;margin:2px 0;line-height:2.15;letter-spacing:.06em}}
.dui.s{{font-size:clamp(21px,4.8vw,26px)}}
.dui.m{{font-size:clamp(17px,4vw,21px)}}
.dui.l{{font-size:clamp(15px,3.4vw,18px)}}
.dui.xl{{font-size:clamp(13.5px,3vw,16px)}}
@media(max-width:560px){{.page thead{{display:none}}.page table td:first-child{{white-space:normal}}}}
.dui .p{{color:#8a2f22}}
/* 自绘播放条 */
.audwrap{{display:flex;align-items:center;gap:14px;height:46px;padding:0 16px;border-radius:23px;
background:#f2f1ee;border:1px solid #e3ddd0}}
.audbtn{{flex:0 0 30px;width:30px;height:30px;border:0;border-radius:15px;background:#a6362c;
display:flex;align-items:center;justify-content:center;padding:0;cursor:pointer;-webkit-tap-highlight-color:transparent}}
.audbtn svg{{width:12px;height:12px;fill:#fdfaf4;display:block}}
.audbtn:active{{transform:scale(.94)}}
.audbar{{position:relative;flex:1 1 auto;height:4px;border-radius:2px;background:#ddd6c7;cursor:pointer}}
.audbar i{{position:absolute;left:0;top:0;bottom:0;width:0;border-radius:2px;background:#a6362c}}
.audbar::after{{content:"";position:absolute;left:0;right:0;top:-10px;bottom:-10px}}
.audtime{{flex:0 0 auto;font:13px/1 -apple-system,"PingFang SC",sans-serif;color:#6b6459;font-variant-numeric:tabular-nums}}
.audiorow audio{{display:none}}
</style>
</head>"""

TABS = """<div class="tabs">
  <button data-v="kid" class="on">儿童版</button>
  <button data-v="parent">家长版</button>
  <button data-v="both">对读</button>
  <button data-v="print" onclick="window.print()">打印</button>
</div>"""

JS = """<script>
(function(){
  var b=document.body;
  document.querySelectorAll('.tabs button').forEach(function(btn){
    btn.addEventListener('click',function(){
      var v=btn.dataset.v; if(v==='print') return;
      b.className='v-'+v;
      document.querySelectorAll('.tabs button').forEach(function(x){x.classList.remove('on')});
      btn.classList.add('on');
      window.scrollTo({top:0,behavior:'smooth'});
    });
  });
  var pad=function(n){return n<10?'0'+n:''+n};
  var mmss=function(t){if(!isFinite(t)||t<0)t=0;return Math.floor(t/60)+':'+pad(Math.floor(t%60))};
  document.querySelectorAll('.audiorow').forEach(function(row){
    var a=row.querySelector('audio'), btn=row.querySelector('.audbtn'),
        bar=row.querySelector('.audbar'), fill=row.querySelector('.audbar i'),
        time=row.querySelector('.audtime'), icon=btn.querySelector('svg');
    var PLAY='<path d="M2 1.2v9.6L10.4 6z"/>', PAUSE='<path d="M1.6 1.2h3.1v9.6H1.6zM7.3 1.2h3.1v9.6H7.3z"/>';
    var setIcon=function(p){icon.innerHTML=p};
    var refresh=function(){
      if(a.duration&&isFinite(a.duration)) time.textContent=mmss(a.currentTime)+' / '+mmss(a.duration);
      fill.style.width=(a.duration? (a.currentTime/a.duration*100):0)+'%';
    };
    btn.addEventListener('click',function(e){
      e.preventDefault();
      document.querySelectorAll('audio').forEach(function(x){if(x!==a){x.pause()}});
      if(a.paused){a.play().catch(function(){time.textContent='点播放'})}else{a.pause()}
    });
    a.addEventListener('play',function(){setIcon(PAUSE)});
    a.addEventListener('pause',function(){setIcon(PLAY)});
    a.addEventListener('ended',function(){setIcon(PLAY);a.currentTime=0;refresh()});
    a.addEventListener('timeupdate',refresh);
    a.addEventListener('loadedmetadata',function(){refresh()});
    bar.addEventListener('click',function(e){
      if(!a.duration) return;
      var r=bar.getBoundingClientRect();
      a.currentTime=(e.clientX-r.left)/r.width*a.duration; refresh();
    });
  });
})();
</script>"""


def mark_dui(line):
    """「对」字标红：念到它停半拍，眼睛先看见。"""
    return line.replace("对", '<span class="p">对</span>')


def dui_class(line):
    n = len(line)
    return "s" if n <= 10 else ("m" if n <= 14 else ("l" if n <= 20 else "xl"))


def lesson_page(d, svg):
    no = d["no"]
    tag_html = "".join(f'<span class="tag">{t}</span>' for t in d["tags"])
    rows = []
    for l in d["lines"]:
        for part in [x for x in re.split(r"(?<=；)", l) if x]:
            rows.append(part)
    poem = "".join(f'<div class="dui {dui_class(r)}">{mark_dui(r)}</div>' for r in rows)
    what = "\n".join(f"  <p>{p}</p>" for p in d["kid"]["what"])
    steps = "\n".join(f'    <li><b>{a}</b>{b}</li>' for a, b in d["kid"]["steps"])
    zis = "\n".join(
        f'    <div class="zibox"><span class="z">{c}</span><span class="s">{s}</span></div>'
        for c, s in d["kid"]["zi"])
    why = "\n".join(f"  <p>{p}</p>" for p in d["par"]["why"])
    struct = "\n".join(
        f'  <tr><td class="sj">{a}</td><td class="xj">{b}</td><td class="df">{c}</td></tr>' for a, b, c in d["par"]["struct"])
    yun = "\n".join(f"  <p>{p}</p>" for p in d["par"]["yun"])
    dian = "\n".join(
        f'    <div class="gloss"><b>{a}</b>　{b}</div>' for a, b in d["par"]["dian"])
    qs = "\n".join(f'  <li>{q}<span class="ans">要点：{a}</span></li>' for q, a in d["par"]["questions"])
    hero = ""
    _p = os.path.join(DOCS, "img", f"lesson{no:03d}.jpg")
    if os.path.exists(_p):
        hero = (f'<figure class="hero"><img src="img/lesson{no:03d}.jpg" alt="{d["title"]}" loading="lazy">'
                f'<figcaption>图 · {d["title"]}</figcaption></figure>\n')
    note = ""
    if d["par"].get("note"):
        note = f'  <h2>给家长的一句</h2>\n  <div class="gloss">{d["par"]["note"]}</div>'
    audio_block = ""
    if glob.glob(os.path.join(ROOT, "音频", f"第{no:03d}课-*-朗诵.mp3")):
        audio_block = """  <div class="audiorow"><div class="audlab">朗 诵 · 报题起头，上句一顿，下句一顿</div>
    <div class="audwrap">
      <button class="audbtn" type="button" aria-label="播放"><svg viewBox="0 0 12 12"><path d="M2 1.2v9.6L10.4 6z"/></svg></button>
      <div class="audbar"><i></i></div>
      <span class="audtime">--:--</span>
    </div>
    <audio preload="metadata"></audio></div>
"""

    return f"""{HEAD.format(title=f'第{no:03d}课 {d["title"]} · 儿童版／家长版 · 润泽说 道可道之声律启蒙',
                        desc=f'{d["title"]}，上平一东。拼音声调线谱、对仗拆解与韵部讲义。')}
<body class="v-kid"><div class="page">

<div class="top"><span>{BOOK}</span><span>第{cn_num(no)}课</span></div>
<h1 style="font-size:min(31px, calc(300px / {max(len(d["title"]),4)}));letter-spacing:.16em">{d["title"]}</h1>
<div class="byline">{d["side"]}{d["yun"]} · {d["seg"]}段　｜　清 · 车万育《声律启蒙》</div>
<div class="tags">{tag_html}</div>

{TABS}

<div class="wrap2">

<!-- ================= 儿童版 ================= -->
<section class="v-kid kid">
  <div class="kk">儿 童 版</div>
  <div class="poem">{poem}</div>
{hero}
  <div class="scorebox">
{svg}
  </div>
{audio_block}
  <h2>这一段在说什么</h2>
{what}
  <h2>现在做三件事</h2>
  <ul class="steps">
{steps}
  </ul>
  <h2>认三个字</h2>
  <div class="zirow">
{zis}
  </div>
</section>

<!-- ================= 家长版 ================= -->
<section class="v-parent par">
  <div class="pp">家 长 版 · 讲 义</div>
  <h2>为什么第{cn_num(no)}课是这一段</h2>
{why}
  <h2>对仗拆解</h2>
  <table>
    <thead><tr><th>上句</th><th>下句</th><th>对法</th></tr></thead>
    <tbody>
{struct}
    </tbody>
  </table>
  <h2>韵部与平仄</h2>
{yun}
  <h2>三个词</h2>
{dian}
  <h2>四问与答案要点</h2>
  <ol>
{qs}
  </ol>
{note}
</section>

</div>

<footer><span>{BOOK} · 第{no:03d}课</span><span>一韵三段 · 一段一课 · 儿童版与家长版对读</span></footer>
</div>
{JS}
</body></html>
"""


def embed(no):
    """把朗诵 mp3 内嵌进页面（base64），手机断网也能播。"""
    import base64, glob
    hits = glob.glob(os.path.join(ROOT, "音频", f"第{no:03d}课-*-朗诵.mp3"))
    page = os.path.join(DOCS, f"lesson{no:03d}.html")
    if not hits or not os.path.exists(page):
        return False
    b64 = base64.b64encode(open(hits[0], "rb").read()).decode()
    html = open(page, encoding="utf-8").read()
    if "data:audio/mpeg;base64" in html:
        return True
    html = html.replace('<audio preload="metadata"></audio>',
                        f'<audio preload="metadata" src="data:audio/mpeg;base64,{b64}"></audio>')
    open(page, "w", encoding="utf-8").write(html)
    return "data:audio/mpeg;base64" in open(page, encoding="utf-8").read()


def verify(no):
    page = os.path.join(DOCS, f"lesson{no:03d}.html")
    html = open(page, encoding="utf-8").read()
    return dict(hero="lesson{0:03d}.jpg".format(no) in html,
                audio="data:audio/mpeg;base64" in html,
                score='class="tonefig"' in html)


def build_lesson(d):
    phrases = phrases_of(clauses_of(d["lines"]), d["no"])
    svgpath = os.path.join(DOCS, "fig", f'线谱-{d["no"]:03d}.svg')
    build_score(d["title"], f'{d["no"]:03d}', phrases, svgpath, embed=True)
    s = open(svgpath, encoding="utf-8").read()
    s = re.sub(r"^<\?xml[^>]*\?>\s*", "", s).replace("<svg ", '<svg class="tonefig" ', 1)
    open(os.path.join(DOCS, f'lesson{d["no"]:03d}.html'), "w", encoding="utf-8").write(lesson_page(d, s))
    return svgpath



def apk_block():
    """安卓安装包下载块；包不存在则返回空串（重灌资产时会剥掉标记段）。"""
    import glob, hashlib
    files = sorted(glob.glob(os.path.join(DOCS, "dl", "daokedao-shenglv-v*.apk")))
    if not files:
        return ""
    f = files[-1]
    name = os.path.basename(f)
    size = os.path.getsize(f) / 1048576.0
    h = hashlib.sha256(open(f, "rb").read()).hexdigest()
    return f"""<!-- apk-dl:start -->
<div class="apkdl">
  <p class="t">安卓安装包（离线全卷 · 九十课随身）</p>
  <p class="f"><a href="dl/{name}">{name}</a> · {size:.1f} MB · 零权限、断网可读</p>
  <p class="s">SHA-256 {h}</p>
</div>
<!-- apk-dl:end -->
"""


def index_page(lessons):
    done = {d["no"]: d for d in lessons}
    vols = {}
    for o in OUTLINE:
        vols.setdefault(o["vol"], []).append(o)
    blocks = []
    for vol, items in vols.items():
        yuns = []
        for o in items:
            if o["yun"] not in yuns:
                yuns.append(o["yun"])
        rows = []
        for yun in yuns:
            segs = [o for o in items if o["yun"] == yun]
            cells = "".join(
                (f'<a class="seg done" href="lesson{o["no"]:03d}.html">{o["seg"]}<i>{o["no"]:03d}</i></a>'
                 if o["no"] in done else
                 f'<span class="seg todo">{o["seg"]}<i>{o["no"]:03d}</i></span>')
                for o in segs)
            rows.append(f'<div class="yunrow"><span class="yn">{yun}</span><span class="segs">{cells}</span></div>')
        blocks.append(f'  <div class="sec"><h2>{vol}（{len(yuns)} 韵 · {len(items)} 课）</h2>\n'
                      f'  <div class="yunlist">\n{chr(10).join(rows)}\n  </div></div>')
    total = len(OUTLINE)
    html = f"""{HEAD.format(title="润泽说 道可道之声律启蒙 · 蒙学读本",
                        desc="三十韵九十课：一段一课，拼音声调线谱、对仗拆解、韵部与平仄。")}
<body><div class="page">
<div class="top"><span>{BOOK}</span><span>三十韵 · 九十课</span></div>
<h1>声 律 启 蒙</h1>
<div class="sub">润 泽 说 · 道 可 道 · 蒙 学 读 本</div>

<style>
.yunlist{{margin:6px 0 26px}}
.yunrow{{display:flex;align-items:center;gap:10px;padding:5px 0;border-bottom:1px dotted #ddd6c7}}
.yn{{flex:0 0 4.6em;font-size:15px;letter-spacing:.08em;color:#4a4f57}}
.segs{{display:flex;gap:8px;flex-wrap:wrap}}
.seg{{display:flex;align-items:baseline;gap:5px;font-size:14px;padding:3px 10px;border-radius:2px}}
.seg i{{font-style:normal;font-size:11px;color:#a89e8c;letter-spacing:.04em}}
.seg.done{{background:#f4f1e6;color:#1f2328;border:1px solid #d8d2c4}}
.seg.todo{{color:#c0b8a8;border:1px dashed #e0d9c9}}
</style>

<div class="lead">
<p>《声律启蒙》不是诗选，是一部「教话怎么成双说」的书。清人车万育按平水韵三十韵编成，每韵三段，从一字对「云对雨」起，到七字、十一字对，一路把天文、地理、花木、鸟兽、器物、人事都对过去。</p>
<p>本卷一段一课，共九十课。每课三层：一张拼音声调线谱（五条横线是五度高低，红线是字调走向），读、念、写共用一条视线；儿童版只做「听见成双」；家长版拆对法、讲韵部平仄、点三个词、答四问。</p>
</div>

<div class="meta chips">
  <span class="chip-label">进度</span>
  <button class="chip on">已刊 {len(lessons)} / {total} 课</button>
</div>

{''.join(blocks)}

<h2>怎么用这一卷</h2>
<table>
  <tr><th>次序</th><th>做什么</th><th>要点</th></tr>
  <tr><td class="k">一</td><td>先听一遍</td><td>不看字，只听：上句落下，下句抬起。</td></tr>
  <tr><td class="k">二</td><td>照线谱念</td><td>手指点格，一字一顿，读到「对」停半拍。</td></tr>
  <tr><td class="k">三</td><td>接下半句</td><td>家长说上句，孩子接下句；接不上就翻回去看。</td></tr>
  <tr><td class="k">四</td><td>认出颜色与数</td><td>绿、红、白、黑；三尺、六钧、两岸、一园。先认看得见的。</td></tr>
</table>

{apk_block()}
<footer><span>{BOOK}</span><span>三十韵九十课 · 一韵三段，一段一课</span></footer>
</div>
</body></html>
"""
    open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8").write(html)


def plan_page(lessons):
    done = {d["no"] for d in lessons}
    rows = []
    for o in OUTLINE:
        st = "已刊" if o["no"] in done else "待刊"
        rows.append(f'<tr><td class="k">{o["no"]:03d}</td><td>{o["yun"]}</td><td>{o["seg"]}</td>'
                    f'<td>{o["vol"]}</td><td>{st}</td></tr>')
    html = f"""{HEAD.format(title="课次表 · 润泽说 道可道之声律启蒙", desc="三十韵九十课全卷课次表。")}
<body><div class="page">
<div class="top"><span>{BOOK}</span><span>课次表</span></div>
<h1>课 次 表</h1>
<div class="byline">三十韵 · 九十课 · 一段一课</div>
<table>
<thead><tr><th>课</th><th>韵</th><th>段</th><th>卷</th><th>状态</th></tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody>
</table>
<footer><span>{BOOK}</span><span><a href="index.html">回首页</a></span></footer>
</div>
</body></html>
"""
    open(os.path.join(DOCS, "课次表.html"), "w", encoding="utf-8").write(html)


def main():
    lessons = load_lessons()
    for d in lessons:
        o = next(x for x in OUTLINE if x["no"] == d["no"])
        d.setdefault("title", o["title"])
        d.setdefault("sec", o["sec"])
        d.setdefault("seg", o["seg"])
        d.setdefault("vol", o["vol"])
        d.setdefault("side", o["side"])
        d.setdefault("yun", o["yun"])
        build_lesson(d)
        embed(d["no"])
        print("ok", d["no"], d["title"], verify(d["no"]))
    index_page(lessons)
    plan_page(lessons)
    print("index:", len(lessons), "课 / 全卷", len(OUTLINE))


if __name__ == "__main__":
    main()
