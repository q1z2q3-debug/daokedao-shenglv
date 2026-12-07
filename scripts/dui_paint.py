# -*- coding: utf-8 -*-
"""声律启蒙「对图」：Pillow 分层作画。

一图三段：每段左右两格，左画上句、右画下句，中间一条朱线——「对」是这张图的骨。
纸张底、双细框、淡墨勾线、薄彩、朱印、题款，与宋诗全卷同一路数（浅色水墨）。
"""
import os, sys, random, math
from PIL import Image, ImageDraw, ImageFont

W, H = 1328, 1776
FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    "/usr/share/fonts/truetype/arphic/uming.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
]
INK = (46, 44, 40)
INK2 = (92, 86, 76)
RED = (150, 52, 42)
PAPER = (247, 243, 232)
WASH = {
    "blue": (176, 196, 206), "green": (176, 196, 172), "gold": (214, 192, 146),
    "rose": (214, 172, 166), "grey": (198, 194, 184), "moon": (240, 234, 210),
}


def font(size):
    for p in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()


def paper():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img, "RGBA")
    random.seed(11)
    for _ in range(2600):
        x, y = random.randint(0, W), random.randint(0, H)
        ln = random.randint(4, 26)
        d.line([(x, y), (x + ln, y + random.randint(-1, 1))],
               fill=(210, 202, 184, random.randint(6, 16)))
    for _ in range(60):
        x, y = random.randint(0, W), random.randint(0, H)
        r = random.randint(20, 90)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(206, 196, 176, 5))
    return img, d


def frame(d):
    for off, wd in ((36, 2), (46, 1)):
        d.rectangle([off, off, W - off, H - off], outline=INK2 + (110,), width=wd)


def P(box, u, v):
    x0, y0, x1, y1 = box
    return (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v)


def line(d, box, pts, col=INK, w=2, a=210):
    d.line([P(box, u, v) for u, v in pts], fill=col + (a,), width=w, joint="curve")


def poly(d, box, pts, fill=None, outline=None, w=2, a=200):
    q = [P(box, u, v) for u, v in pts]
    if fill:
        d.polygon(q, fill=fill + (a,))
    if outline:
        d.line(q + [q[0]], fill=outline + (a,), width=w, joint="curve")


def ellipse(d, box, cx, cy, rx, ry, fill=None, outline=None, w=2, a=200):
    x, y = P(box, cx, cy)
    x0, y0, x1, y1 = box
    rx = rx * (x1 - x0); ry = ry * (y1 - y0)
    bb = [x - rx, y - ry, x + rx, y + ry]
    if fill:
        d.ellipse(bb, fill=fill + (a,))
    if outline:
        d.ellipse(bb, outline=outline + (a,), width=w)


def jitter(pts, amp=0.006, seed=1):
    random.seed(seed)
    return [(u + random.uniform(-amp, amp), v + random.uniform(-amp, amp)) for u, v in pts]


# ---------------- 小景 ----------------

def cloud(d, box, seed=1):
    for i, (cx, cy, rx, ry) in enumerate([(0.34, 0.34, 0.20, 0.10), (0.50, 0.30, 0.24, 0.12),
                                         (0.66, 0.36, 0.18, 0.09)]):
        ellipse(d, box, cx, cy, rx, ry, fill=WASH["grey"], outline=INK2, w=2, a=120)


def rain(d, box, seed=7):
    cloud(d, box, seed)
    random.seed(seed)
    for _ in range(26):
        u = random.uniform(0.18, 0.82)
        v = random.uniform(0.46, 0.86)
        line(d, box, jitter([(u, v), (u - 0.03, v + 0.10)], 0.003, seed + _), col=INK2, w=1, a=150)


def goose(d, box, x, y, s=1.0):
    """一行大雁：人字两笔。"""
    line(d, box, [(x - 0.06 * s, y), (x, y + 0.035 * s)], col=INK, w=2)
    line(d, box, [(x, y + 0.035 * s), (x + 0.06 * s, y)], col=INK, w=2)


def swallow(d, box, x, y, s=1.0):
    line(d, box, [(x - 0.07 * s, y - 0.02 * s), (x, y + 0.02 * s), (x + 0.07 * s, y - 0.02 * s)], col=INK, w=2)
    line(d, box, [(x, y + 0.02 * s), (x - 0.02 * s, y + 0.06 * s)], col=INK, w=1)
    line(d, box, [(x, y + 0.02 * s), (x + 0.03 * s, y + 0.06 * s)], col=INK, w=1)


def birds_far(d, box, kind="goose", n=5, y=0.3):
    for i in range(n):
        x = 0.18 + i * 0.14
        (goose if kind == "goose" else swallow)(d, box, x, y + 0.05 * math.sin(i), 0.8)


def figure(d, box, u, v, s=1.0, hair=INK, robe=WASH["blue"], staff=False, hat=True):
    """小人：头、发、帽、袍、袖、杖；s=1 时身高约占面板高的三成。"""
    hh = 0.055 * s          # 头半径
    sh = hh * 3.2           # 肩到脚
    ellipse(d, box, u, v, hh * 0.95, hh * 1.12, fill=(246, 240, 224), outline=INK, w=2, a=235)
    # 发与帽
    x, y = P(box, u, v)
    rx = hh * 1.35 * (box[2] - box[0]); ry = hh * 1.55 * (box[3] - box[1])
    d.arc([x - rx, y - ry, x + rx, y + ry * 0.35], 185, 355, fill=hair + (235,), width=6)
    if hair[0] > 200:
        d.arc([x - rx, y - ry, x + rx, y + ry * 0.35], 185, 355, fill=(150, 146, 136, 190), width=2)
    if hat:
        poly(d, box, [(u - hh * 1.7, v - hh * 0.55), (u, v - hh * 2.1), (u + hh * 1.7, v - hh * 0.55)],
             fill=INK2, outline=INK, w=1, a=150)
    # 袍：肩宽脚窄
    poly(d, box, [(u - hh * 1.6, v + sh), (u - hh * 1.0, v + hh * 0.9),
                  (u + hh * 1.0, v + hh * 0.9), (u + hh * 1.6, v + sh)],
         fill=robe, outline=INK, w=2, a=185)
    # 袖
    line(d, box, [(u - hh * 1.5, v + hh * 1.6), (u - hh * 2.2, v + hh * 2.6)], col=INK, w=3, a=200)
    line(d, box, [(u + hh * 1.5, v + hh * 1.6), (u + hh * 2.2, v + hh * 2.4)], col=INK, w=3, a=200)
    if staff:
        line(d, box, [(u + hh * 2.6, v + sh), (u + hh * 2.2, v - hh * 2.4)], col=(120, 96, 66), w=3, a=225)


def sword(d, box):
    line(d, box, [(0.28, 0.74), (0.70, 0.30)], col=INK, w=4)
    line(d, box, [(0.24, 0.78), (0.32, 0.70)], col=INK, w=3)
    line(d, box, [(0.22, 0.66), (0.28, 0.80)], col=INK, w=2)


def bow(d, box):
    d.arc([P(box, 0.34, 0.30)[0], P(box, 0.34, 0.30)[1], P(box, 0.76, 0.86)[0], P(box, 0.76, 0.86)[1]],
          270, 90, fill=INK + (225,), width=5)
    line(d, box, [(0.55, 0.30), (0.55, 0.86)], col=INK2, w=1, a=180)
    line(d, box, [(0.34, 0.30), (0.34, 0.86)], col=INK, w=3)


def pagoda(d, box):
    """塔：四层檐，檐下有线脚，塔身一竖。"""
    for i in range(4):
        y = 0.24 + i * 0.145
        line(d, box, [(0.44, y + 0.02), (0.44, y + 0.12)], col=INK, w=2, a=200)
        line(d, box, [(0.56, y + 0.02), (0.56, y + 0.12)], col=INK, w=2, a=200)
        poly(d, box, [(0.32, y + 0.10), (0.40, y), (0.60, y), (0.68, y + 0.10)],
             fill=(224, 214, 190), outline=INK, w=2, a=190)
    line(d, box, [(0.40, 0.80), (0.40, 0.89)], col=INK, w=2, a=200)
    line(d, box, [(0.60, 0.80), (0.60, 0.89)], col=INK, w=2, a=200)
    line(d, box, [(0.33, 0.90), (0.67, 0.90)], col=INK, w=3, a=210)


def palace(d, box):
    poly(d, box, [(0.20, 0.56), (0.34, 0.40), (0.66, 0.40), (0.80, 0.56)],
         fill=WASH["gold"], outline=INK, w=2, a=120)
    for x in (0.26, 0.38, 0.50, 0.62, 0.74):
        line(d, box, [(x, 0.58), (x, 0.86)], col=INK, w=2, a=200)
    line(d, box, [(0.20, 0.86), (0.80, 0.86)], col=INK, w=3)


def teeth(d, box):
    """齿皓：笑开的口里一排牙，白得发亮。"""
    # 口形（上唇与下唇围出的弧）
    d.arc([P(box, 0.22, 0.40)[0], P(box, 0.22, 0.40)[1], P(box, 0.78, 0.82)[0], P(box, 0.78, 0.82)[1]],
          200, 340, fill=(178, 118, 108, 190), width=9)
    poly(d, box, [(0.26, 0.52), (0.74, 0.52), (0.68, 0.68), (0.32, 0.68)],
         fill=(250, 247, 238), outline=(168, 162, 150), w=1, a=230)
    # 六颗牙
    for k in range(6):
        x0 = 0.28 + k * 0.074
        d.rounded_rectangle([P(box, x0, 0.53)[0], P(box, x0, 0.53)[1],
                             P(box, x0 + 0.062, 0.665)[0], P(box, x0 + 0.062, 0.665)[1]],
                            radius=5, fill=(255, 253, 246, 240), outline=(176, 170, 158, 200), width=1)
    # 下唇：牙下面一道弧，嘴才闭上
    d.arc([P(box, 0.30, 0.40)[0], P(box, 0.30, 0.40)[1], P(box, 0.70, 0.86)[0], P(box, 0.70, 0.86)[1]],
          30, 150, fill=(186, 124, 112, 180), width=8)


def lips(d, box):
    """唇红：上下两片，中间一道缝。"""
    poly(d, box, [(0.24, 0.50), (0.36, 0.42), (0.50, 0.46), (0.64, 0.42), (0.76, 0.50),
                  (0.50, 0.55)], fill=(196, 96, 92), outline=(140, 66, 62), w=2, a=200)
    poly(d, box, [(0.24, 0.50), (0.50, 0.55), (0.76, 0.50), (0.64, 0.60),
                  (0.50, 0.63), (0.36, 0.60)], fill=(206, 116, 110), outline=(140, 66, 62), w=2, a=190)
    line(d, box, [(0.25, 0.51), (0.75, 0.51)], col=(120, 56, 52), w=2, a=210)


def profile(d, box, facing="right", hair=INK, brow=INK, seed=1):
    """侧脸：额、鼻、唇、颌一笔，发一撇。"""
    s = 1 if facing == "right" else -1
    u0 = 0.5
    pts = [(u0 - 0.10 * s, 0.72), (u0 - 0.09 * s, 0.50), (u0 - 0.06 * s, 0.38),
           (u0 + 0.01 * s, 0.34), (u0 + 0.07 * s, 0.40), (u0 + 0.10 * s, 0.46),
           (u0 + 0.07 * s, 0.50), (u0 + 0.10 * s, 0.55), (u0 + 0.06 * s, 0.60),
           (u0 + 0.02 * s, 0.66), (u0 - 0.02 * s, 0.72)]
    line(d, box, pts, col=INK, w=2, a=225)
    # 眉
    line(d, box, [(u0 + 0.02 * s, 0.44), (u0 + 0.07 * s, 0.42)], col=brow, w=2, a=230)
    # 发：覆盖上半
    poly(d, box, [(u0 - 0.12 * s, 0.38), (u0 - 0.02 * s, 0.28), (u0 + 0.06 * s, 0.36),
                  (u0 - 0.02 * s, 0.42), (u0 - 0.08 * s, 0.46)],
         fill=hair, outline=hair, w=2, a=120)


def alley(d, box):
    """窄巷：两堵墙向里收，巷底一条亮路。"""
    poly(d, box, [(0.08, 0.88), (0.34, 0.34), (0.44, 0.34), (0.38, 0.88)],
         fill=(196, 188, 168), outline=INK2, w=2, a=165)
    poly(d, box, [(0.92, 0.88), (0.66, 0.34), (0.56, 0.34), (0.62, 0.88)],
         fill=(208, 200, 182), outline=INK2, w=2, a=140)
    # 巷口一盏小灯，巷才有「陋」里的日子气
    ellipse(d, box, 0.50, 0.40, 0.012, 0.016, fill=(240, 206, 130), outline=None, a=200)
    poly(d, box, [(0.38, 0.88), (0.44, 0.34), (0.56, 0.34), (0.62, 0.88)],
         fill=(236, 230, 212), outline=None, w=1, a=120)


def road_end(d, box):
    """路尽头：一条路收到地平线的一点，人站在将尽处。"""
    line(d, box, [(0.20, 0.90), (0.48, 0.46)], col=INK2, w=2, a=170)
    line(d, box, [(0.80, 0.90), (0.52, 0.46)], col=INK2, w=2, a=170)
    line(d, box, [(0.26, 0.78), (0.74, 0.78)], col=(180, 172, 152), w=1, a=70)
    line(d, box, [(0.04, 0.46), (0.96, 0.46)], col=INK, w=2, a=190)
    figure(d, box, 0.46, 0.70, 0.85, robe=WASH["grey"], staff=True)


def waves(d, box):
    random.seed(3)
    for i in range(7):
        y = 0.34 + i * 0.075
        pts = [(0.12 + k * 0.11, y + 0.02 * math.sin(k + i)) for k in range(8)]
        line(d, box, pts, col=(96, 128, 116), w=2, a=150)
    poly(d, box, [(0.10, 0.90), (0.90, 0.90)], fill=WASH["green"], outline=None, w=1, a=60)


def petals(d, box):
    line(d, box, [(0.10, 0.34), (0.40, 0.42), (0.72, 0.30), (0.90, 0.36)], col=(112, 80, 62), w=3, a=205)
    for (u, v) in ((0.40, 0.42), (0.56, 0.36), (0.72, 0.30)):
        line(d, box, [(u, v), (u + 0.02, v - 0.10)], col=(112, 80, 62), w=2, a=200)
        for k in range(4):
            ang = k * 90 + 20
            ellipse(d, box, u + 0.012 * math.cos(math.radians(ang)), v - 0.10 + 0.012 * math.sin(math.radians(ang)),
                    0.010, 0.006, fill=(206, 116, 110), a=180)
    random.seed(9)
    for i in range(24):
        u, v = random.uniform(0.14, 0.88), random.uniform(0.44, 0.90)
        r = random.uniform(0.005, 0.011)
        d.ellipse([P(box, u, v)[0] - r * (box[2] - box[0]), P(box, u, v)[1] - r * (box[3] - box[1]) * 1.6,
                   P(box, u, v)[0] + r * (box[2] - box[0]), P(box, u, v)[1] + r * (box[3] - box[1]) * 1.6],
                  fill=(202, 112, 106, random.randint(110, 185)))


def crescent(d, box):
    """一弯新月：外弧一道、内弧一道，之间填月色。"""
    cx, cy, R, r = 0.50, 0.44, 0.26, 0.20
    pts_o = [(cx + R * math.cos(math.radians(t)), cy + R * math.sin(math.radians(t)))
             for t in range(120, 241, 6)]
    pts_i = [(cx + 0.03 + r * math.cos(math.radians(t)), cy + r * math.sin(math.radians(t)))
             for t in range(240, 119, -6)]
    x0, y0, x1, y1 = box
    q = [P(box, u, v) for u, v in pts_o + pts_i]
    d.polygon(q, fill=(242, 236, 210, 225))
    d.line(q + [q[0]], fill=(170, 162, 132, 120), width=1)


def rainbow(d, box):
    cols = [(206, 140, 130), (214, 180, 130), (176, 196, 160), (150, 176, 196)]
    for i, c in enumerate(cols):
        r = 0.42 - i * 0.035
        d.arc([P(box, 0.5 - r, 0.62 - r)[0], P(box, 0.5 - r, 0.62 - r)[1],
               P(box, 0.5 + r, 0.62 + r)[0], P(box, 0.5 + r, 0.62 + r)[1]],
              200, 340, fill=c + (130,), width=9)


def boatman(d, box):
    # 水
    for i in range(4):
        line(d, box, [(0.10, 0.74 + i * 0.03), (0.90, 0.74 + i * 0.03)], col=(120, 150, 160), w=1, a=90)
    poly(d, box, [(0.28, 0.72), (0.74, 0.72), (0.68, 0.80), (0.34, 0.80)],
         fill=(104, 82, 60), outline=INK, w=2, a=200)
    line(d, box, [(0.34, 0.70), (0.36, 0.46)], col=INK, w=2)
    figure(d, box, 0.40, 0.56, 0.75, robe=WASH["grey"])
    line(d, box, [(0.47, 0.60), (0.20, 0.78)], col=INK2, w=2, a=220)


def traveler(d, box):
    line(d, box, [(0.10, 0.86), (0.90, 0.86)], col=INK2, w=2, a=170)
    line(d, box, [(0.20, 0.86), (0.20, 0.80)], col=(110, 96, 70), w=3, a=200)
    line(d, box, [(0.64, 0.86), (0.64, 0.80)], col=(110, 96, 70), w=3, a=200)
    figure(d, box, 0.44, 0.56, 1.15, robe=WASH["grey"], staff=True)


# ---------------- 图版 ----------------

BANDS = {
    1: [
        ("云对雨", "雨对风", None, None),
    ]
}


def panel(d, box, draw_fn, label):
    x0, y0, x1, y1 = box
    d.rectangle([x0, y0, x1, y1], fill=(249, 246, 236, 255))
    # 天光：上淡下暖，薄薄一层
    for k in range(40):
        yy = y0 + (y1 - y0) * k / 40
        a = int(10 * (1 - k / 40))
        d.line([(x0, yy), (x1, yy)], fill=(186, 200, 206, a))
    d.rectangle([x0, y1 - int((y1 - y0) * 0.22), x1, y1], fill=(226, 220, 200, 40))
    d.line([(x0 + 8, y1 - int((y1 - y0) * 0.22)), (x1 - 8, y1 - int((y1 - y0) * 0.22))],
           fill=(170, 160, 138, 60), width=1)
    d.rectangle([x0, y0, x1, y1], outline=(150, 144, 128, 80), width=1)
    hills(d, box)
    draw_fn(d, box)
    f = font(24)
    tw = d.textlength(label, font=f)
    d.text((x0 + (x1 - x0 - tw) / 2, y1 + 10), label, font=f, fill=INK2 + (230,))


def hills(d, box):
    """远山两道，极淡：给画面一个地平，也给「对」一个共同的天。"""
    for k, (base, amp, a) in enumerate([(0.80, 0.06, 34), (0.84, 0.04, 26)]):
        pts = [(0.0, 0.90)]
        for i in range(13):
            u = i / 12
            pts.append((u, base - amp * math.sin(u * 3.1 + k * 1.7) - 0.01 * k))
        pts.append((1.0, 0.90))
        poly(d, box, pts, fill=(172, 178, 164), outline=None, w=1, a=a)


def seal(d, x, y, s, txt="声律"):
    d.rectangle([x, y, x + s, y + s], fill=RED + (235,))
    f = font(int(s * 0.42))
    tw = d.textlength(txt[:1], font=f)
    d.text((x + s * 0.5 - tw / 2, y + s * 0.12), txt[:1], font=f, fill=(250, 244, 230, 240))
    if len(txt) > 1:
        d.text((x + s * 0.5 - tw / 2, y + s * 0.52), txt[1], font=f, fill=(250, 244, 230, 240))


def draw_band(d, y, left_fn, left_label, right_fn, right_label, h=380):
    xm = W // 2
    box_l = (120, y, xm - 24, y + h - 60)
    box_r = (xm + 24, y, W - 120, y + h - 60)
    panel(d, box_l, left_fn, left_label)
    panel(d, box_r, right_fn, right_label)
    # 中线：朱点一串，像对仗的中缝
    for k in range(int((h - 40) // 26)):
        d.ellipse([xm - 2, y + 20 + k * 26, xm + 2, y + 24 + k * 26], fill=RED + (110,))
    d.ellipse([xm - 7, y + h / 2 - 7, xm + 7, y + h / 2 + 7], fill=RED + (170,))


def build(no, title, yun, seg, bands, out):
    img, d = paper()
    frame(d)
    # 题头
    f1, f2, f3 = font(52), font(26), font(24)
    d.text((90, 96), title, font=f1, fill=INK + (240,))
    d.text((92, 168), f"{yun} · {seg}段　清 · 车万育《声律启蒙》", font=f2, fill=INK2 + (235,))
    d.text((W - 210, 104), f"{no:03d}", font=font(64), fill=(170, 160, 140, 200))
    seal(d, W - 150, 196, 66, "對")
    y = 300
    for (lf, ll, rf, rl) in bands:
        draw_band(d, y, lf, ll, rf, rl)
        y += 400
    # 题款
    d.line([(120, 1596), (W - 120, 1596)], fill=(190, 182, 162, 160), width=1)
    d.text((120, 1616), "润泽说 道可道之声律启蒙", font=f2, fill=INK2 + (235,))
    d.text((120, 1652), "一韵三段，一段一课；左为上句，右为下句，中缝即「对」。", font=f3, fill=(140, 132, 116, 220))
    cn = "〇一二三四五六七八九"
    lab = "".join(cn[int(c)] for c in f"{no:03d}")
    d.text((W - 260, 1652), f"第{lab}课", font=f3, fill=INK2 + (220,))
    img.save(out)


def lessons():
    return {
        1: ("一东 · 上", "上平一东", "上", [
            (lambda d, b: cloud(d, b, 1), "云",
             lambda d, b: rain(d, b, 7), "雨"),
            (lambda d, b: (cloud(d, b, 5), birds_far(d, b, "goose", 5, 0.24)), "来鸿",
             lambda d, b: (cloud(d, b, 6), birds_far(d, b, "swallow", 5, 0.30)), "去燕"),
            (traveler, "途次早行之客",
             boatman, "溪边晚钓之翁"),
        ]),
        2: ("一东 · 中", "上平一东", "中", [
            (lambda d, b: figure(d, b, 0.34, 0.46, 1.15, hair=(238, 236, 226), robe=WASH["grey"]),
             "白叟",
             lambda d, b: figure(d, b, 0.50, 0.56, 0.75, hair=INK, robe=WASH["gold"]),
             "黄童"),
            (alley, "颜巷陋", road_end, "阮途穷"),
            (pagoda, "梁帝讲经同泰寺", palace, "汉皇置酒未央宫"),
        ]),
        3: ("一东 · 下", "上平一东", "下", [
            (teeth, "齿皓",
             lips, "唇红"),
            (waves, "半溪流水绿", petals, "千树落花红"),
            (crescent, "额下现一弯新月", rainbow, "胸中吐万丈长虹"),
        ]),
    }


def main():
    outdir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "配图")
    os.makedirs(outdir, exist_ok=True)
    for no, (title, yun, seg, bands) in lessons().items():
        out = os.path.join(outdir, f"lesson{no:03d}.png")
        build(no, title, yun, seg, bands, out)
        print("paint", no, out)


if __name__ == "__main__":
    main()
