# -*- coding: utf-8 -*-
r"""
一键打包 ksuthesis 工程的【可编译源码】zip。

用途：
  AI 辅助编译完成后，按 main.tex 里 \AICompileInstructions 的约定，
  同时交付 main.pdf 与本脚本产出的源码 zip。

特点：
  · 仅依赖 Python 标准库（zipfile），无需安装第三方包；
  · 自动排除编译中间产物（aux/log/out/toc/bcf/blg/bbl/xdv/fls/
    fdb_latexmk/synctex 等）与编译产物 main.pdf；
  · 保留声明页 misc/1_originality.pdf（它是源文件，不是编译产物）；
  · zip 内以工程目录名作为顶层文件夹，解压即可 latexmk 编译；
  · 打包前做【版本一致性断言】：顶层目录名 / README「当前版本」/ LICENSE
    「当前版本」/ README 更新纪事 四处必须与 \ProvidesExplClass 的版本号一致，
    任一处不符即拒绝打包（1.7 曾出现包名 1.7、LICENSE 却写 1.6 的脱节）。

用法：
  python pack_source.py            # 在工程根目录运行，生成 ksuthesis-<版本>-source.zip
                                   # （劳动教育分支带后缀：ksuthesis-<版本>-labor-education-source.zip）
"""
import io
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))

# 编译中间产物 / 可由工程重新生成的文件：一律不打包
EXCLUDE_EXT = {
    ".aux", ".log", ".out", ".toc", ".bcf", ".blg", ".bbl", ".xdv",
    ".fls", ".fdb_latexmk", ".synctex", ".gz", ".fdb",
}


def _read(rel):
    return io.open(os.path.join(ROOT, rel), encoding="utf-8").read()


def _cls_version():
    r"""从 \ProvidesExplClass{ksuthesis}{日期}{版本号}{说明} 取第 3 个参数。"""
    m = re.search(r'\\ProvidesExplClass\s*\{ksuthesis\}\s*\{[^}]*\}\s*\{([^}]*)\}',
                  _read(os.path.join("ksu", "ksu-preamble.sty")))
    return m.group(1).strip() if m else ""


def _const_version():
    r"""取类文件里给代码用的版本常量（\c__ksuthesis_version_tl）。

    这个常量是字体缺失报告（font-missing-report.txt）打印的版本号来源。
    1.8 之前它是手写在 ksu-fonts.sty 里的字面量，改版本时必然漏改
    —— 实测 1.8 包内报告仍印「KSUThesis 1.7」。故这里一并断言。
    """
    m = re.search(r'\\c__ksuthesis_version_tl\s*\{([^}]*)\}',
                  _read(os.path.join("ksu", "ksu-preamble.sty")))
    return m.group(1).strip() if m else ""


VER = _cls_version()                       # 形如 1.0.0
VER_XY = VER  # 1.0.0 起统一使用完整三段版本号（目录名/zip 名/README 均用 1.0.0）

if not VER_XY:
    sys.exit("找不到 \\ProvidesExplClass 的版本号：ksu/ksu-preamble.sty 是否完整？")

_problems = []
_const = _const_version()
if _const != VER:
    _problems.append(f"类文件内两处版本号不一致：\\ProvidesExplClass={VER}，"
                     f"\\c__ksuthesis_version_tl={_const or '（缺失）'}")
# 【劳动教育分支｜1.0.0-labor-education】顶层目录名多带 -labor-education 后缀，
# zip 名同样带后缀，避免与主线 1.0.0 的 ksuthesis-1.0.0-source.zip 混淆。
_BRANCH_SUFFIX = "-labor-education"
_DIR_OK = ("KSUThesis-" + VER_XY, "KSUThesis-" + VER_XY + _BRANCH_SUFFIX)
if os.path.basename(ROOT) not in _DIR_OK:
    _problems.append(f"顶层目录名「{os.path.basename(ROOT)}」不在允许范围"
                     f"（{' / '.join(_DIR_OK)}）里（改完目录名再打包）")
if f"当前版本：{VER_XY}" not in _read("README.md"):
    _problems.append("README.md 的「当前版本」与类文件版本不一致")
if f"当前版本：{VER_XY}" not in _read("LICENSE"):
    _problems.append("LICENSE 的「当前版本」与类文件版本不一致")
if not re.search(r"-\s*\*\*" + re.escape(VER_XY) + r"\*\*", _read("README.md")):
    _problems.append("README.md 的「更新纪事」缺少本版条目")
if _problems:
    sys.exit("版本一致性检查未通过：\n  - " + "\n  - ".join(_problems))

OUT_NAME = f"ksuthesis-{VER_XY}{_BRANCH_SUFFIX}-source.zip"
OUT = os.path.join(ROOT, OUT_NAME)
# 明确不打包的文件名（编译产物、探针产物、临时图）
EXCLUDE_NAME = {
    "main.pdf", "probe.pdf", "probe-heading.pdf", "probe-longtable.pdf",
    "cover-only.pdf", "cover-1.png",
    ".probe-heading.hash", ".probe-longtable.hash",
    "main.synctex.gz", "probe-heading.synctex.gz",
    # 学校指定字体（华文新魏 / 华文行楷）是 SinoType 商业字体，
    # 【不得随包分发】——模板改为自动调用使用者本机已安装的字体。
    # 使用者自己把 TTF 放进工程目录是可以的，但一键打包时一律排除。
    "STXINWEI.TTF", "STXINGKA.TTF",
    # 模板在缺字体时生成的报告，不是源文件
    "font-missing-report.txt", "verify-report.json",
    OUT_NAME,
}
# 整目录排除
EXCLUDE_DIR = {"__pycache__", "_buildtest", "_pkg", ".git", "node_modules"}


def wanted(relpath: str) -> bool:
    parts = relpath.replace("\\", "/").split("/")
    for p in parts:
        if p in EXCLUDE_DIR:
            return False
    name = os.path.basename(relpath)
    ext = os.path.splitext(name)[1].lower()
    if name in EXCLUDE_NAME:
        return False
    # 本脚本产出的 zip（含旧版本尾号）一律自排除，避免打上一次的包进去。
    if re.fullmatch(r"ksuthesis-[\d.]+(?:-labor-education)?-source\.zip", name):
        return False
    # biblatex 生成的 main.run.xml：按【完整文件名后缀】精确排除，
    # 不能把 ".xml" 写进 EXCLUDE_EXT —— 那会连带排除合法的 .xml 源文件。
    if name.endswith(".run.xml"):
        return False
    if ext in EXCLUDE_EXT:
        return False
    # pdftoppm 调试检查图 pg-*.png，不是源文件
    if name.startswith("pg-") and ext == ".png":
        return False
    return True


def main() -> None:
    top = os.path.basename(ROOT)
    n = 0
    if os.path.exists(OUT):
        os.remove(OUT)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for dirpath, _dirnames, filenames in os.walk(ROOT):
            for fn in filenames:
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, ROOT)
                if not wanted(rel):
                    continue
                z.write(full, os.path.join(top, rel))
                n += 1
    print(f"已生成 {OUT_NAME}：{n} 个源文件")


if __name__ == "__main__":
    main()
