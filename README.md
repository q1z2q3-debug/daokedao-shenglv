# 润泽说 道可道之声律启蒙

蒙学读本第十四部（蒙学线第五部）：清·车万育《声律启蒙》三十韵，一段一课，共九十课。

- 在线阅读：https://q1z2q3-debug.github.io/daokedao-shenglv/
- 课次表：https://q1z2q3-debug.github.io/daokedao-shenglv/课次表.html

## 体例

每课一层：拼音声调线谱（五条横线为五度高低，红线为字调走向）＋儿童版（这一段在说什么／做三件事／认三个字）＋家长版（为什么这一段／对仗拆解／韵部与平仄／三个词／四问）。

## 结构

- `scripts/outline.py`　全卷三十韵九十课课次骨架
- `scripts/data_*.py`　课页内容源（唯一内容源）
- `scripts/build_shenglv.py`　装配器，产出 `docs/lessonNNN.html`、`docs/index.html`、`docs/课次表.html`、`docs/fig/线谱-NNN.svg`
- `docs/`　Pages 站点（main 分支 /docs）

## 构建

```
python3 scripts/build_shenglv.py
```

## 底本与许可

底本：清·车万育《声律启蒙》，按平水韵三十韵分卷，参校通行本。正文 CC BY-NC-SA 4.0，`scripts/` 走 MIT。
