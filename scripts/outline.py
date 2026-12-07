# -*- coding: utf-8 -*-
"""《润泽说 道可道之声律启蒙》全卷课次表。

底本：清·车万育《声律启蒙》，按平水韵分三十韵，每韵三段，一段一课。
上卷十五韵（上平声）九十课之半，下卷十五韵（下平声）另半，全卷九十课。
课号连续：一东上中下＝001–003，二冬＝004–006，……十五咸＝088–090。
"""

UPPER = ["一东", "二冬", "三江", "四支", "五微", "六鱼", "七虞", "八齐", "九佳", "十灰",
         "十一真", "十二文", "十三元", "十四寒", "十五删"]
LOWER = ["一先", "二萧", "三肴", "四豪", "五歌", "六麻", "七阳", "八庚", "九青", "十蒸",
         "十一尤", "十二侵", "十三覃", "十四盐", "十五咸"]

SEGS = ["上", "中", "下"]


def build_outline():
    out = []
    no = 0
    for side, names, vol in (("上平", UPPER, "上卷·上平声"), ("下平", LOWER, "下卷·下平声")):
        for i, yun in enumerate(names, 1):
            for seg in SEGS:
                no += 1
                out.append(dict(no=no, yun=yun, side=side, seg=seg, vol=vol,
                                title=f"{yun} · {seg}", sec=f"{vol} · {yun}"))
    return out


OUTLINE = build_outline()
