# 劳动教育分支说明（KSUThesis 1.0.0 正式版 · labor-education）

> **当前版本：1.0.0（正式版）**。下文中用于历史对账的 `1.8`、`1.9`（含 1.9 各补丁与上一代分支）均为**测试版**记录；本分支自 1.0.0 起与主线同为正式版，版本号与打包名统一为 `1.0.0`。

本工程由 **KSUThesis 1.9（含 1.9 修复）**（喀什大学本科毕业论文 XeLaTeX 模板）分叉而来，
只为一件事服务：排**劳动教育课程结课论文**。劳动教育**没有官方模板**，
本分支只是按老师要求在毕业论文模板上改**一处字样**（封面大标题与页眉文字）；
版式、字号、页边距、页码分段、图表与参考文献规则、封面题目下划线、声明页
全部沿用 1.9 主线。

- 当前版本：**KSUThesis 1.0.0（正式版）**（`\ProvidesExplClass` 版本号为 `1.0.0`；历史自 1.9.0 测试版分叉）
- 分叉日期：2026-12-26
- 取代关系：上一代 `KSUThesis-1.8-labor-education`（2026-12-06）基于 1.8，
  **没有同步 1.8→1.9 的任何修复**（摘要空行、关键词缩进、英文摘要首段缩进、
  标题去伪粗、编号间距、目录缩进、`Key words`、**封面题目下划线 bug 修复**、
  `verify.py` 41→50 项、README 更新纪事 / `pack_source.py` 可打包）。本分支已全部带上。
- 编译环境：TeX Live 2026 + `latexmk -xelatex`（禁用 pdflatex）

## 一、与 1.9 主线的差异（完整清单）

| 文件 | 改动 |
|---|---|
| `ksu/ksu-preamble.sty` | 新增布尔变量 `\l__ksuthesis_style_course_paper_bool` 与样式键 `coursePaper`（默认 `true`） |
| `ksu/ksu-cover.sty` | `\KSUSetup` 末尾追加：`coursePaper` 为真时把封面大标题（`headline`）与页眉文字（`head`）覆盖为「劳动教育」/「劳 动 教 育」。**其余与 1.9 逐字节一致**（题目下划线、`xeCJKfntef` 加载、`\__ksuthesis_cover_title_underlined:n` 都是 1.9 主线自带） |
| `main.tex` | `style` 组写入 `coursePaper = true`；文件头注明分支与还原方法。**声明页与 1.9 一致照常附上**；封面题目下划线同 1.9 |
| `verify.py` | 仅 V3/V4 两处：摘要字数、致谢字数的「剔除页眉/页脚」由按文字（`本科毕业论文`）改为按**页内位置**（`y<75` / `y>780`）——因本分支页眉是「劳 动 教 育」。其余 50 项（含 V9 封面题目下划线）判据同 1.9 |
| `pack_source.py` | 允许顶层目录名 `KSUThesis-1.1.0-labor-education`；zip 名带 `-labor-education` 后缀；自排除正则兼容带后缀的旧包 |
| `README.md` | 顶部改为分支说明（一处差异、还原方法、题目下划线属官方要求）；`verify.py` 计数 50 项 |
| `AGENTS.md` | 顶部增加分支约定（AI 助手据此执行）；验收段同步 50 项与 9 项新增说明 |
| `LICENSE` | 第三节修改声明 ⑧ 同步 1.9 新文本、⑨ 劳动教育分支条目 |
| `BRANCH.md` | 本文件（新增） |

其余 `ksu/*.sty`（含 1.9 改过的 `ksu-abstracts.sty`、`ksu-matter.sty`、`ksu-cover.sty`
的题目下划线部分）、`ksuthesis.cls`、`latexmkrc`、`probe*.tex`、`chapters/`、`misc/`
与 1.9 主线逐字节一致。

### 1. 封面大标题与页眉（本分支唯一功能差异）

- 封面大标题：`本科毕业论文` → **`劳动教育`**。排版参数完全不变：宋体、加粗、
  38pt、字间距 0.12em、居中、位于华文新魏题目之上。
- 页眉：`本 科 毕 业 论 文` → **`劳 动 教 育`**。仍为华文行楷加粗五号，字间用
  **真实空格**（`\hspace{0.5em}`）而非字间距；页眉复合线、校徽、位置、页数均不受影响。
- 覆盖动作在 `\KSUSetup` 执行完键值之后，因此**与 `style/head`、`style/headline`
  的书写顺序无关**，不会被用户自己写的键值意外抵消。

### 2. 封面论文题目下划线（官方要求；1.9 修复的 bug，非分支特有）

- **官方依据**：官方 `附件6…docx` 封面题目 run 带 `<w:u w:val="single"/>`（Word 下划线）；
  官方《格式》PDF 第 1 页样张的题目「题目,华文新魏二号字,排不下可分两行,单倍行距。」
  两行都带单线。1.8 / 1.9 初版没有做 → 属 bug；1.9 主线已修（`xeCJKfntef` 的
  `\CJKunderline*`，带星号关闭「跳过标点」：题目换行时逐行带线，且「，」「——」
  等全角标点下方也连续不断线），本分支与主线相同、**始终带线**。
- 不受 `coursePaper` 影响：开关只换大标题/页眉文字，题目下划线仍在。
- `verify.py` 第 9 项新增（共 50 项）：`封面论文题目下划线连续（含标点不断开）`
  —— 双判据：暗像素占比 ≥ 0.50（实测有下划线 0.84 / 0.99，无下划线 0.34）**且**
  最长亮断口 ≤ 3.0pt（修标点跳过前：「，」22.0pt、「——」43.9pt → FAIL；修后 0.0pt）。

### 3. 声明页与 1.9 一致，照常附上

`main.tex` 中 `\MakeCover` 之后照常引入学校原件 `misc/1_originality.pdf`
（独创性声明 + 使用授权声明）。曾有一版分支把它注释掉，现已恢复；
`verify.py` 两项声明页检查为 PASS。

## 二、开关用法

```tex
\KSUSetup{
  style = {
    coursePaper = true,   % 默认：封面大标题/页眉文字 = 劳动教育（题目下划线始终有）
    % coursePaper = false, % 还原标准毕业论文题字/页眉 = 本科毕业论文（题目下划线仍有）
  },
}
```

## 三、验证结果（2026-12-26，本机 TeX Live 2026）

```
latexmk -interaction=nonstopmode main.tex   → 退出码 0，0 个 "!"，0 Overfull，11 页（含声明页）
python verify.py                            → 通过 36 项 / 不适用 14 项 / 失败 0 项（共 50 项）
```

- 骨架：cover=1 decl=2 abs_cn=3 abs_en=4 toc=5 body=6 ch1=7 ref=9 appendix=10 ack=11；
  与 1.9 主线骨架同页数、同结构；`封面论文题目下划线连续` PASS（0.99 / 断口 0.0pt）。
- 对 1.9 完整测试稿（摘要 381 字、关键词 4 个、致谢 70 字、10 条文献、表、图、附录）：
  **48 PASS / 2 N/A / 0 FAIL**（2 项 N/A = 证毕符号两项，测试稿未用定理环境）。
- 长题目 + 完整信息栏（郭立泰题目）：「以劳树德，以劳育人——一名数学师范生的 /
  劳动教育课程总结与思考」两行逐行带线（0.84 / 0.99），**标点断口 0.0pt / 0.0pt**
  （修 `\CJKunderline*` 前为 43.9pt / 0.0pt），0 个 `!`、0 Overfull，
  **36 PASS / 14 N/A / 0 FAIL**。
- 开关对照 `coursePaper = false`：大标题恢复「本科毕业论文」、页眉恢复
  「本 科 毕 业 论 文」，题目**仍带下划线**（官方要求），**36 PASS / 14 N/A / 0 FAIL**。
- 反向对照：拿未修下划线的旧 1.9 封面跑新 `verify.py` → V9 报 `FAIL`（占比 0.34）；
  拿「有下划线但跳过标点」的旧长题封面 → V9 报 `FAIL`（最长断口 43.9pt），
  证明两项判据均有效。

## 四、与上一代 `KSUThesis-1.8-labor-education` 包的逐项对账

对 1.8 分支包与 1.8 主线做了全量 `diff`，它实际改了 8 个文件（`BRANCH.md` 自称 5 个）。
处置如下：

| 1.8 分支包里的改动 | 本 1.9 分支的处置 |
|---|---|
| `ksu-preamble.sty` + `ksu-cover.sty`：`coursePaper` 键与封面/页眉覆盖 | **移植**（同一套机制，落在 1.9 对应位置） |
| `main.tex`：`coursePaper = true`、文件头分支注释 | **移植** |
| `main.tex`：声明页三行注释（不附声明页） | **不移植**：老师未要求去掉声明页，已按要求「加回来」，与 1.9 一致照常附上 |
| `README.md` / `AGENTS.md` 分支说明 | 重写为 1.9 / 50 项口径 |
| `BRANCH.md` | 重写为本文件 |
| `README.md` 末尾手写「更新纪事 → `- **1.8** 测试条目`」 | **不移植**：1.9 起 README 已有正式「更新纪事」 |
| `chapters/2_chapter2.tex` 被换成「功能测试章」 | **不移植**：测试残留（时间戳 10-01），保留 1.9 空白骨架 |
| `misc/ref.bib` 追加 `knuth1984` / `lamport1994` 测试条目 | **不移植**：同上 |
| `verify.py`、`pack_source.py` 与 1.8 主线相同 | 由 1.9 版取代；1.9 版 `pack_source.py` 已支持本分支打包 |

（封面题目下划线是 1.9 主线新修的 bug，1.8 分支包里同样没有；本分支随 1.9 带上。）

## 五、打包

本分支的 `pack_source.py` 已放开目录名断言（允许 `KSUThesis-1.1.0-labor-education`），
在工程根目录直接运行即可：

```
python pack_source.py   →  已生成 ksuthesis-1.1.0-labor-education-source.zip（38 个源文件）
```

zip 顶层目录为 `KSUThesis-1.1.0-labor-education/`，排除编译中间产物、`main.pdf`、
`font-missing-report.txt` 与商业字体 TTF；保留 `misc/1_originality.pdf`、`manual.pdf`、
`probe*.tex`。干净解压 → `latexmk` → `verify.py` 的回归结果：36 PASS / 14 N/A / 0 FAIL。

### 2026-12-26 同步补丁：参考文献升级 GB/T 7714—2025

与 1.9 主线同步：biblatex `style=gb7714-2025`、`gbalign=gb7714`、`doi=true`、`url=true`，根目录附带官方未改动的 `gb7714-2025.bbx/.cbx`（v1.1x，LPPL 1.3c），`misc/ref.bib`、`README.md`、`AGENTS.md`、`LICENSE` 同步。`coursePaper` 开关、封面/页眉字样、声明页规则不变。

### 2026-12-26 正式版发布（1.0.0）

本分支随主线同步发布为 **1.0.0 正式版**：`\ProvidesExplClass` 与类常量改为 `1.0.0`，目录名 `KSUThesis-1.1.0-labor-education`、zip 名 `ksuthesis-1.1.0-labor-education-source.zip`；参考文献执行 GB/T 7714—2025；随包 `manual.pdf` 更新为 1.0.0 正式版手册（含分支对照表与 50/53 项验收口径）。分支特有版式与验收判据不变。

## 版本同步说明（v1.1.0，2026-12-27）

本分支随合集同步定版为 **1.1.0**（版本常量、目录名 `KSUThesis-1.1.0-labor-education`、zip 名 `ksuthesis-1.1.0-labor-education-source.zip` 与 `manual.pdf` 同步更新）；本分支版式代码与 50 项验收口径较 1.0.0 未改动。页眉压字修复仅涉及社会调查/社会实践分支。

