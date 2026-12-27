# Changelog

本项目的版本号自 `1.0.0` 起采用 [Semantic Versioning](https://semver.org/lang/zh-CN/) 三段式 `X.Y.Z`；此前的 `1.1`–`1.9` 及其分支、补丁均追溯标注为测试版。完整逐条变更亦见 `README.md` 更新纪事与各版本 Release 说明。

## [Unreleased]

## [1.1.0] - 2026-12-27

### Fixed
- 修复「社会调查/社会实践」分支**非章首页（纯文字跨页续页）首行被页眉复合线压住**：overlay 页眉细线底在 76.08bp（2.68cm），原 `\topskip=12pt` 使续页首行 bbox 顶仅 72.51bp，与 71.76–76.08bp 的页眉线重叠。按 Word 基准修正：页眉坐标保持不动，将 `\topskip` 调至 20pt，使续页首行墨迹带落在 80.88–91.68bp（与 Word 模板纯文字续页实测逐像素一致）。

### Added
- 社会调查/社会实践分支新增 `probe-firstline.tex` 与 `verify.py` 第 54 项检查「续页首行不压页眉且页眉位置符合 Word」（验收项由 53 项增至 **54 项**），同时拦截「续页首行重叠」与「靠上移页眉躲重叠」两类回归。

### Changed
- 三个分支版本号由 `1.0.0` 同步升为 `1.1.0`（目录名、zip 名、README/LICENSE 与类常量一致）；社会调查分支目录改为 `branches/KSUThesis-1.1.0-social-survey-practice`，劳动教育分支目录改为 `branches/KSUThesis-1.1.0-labor-education`。
- `manual.pdf` 同步重编为 1.1.0 版（社会调查验收口径 54 项、补充页眉压字修复说明）。本科理科主线与劳动教育分支版式代码不变。

## [1.0.0] - 2026-12-26

首个公开正式版（[Release](https://github.com/GUOLTAI/ksuthesis/releases/tag/v1.0.0)）。

### Added
- 随包附带官方未改动的 `gb7714-2025.bbx` / `gb7714-2025.cbx`（`biblatex-gb7714-2015` v1.1x，LPPL 1.3c），保证跨机器 GB/T 7714—2025 著录一致。
- 48 页 `manual.pdf` 正式版使用手册（含 12 页《喀什大学本科生毕业论文撰写格式（理科）》原件），补充 GB/T 7714—2025 `.bib` 写法、50/53 项验收口径与三个分支对照表。
- 劳动教育、社会调查/社会实践两个课程论文分支独立源码包，与本科理科主线同步定版 `1.0.0`。

### Changed
- 版本号统一为 `1.0.0`（`\ProvidesExplClass`、类版本常量、目录名、zip 名、README/LICENSE 与手册封面一致）；历史 `1.1`–`1.9` 全部追溯标注为测试版。
- 参考文献著录标准由 GB/T 7714—2015 正式切换为 **GB/T 7714—2025**（顺序编码制）：`style=gb7714-2025`、`gbnamefmt=lowercase`、`doi=true, url=true`，正文仍用 `\upcite` 上标引用。
- `pack_source.py` 改为按完整三段版本号断言与命名，并排除 `verify-report.json`；补全 BIThesis `v3.8.12`（2026-05-28）上游精确溯源链接。

### Fixed
- 包含 `1.9` 测试版全部《格式》符合性修复：封面题目连续下划线、摘要/Abstract 标题后空一行、关键词行与英文摘要首段缩进、编号标题去伪粗与间距、目录缩进与连排、`Key words:` 标签等。
- 探针文件注释改为「请勿删除」，避免误删导致页边距/行距/缩进三项验收静默变为 N/A；补充 `verify.py` 对 Poppler / `xelatex` 外部命令的依赖说明；消除 Python 3.13 `SyntaxWarning`。

[Unreleased]: https://github.com/GUOLTAI/ksuthesis/compare/v1.1.0...HEAD
[1.1.0]: https://github.com/GUOLTAI/ksuthesis/releases/tag/v1.1.0
[1.0.0]: https://github.com/GUOLTAI/ksuthesis/releases/tag/v1.0.0
