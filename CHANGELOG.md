# Changelog

本项目的版本号自 `1.0.0` 起采用 [Semantic Versioning](https://semver.org/lang/zh-CN/) 三段式 `X.Y.Z`；此前的 `1.1`–`1.9` 及其分支、补丁均追溯标注为测试版。完整逐条变更亦见 `README.md` 更新纪事与各版本 Release 说明。

## [Unreleased]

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

[Unreleased]: https://github.com/GUOLTAI/ksuthesis/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/GUOLTAI/ksuthesis/releases/tag/v1.0.0
