# AGENTS.md — 给 AI 编程助手（Agent）的工作约定

本文件供具备本地文件读写与命令执行能力的 AI 助手阅读。
你的任务是：在**不破坏格式**的前提下，帮使用者把内容填充进本模板，并完成编译与交付。

> **本工程是 KSUThesis 1.0.0（正式版）的社会调查 / 社会实践分支**
> （`KSUThesis-1.1.0-social-survey-practice`，版式以班主任下发的
> 《社会调查/社会实践论文模板.docx》为准）：
> - 封面大标题由 `main.tex` 的 `style = { headline = {社会调查} }` 决定，
>   模板固定在其后接「作业」二字（即「社会调查作业」/「社会实践作业」）。
>   按作业要求改 `headline` 即可，**不要**在 `ksu/` 里改字符串；
> - 页眉两行固定为「学 士 学 位 论 文」/「BACHELOR'S THESIS」（可用
>   `style/head`、`style/headEn` 覆盖），与 1.9 毕业论文的页眉不同，**不要**
>   改回「本科毕业论文」；
> - 页面是 2.5/2.5/2.7/2.7 cm，页脚 Times 9pt：摘要 I、Abstract II、目录 III、
>   正文 1 起；目录里摘要/Abstract 页码是半角罗马 I/II（不是全角 Ⅰ/Ⅱ）；
> - **没有声明页**（`main.tex` 里默认注释掉 `misc/1_originality.pdf` 的引入）；
>   若使用者要求附上，取消那三行注释即可，不要另造声明页；
> - 封面信息栏只有 4 行：学院名称 / 专业班级 / 学生姓名 / 班 主 任
>   （`info/school`、`majorClass`、`author`、`supervisor`）；
> - 其余约定与 1.0.0 主线一致（`verify.py` 共 **54 项**）。详见 `BRANCH.md`。

## 1. 项目结构与可改/禁改边界

- **只允许修改**：
  - `main.tex` 中的 `\KSUSetup{...}`（封面与基本信息）；
  - `chapters/` 下的正文文件；
  - `misc/` 下的 `ref.bib`、`4_appendix.tex`、`5_acknowledgements.tex`。
- **禁止修改**：
  - `ksu/` 目录下的所有 `.sty`（样式模块）；
  - `ksuthesis.cls`；
  - `latexmkrc`、`probe.tex`、`probe-heading.tex`、`probe-longtable.tex`、`verify.py`。
- 关于字体：本模板**不含字体文件**（学校指定的华文新魏 / 华文行楷是 SinoType
  商业字体，不得随包分发），由类文件自动调用使用者本机已安装的字体：
  ① 工程目录里的 `STXINWEI.TTF` / `STXINGKA.TTF`（使用者自备）→
  ② 本机已安装的同名字体 → ③ 都没有则**报错中止编译**并生成
  `font-missing-report.txt`。**不要**去网上下载这两个商业字体、也不要用开源
  字体替代；遇到该报错时，把报告交给使用者按 `font-missing-report.txt` 报告第四节的四条路径解决。
- 新增章节时：复制 `chapters/` 下现有文件改名，并在 `main.tex` 的 `\mainmatter` 之后同步添加 `\input`。
- **本模板只服务喀什大学本科毕业论文。** `type` 只有三个取值：
  `bachelor`（中文理科，默认）、`bachelor_translation`（外文翻译）、
  `bachelor_english`（全英文）。上游的研究生分支已整体删除，
  **不要**把 `type` 改成 `master` / `doctor`，也不要试图补回研究生封面或题名页。
- **跨页长表（`longtable`）已由模板类文件加载**，直接按手册 6.3.3 写即可，
  **不要**再加 `\usepackage{longtable}`。表注 `\tablenote{...}` 写在 `\end{longtable}` 之后。
- 代码块同理：`listings` 已由类文件加载，不需要在导言区 `\usepackage{listings}`。

## 2. 编译环境与命令

- 必须使用 **XeLaTeX**，禁止使用 pdflatex。
- 推荐编译：`latexmk`
- 手动编译顺序：`xelatex -> biber -> xelatex -> xelatex`
- 每完成一批修改就编译一次，确认无 `!` 报错再继续。
- 若环境缺少 `xelatex`、`biber` 或 xeCJK、biblatex-gb7714-2015（含 gb7714-2025 样式）等宏包，
  先指导使用者安装完整 TeX Live，再继续。

## 3. 写作硬规则

- 封面信息在 `main.tex` 的 `info` 中填写：
  - 某项想“留空但保留下划线”，必须写 `{~}`，**不能填空字符串**；
  - 值中含逗号时，必须用花括号把整个值包起来。
- 前言使用 `\MakeIntroduction`，**不要**直接写 `\chapter{引言}`（会被错误编号为第 1 章）。
- 正文引用一律用 `\upcite{key}`（上标 [n]），**不要用行内 `\cite`**。
- 公式、图、表一律用 `\label` + `\eqref`/`\ref` 交叉引用，**不要手写编号**（如“式(1-1)”）。
- 表格用三线表：`\toprule` / `\midrule` / `\bottomrule`，不要自行画线或改线宽；
  表注用 `\tablenote{...}`，图注用 `\figurenote{...}`。
- 图表为**全局连续编号**（图 1、图 2……），不要按章编号。
- 定理环境使用模板提供的 `them`/`lem`/`prop`/`cor`/`defn`/`exmp`/`rem`，
  证明用 `proof` 环境。
- 目录由 `\MakeTOC` 自动生成，不要手动编辑目录。
- 参考文献执行 **GB/T 7714—2025（顺序编码制）**，biblatex 样式为 `gb7714-2025`（宏包名仍是
  `biblatex-gb7714-2015`）。工程根目录附带的 `gb7714-2025.bbx` / `gb7714-2025.cbx`
  （官方 v1.1x，2026-06-10）**不得删除或改回 2015**，也不要在导言区另行 `\usepackage{biblatex}`。
  `style` 组之外的 biblatex 选项请保持默认：尤其 `doi=true`、`url=true` 不可改成 `false`
  （否则 biber 丢弃字段，网络文献 `[J/OL]` 会错成 `[J]` 并丢失 URL）。
  西文作者姓在 `.bib` 中按 `Einstein, Albert` 正常首字母大写录入即可（模板 `gbnamefmt=lowercase`
  保持输入大小写，符合 2025 规则；不要全大写）。预印本平台写 `eprinttype`（如 `arXiv`），
  网络文献填 `url`，网页/预印本填 `urldate`。正式论文文献仍放 `misc/ref.bib` 并用 `\upcite` 引用。

## 4. 验收

- 编译完成后运行：`python verify.py`（共 54 项）
- 以结果中**没有 `FAIL`** 为格式达标；`N/A` 表示该功能未使用，不算失败。
  - 运行依赖：脚本只用 Python 3 标准库，但会调用 TeX Live 自带的 `xelatex`、
    `pdfinfo`、`pdftotext`、`pdftoppm`。请确认 TeX Live 的 `bin` 目录已加入 PATH；
    若提示「pdfinfo 不可用」或找不到工具，先配置 PATH 再重跑，不要当作格式 FAIL 处理。
- 若使用者正在测试模板功能（空文献、空图表），出现 `N/A` 属正常，不必强行补全。
- 1.1.0 起再增第 54 项「续页首行不压页眉且页眉位置符合 Word」（非章首页纯文字续页首行 bbox 顶 79–82bp 且页眉细线底 75.2–76.6bp；禁止靠上移页眉躲正文，应靠 `\topskip` 保证首行位置）。
- 本分支在主线 50 项之外新增 3 项：页眉文字为「学 士 学 位 论 文 +
  BACHELOR’S THESIS」、封面大标题为「社会调查/社会实践 + 作业」、封面信息栏
  4 行（无学号/指导教师/完成日期）；并改写了边距（2.7/2.7/2.5/2.5）、页码
  （I/II/III + 目录有页码）、目录页码字形（半角）、关键词缩进基准（按 2.7cm 左沿）等判据。
- 原 1.9 测试版新增的 9 项（1.0.0 正式版沿用）：8 项是《格式》里的**数量/位置**约束（关键词 3–5 个、摘要 200–700 汉字（建议约 400 字）、
  致谢 ≤1000 字、参考文献 ≥10 条与 18 磅行距、关键词行首行缩进 2 字符、
  摘要标题后空一行）；第 9 项是**封面论文题目带下划线且含标点连续**（官方封面
  `<w:u single/>`，1.8/1.9 测试版初版漏做，1.9 测试版修复；用 `\CJKunderline*` 关闭标点跳过，
  最长断口 ≤3.0pt）。正式论文必须让它们为 `PASS`；骨架测试态是 `N/A`。
  正文若在 `main.tex` 里改 `keywords` / `keywordsEn`，请保持 3–5 个、用分号隔开。
- 「跨页长表可用」一项由脚本**自己编译 `probe-longtable.tex`**（80 行长表）来判定，
  不由你负责；若它报 FAIL，是模板类文件的问题，不要在 `main.tex` 里加 `\usepackage{longtable}` 绕过。
- 「标题间距」四项是按模型判定的（正文行距 + 配置的 skip + 字号偏移，容差 ±1.5pt）；
  其中**一级标题只量段后** —— `\chapter` 必然另起一页，段前本就不可量测，输出里的
  「段前 —（章另起一页，无上一行）」是正常结果，不要试图去「补上」。
- 两项字体检查是**按页限定**的：封面页查华文新魏、正文页查华文行楷。
  若报 `FAIL`，先看工程根目录有没有 `font-missing-report.txt`——
  那是本机缺学校指定字体（**不是模板的问题**），按报告第四节处理。

## 5. 交付物

- 交付编译产物 `main.pdf`；
- 同时交付**可编译源码集**（`.zip`）：包含 `.tex`、`.cls`、`.sty`、`.bib`、
  图片、`latexmkrc`、`LICENSE` 等全部源文件；
- **排除**：中间产物（`aux`、`log`、`out`、`toc`、`bcf`、`blg`、`bbl`、
  `xdv`、`fls`、`fdb_latexmk`、`synctex`、`main.pdf` 等）、
  **商业字体 `STXINWEI.TTF` / `STXINGKA.TTF`**（不得随包分发）、
  以及缺字体时生成的 `font-missing-report.txt`。
- 直接运行 `python pack_source.py` 即可一键按上述规则打包。

## 6. 提示

- 正式论文的参考文献应放在 `misc/ref.bib` 中，一般建议不少于 10 条；
  若使用者只是测试模板功能，可临时留空，不必强行凑数。
- 使用者提供的文字素材若为 `.docx`，请提示其优先改用 `.txt` 或 `.md`，
  以减少格式转换损失。
