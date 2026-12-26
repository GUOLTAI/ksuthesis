# 社会调查 / 社会实践分支说明（KSUThesis 1.0.0 正式版 · social-survey-practice）

> **当前版本：1.0.0（正式版）**。下文中用于历史对账的 `1.8`、`1.9`（含 1.9 各补丁与上一代分支）均为**测试版**记录；本分支自 1.0.0 起与主线同为正式版，版本号与打包名统一为 `1.0.0`。

## 0. 一句话定位与使用

本分支是 **KSUThesis 1.9 主线**（含 1.8 → 1.9 全部符合性修复）的**社会调查 / 社会实践课程论文分支**，
**版式以班主任下发的《社会调查/社会实践论文模板.docx》为准**，不以《喀什大学本科生毕业论文撰写格式（理科）》的
封面/页眉/页边距规定为准（两者在页眉、页边距、声明页、封面信息栏上确实不同）。

- **编译**：`latexmk -interaction=nonstopmode main.tex`（或 `xelatex → biber → xelatex → xelatex`），与 1.9 相同。
- **验收**：`python verify.py`，本分支共 **53 项**。
- **打包**：`python pack_source.py`，生成 `ksuthesis-1.0.0-social-survey-practice-source.zip`（顶层目录 `KSUThesis-1.0.0-social-survey-practice`）。

### 使用者只需要改 `main.tex` 的 `\KSUSetup{...}`

1. **封面大标题二选一**（`style/headline`）：
   - `headline = {社会调查}` → 封面显示 **`社会调查作业`**；
   - `headline = {社会实践}` → 封面显示 **`社会实践作业`**。
   - 模板在 `headline` 后固定接「作业」二字（Word 模板封面原文是占位写法「社会调查/社会实践作业」，
     按作业要求选其中一个词，**不是**把斜杠字符串原样印上去）。
   - **大标题与论文题目是两回事**：论文题目填在 `info/title`（华文新魏二号加粗、带连续下划线），
     不要写成「社会调查」或「社会实践」。
2. **封面 4 行信息栏**（`info` 组）：`school`（学院名称）、`majorClass`（专业班级）、
   `author`（学生姓名）、`supervisor`（**班主任**，封面第 4 行标签固定印作「班 主 任：」，不是指导教师）。
   本分支封面**没有**学号、指导教师、完成日期三行；值若为空想保留下划线，填 `{~}`。
3. **摘要与关键词**：`info/titleEn`、`info/keywords`、`info/keywordsEn`（英文摘要页标题用 `titleEn`），
   摘要正文在 `chapters/0_abstract.tex`。
4. **页眉两行**（默认按 Word 模板，一般不用改）：`style/head`（`学 士 学 位 论 文`）、`style/headEn`（`BACHELOR'S THESIS`）。

---

## 1. 依据文件与测量方法

- 源文件：班主任下发的 `社会调查/社会实践论文模板.docx`（解压检查 `word/document.xml`、`sectPr`、
  `header*.xml`、`footer*.xml` 及 `word/media/*`）。
- 用本机 Microsoft Word（COM `ExportAsFixedFormat`）把该 docx 导出为 PDF（11 页），再用
  `pdftotext -bbox`（词盒坐标，单位 PDF bp）和 300dpi `pdftoppm` 渲染做像素量测；
  封面、页眉中的校徽与「喀什大学」校名书法图片直接从 docx 的 `word/media/` 原样提取：
  - `images/ksu-logo-cover.png`：封面圆形校徽（Word 中 3.75cm 见方）；
  - `images/ksu-name.png`：封面「喀什大学」校名书法（白底 JPG 内容存为 PNG，宽 9.34cm）；
  - `images/ksu-logo-header.png`：页眉圆形校徽（Word 中约 0.923cm 见方）。
- 原 `images/kashi-logo-name.png`、`images/kashi-logo-header.jpg` 为 1.9 主线遗留文件，本分支不引用（保留不影响编译）。

---

## 2. 与 1.9 主线的差异（逐项）

### 2.1 封面（`ksu/ksu-cover.sty` 的 `\MakeCover` 整段重写）

用 TikZ `remember picture, overlay` 按纸张左上角绝对定位（坐标单位统一用 `bp`，与 PDF 坐标一致；
字号仍用 `pt`）：

| 元素 | Word 模板实测（bp） | 本分支实现 |
|---|---|---|
| 封面圆形校徽 | x≈244.56..349.92、y≈125.5..230.9（3.75cm 见方） | `width=106.20bp`，置于 `(244.24bp, -125.20bp)`，画在校名图上层 |
| 「喀什大学」校名书法 | 墨迹 x≈167.28..423.60、y≈234.96..313.44 | `images/ksu-name.png`，`width=264.90bp`，置于 `(164.70bp, -218.22bp)`（底层，白底与原 Word 叠放顺序一致） |
| 封面大标题 | 「社会调查/社会实践作业」宋体加粗 38pt，墨迹 y≈325.68..362.16 | `\fontsize{38pt}{45.6pt}\bfseries\songti` + `headline` + 「作业」，居中于 `x=297.66bp`、基线 `y=357.78bp`（x 居中与字号按 Word） |
| 论文题目 | 华文新魏 22pt **加粗**（run 带 `<w:b/>`）、单倍行距（行距约 30.24bp），排不下分两行，**逐行下划线** | `\parbox[t]{442.24bp}` 居中，`\linespread{1}\fontsize{22bp}{30.24bp}\selectfont\bfseries` 切华文新魏族 + `\CJKunderline*[thickness=1.0bp,depth=3.68bp]{...}`：星号保证标点（，——等）处**不断开**，线粗 1.0bp 对齐 Word 实测，两行基线间距 30.24bp |
| 信息栏 4 行 | 学院名称 / 专业班级 / 学生姓名 / 班 主 任；宋体 15pt 常规（标签不加粗）；整块左起 x=136.58bp，值 x=219.05bp；下划线 x=211.68..481.68bp（宽 270bp）、线粗约 0.72bp；行基线间距约 29.16bp | 4 行固定绘制，标签 `学院名称：` / `专业班级：` / `学生姓名：` / `班\hspace{7.5pt}主\hspace{7.5pt}任：`（值均从 `x=219.05bp` 起），4 条 `\draw[line width=0.72bp]` 横线端点与 Word 一致；第 4 行标签后接 `info/supervisor` |
| 页眉 / 页脚 / 声明页 | 封面无页眉、无页码；**封面后直接进入摘要，无「独创性声明 / 使用授权声明」页** | `\thispagestyle{empty}`；`main.tex` 中 `misc/1_originality.pdf` 的引入**默认注释掉**（原件仍保留在包内，取消 3 行注释即可恢复） |

### 2.2 页眉与页脚（`ksu/ksu-pagestyle.sty` 重写）

Word 模板第 2 页起（摘要、Abstract、目录、正文、参考文献、附录、致谢）每页都有双行页眉：

- 校徽：`x=76.96bp`、高 26.16bp（≈0.923cm），与版心左沿（约 76.5bp）对齐；
- 第 1 行 `学 士 学 位 论 文`：华文行楷、五号（10.5pt）、加粗（`\xingkai\bfseries`），字间 0.5em 空格，基线 `y=52.04bp`、左起 `x=105bp`；
- 第 2 行 `BACHELOR'S THESIS`：Times New Roman、小五（9pt）、加粗（`\rmfamily\bfseries`），左起 `x=104.9bp`、基线 `y=69.0bp`；
- 复合线（thinThickSmallGap）：粗线 `y=71.76..74.64bp`（2.88bp）+ 间隙 + 细线 `y=75.60..76.08bp`（0.48bp），横向 `x=75.12..520.08bp`（比版心左右各略宽约 1.4bp，与 Word 实测一致）；
- 实现上用 TikZ overlay 绝对定位 + `\headrulewidth=0pt`（避免 fancyhdr 自画单线叠上去），校徽、文字、复合线位置不再随盒高漂移；
- 页脚页码：`\rmfamily\fontsize{9pt}{10pt}`（Times New Roman 9pt = Word `w:sz=18` 半磅）居中。

### 2.3 页面几何（`ksu/ksu-classload.sty`）

- docx 第 0、1、2 节 `pgMar` 一致：**上 2.5 / 下 2.5 / 左 2.7 / 右 2.7 cm**（header 1.5cm、footer 1.6cm），
  正文版心宽约 `21 - 5.4 = 15.6cm`（约 442.2bp）。
- 本分支 `geometry` 改为 `top=2.5cm, bottom=2.5cm, left=2.7cm, right=2.7cm`，页眉框仍用绝对定位，
  `headheight`/`headsep` 只需保证正文区从 2.5cm 开始（不被页眉内容挤压或触发 fancyhdr 警告）。
- docx 末节（附录/致谢之后的空节）`pgMar` 为 2.54/3.175 属 Word 残留默认节，正文各页实测均按 2.7cm 左右边距，本分支全文统一 2.7cm。

### 2.4 页码分段与目录（`ksu-abstracts.sty`、`ksu-matter.sty`、`ksu-back.sty`）

| 部分 | Word 模板实测 | 1.9 主线 | 本分支 |
|---|---|---|---|
| 封面 | 无页码 | 无页码 | 无页码（一致） |
| 中文摘要起（frontmatter） | 大写罗马 `I`、`II`（Times 9pt） | 全角罗马 `Ⅰ`、`Ⅱ` | 半角大写罗马 `I`、`II`（去掉 `\ksuthesis@fullwidthroman` 页脚替换） |
| 目录页 | 有页眉，页脚印 `III`（续编） | 无页脚页码（`gobble`） | 正常阿拉伯/罗马续编 `\thepage`（去掉 `\pagenumbering{gobble}`），与 Word 一致印 `III` |
| 正文起 | 从 `1` 重新起算 | 从 `1` 重新起算 | 一致（阿拉伯数字） |
| 目录中摘要 / Abstract 页码 | 半角 `I`、`II` | 全角 `Ⅰ`、`Ⅱ` | 半角 `I`、`II`（`\ksuthesis@tocpage` 恒等映射，不再转全角） |
| 目录条目层级缩进 | 一级 0、二级约 21bp、三级约 42bp | 0 / 10.5 / 21pt | **0 / 21pt / 42pt**（`\titlecontents` 的 `[...]` 参数） |
| 前言章标题 | 目录与正文均作「引　言」 | 「前　言」 | `chapters/1_intro.tex` 用 `\MakeIntroduction[引\qquad 言]` 输出「引　言」（无编号、居中、黑体小三） |

### 2.5 与 1.9 保持一致（未改）的部分

- 1.8 → 1.9 的全部修复：摘要/Abstract 标题后空一行（28.2bp）、中英文关键词行首行缩进 2 字符、
  英文摘要首段缩进、各级编号标题去伪粗（常规黑体）、编号与标题间距（一级连排、二级 3.6pt、三四级 3.0pt、局部消 xeCJK 中西文间距）、
  英文关键词标签 `Key words:`；
- 正文宋体小四（12pt）、1.25 倍行距（19.5pt）、首行缩进 2 字符；
- 一级标题黑体小三左对齐 `1.`、二级黑体四号 `1.1`、三级黑体小四 `1.1.1`（段前段后按 1.9）；
- 图表全局连续编号、三线表、题注小五宋体居中、表注图注格式；公式按章编号；
- 参考文献小四 18 磅行距、`\upcite` 上标引用、GB/T 7714—2025 顺序编码制样式（biblatex `gb7714-2025`/biber）；
- 附录字母编号并与正文连续编页码；致谢格式。

---

## 3. `verify.py` 的分支适配（共 53 项 = 1.9 的 50 项改判据 + 新增 3 项）

**新增 3 项（分支特征）**
1. `页眉文字为「学 士 学 位 论 文 + BACHELOR'S THESIS」（Word 调查模板）`：检查正文页页眉区文本含「学士学位论文」（去空格）与 `BACHELOR`。
2. `封面大标题为「社会调查作业」或「社会实践作业」`：检查封面页文本含二者之一。
3. `封面信息栏 4 行（学院/专业班级/姓名/班主任，无学号等）`：封面含 4 个标签，且不含 `学　　号`、`指导教师`、`完成日期` 标签。

**修改判据的原有项**
- 四边页边距：目标改为 **左 2.7 / 右 2.7 / 上 2.5 / 下 2.5 cm**（探针实测）。
- 页码系列：
  - `摘要首页页码 = I（半角大写罗马）`；
  - `摘要第 2 页页码 = II`（若摘要跨 2 页）；
  - `目录页有页码（续罗马数字 III 等）`（替换原「目录页无页码」）；
  - `正文重新从 1 起`（保留）；
  - 封面无页码、声明页两项在无声明页时记 `N/A`（声明页存在时才检查，与 Word 一致）。
- `目录前置部分页码为半角罗马数字 I/II`（替换原「全角罗马 Ⅰ/Ⅱ」判据）。
- 关键词行缩进检查：左沿基准从 `85.04bp`（左 3.0cm）改为按本分支左 2.7cm 的实际版心左沿量（约 76.54bp）+ 2 字符（22–26.5bp）。
- 摘要字数 / 致谢字数统计剔除页眉页脚：改用**按纵向位置剔除**（页眉 `y<78bp`、页脚 `y>770bp`），
  不再按「本科毕业论文」字符串匹配——否则本分支页眉「学士学位论文」会被误计入字数。
- 封面下划线检查 `封面论文题目下划线连续（含标点不断开）` 保留双判据（占比 ≥0.50 且断口 ≤3.0bp）。

---

## 4. 实测验收结果

| 场景 | 编译 | `verify.py`（53 项） |
|---|---|---|
| 分支骨架（`main.tex` 默认 `headline=社会调查`） | 0 个 `!`、0 Overfull、10 页（cover=1 abs_cn=2 abs_en=3 toc=4 body=5，无声明页） | **37 PASS / 16 N/A / 0 FAIL**（N/A 为未填摘要/关键词、未附声明页、未用定理等骨架状态项） |
| 完整测试稿（长题目两行含「，——」、`headline=社会实践`、4 行信息栏真实值、摘要 381 字、关键词 4 个、致谢、10 条文献、表、图、附录） | 0 个 `!`、0 Overfull | **49 PASS / 4 N/A / 0 FAIL**（4 项 N/A = 无声明页 2 项 + 未用定理环境证毕 2 项）；边距实测 2.700/2.700/2.500/2.500 cm；关键词行缩进 23.7pt |
| 封面两行下划线 300dpi 像素扫描 | — | 两行各自**单段连续**（断口 0.0pt），行距 30.24bp（与 Word 一致） |
| zip 干净解压 → `latexmk` → `verify.py` | 0 个 `!` | **37 PASS / 16 N/A / 0 FAIL** |

---

## 5. 已知差异与说明（非缺陷，列出备查）

1. **封面大标题字宽略差几 bp**：Word 的「社会调查/社会实践作业」是 10 字（含斜杠），本分支选定后是 6 字
   （如「社会调查作业」），宽度自然比 10 字短，但字号（38pt）、加粗、纵向位置一致；若学校要求严格等宽拉伸，可改 `headline` 自行加空格。
2. **章标题页顶起始位置**：与 1.9 主线相同，LaTeX 章标题墨迹顶比 Word 略低约 10bp（ctex `beforeskip` + 行盒机制），
   本分支未为此改 `beforeskip`（以免破坏 1.9 标题段前段后 0.5 行的验收模型）。
3. **目录是否收摘要/Abstract**：Word 目录列了摘要与 Abstract；本分支沿用 `main.tex` 的 `add_abstract_to_toc` 等开关
   （默认按 1.9 配置），页码已改为与页脚一致的半角 `I / II`。
4. **`misc/1_originality.pdf` 与主线图片**：为保持源码包结构完整仍随包携带；`misc/1_originality.pdf` 默认不被引用，
   若老师临时要求附声明页，把 `main.tex` 中该段 3 行取消注释即可。

### 2026-12-26 同步补丁：参考文献升级 GB/T 7714—2025

与 1.9 主线同步：biblatex `style=gb7714-2025`、`gbalign=gb7714`、`doi=true`、`url=true`，根目录附带官方未改动的 `gb7714-2025.bbx/.cbx`（v1.1x，LPPL 1.3c），`misc/ref.bib`、`README.md`、`AGENTS.md`、`LICENSE` 同步。本分支封面、页眉、边距、页码与声明页规则不变。

### 2026-12-26 正式版发布（1.0.0）

本分支随主线同步发布为 **1.0.0 正式版**：`\ProvidesExplClass` 与类常量改为 `1.0.0`，目录名 `KSUThesis-1.0.0-social-survey-practice`、zip 名 `ksuthesis-1.0.0-social-survey-practice-source.zip`；参考文献执行 GB/T 7714—2025；随包 `manual.pdf` 更新为 1.0.0 正式版手册（含分支对照表与 50/53 项验收口径）。分支特有版式与验收判据不变。
