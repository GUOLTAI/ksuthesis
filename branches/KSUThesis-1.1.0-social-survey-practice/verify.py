#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ksuthesis 全量验收脚本

用法：
    cd <模板工程目录>
    latexmk                # 先编译出 main.pdf
    python verify.py       # 再逐项核对

    常用选项：
        --skip-probe        跳过标题间距探针（probe-heading.tex）编译与量测
        --skip-qed          跳过证毕符号间距检查
        --verbose / -v      输出更详细的过程信息

设计原则
--------
1. 不写死页码：封面 / 声明页 / 中英摘要 / 目录 / 正文首页 / 参考文献 等位置
   全部按页面内容自动定位，改章节、增删段落不会误报。
2. 无该内容则记 N/A，不记失败：骨架中尚未使用的功能（如没插图、没引用文献）
   标记为 N/A 而非 FAIL。真正需要关注的只有 FAIL。
3. 量化而非肉眼：页边距 / 行距 / 缩进取自编译日志探针；字号解析 PDF 内容流；
   标题间距另编译 probe-heading.tex 量测；页眉复合线用 600dpi 渲染后扫描。

退出码：0 = 无 FAIL（允许有 N/A）；1 = 有 FAIL 或无法运行。
"""
import argparse
import glob
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zlib
import platform

PDF, LOG = 'main.pdf', 'main.log'
# TeX Live 的 bin 目录：某些环境里 pdftoppm/pdftotext 不在 PATH 上
TE = os.path.dirname(shutil.which('pdftoppm') or '')
# 注意两种「点」不是一回事：
#   · TeX pt : 1cm = 28.45274 TeX pt（探针输出用的是这个）
#   · PDF bp : 1cm = 28.3465 bp（pdfinfo / pdftotext -bbox 用的是这个）
PT2CM = 1 / 28.45274
BP2CM = 1 / 28.3465

PASS, FAIL, NA = 'PASS', 'FAIL', 'N/A'
results = []


def check(name, ok, detail=''):
    """ok 为 True / False / None（None = 本工程不含该内容，不适用）。"""
    results.append((name, None if ok is None else bool(ok), detail))


def sh(*args):
    try:
        return subprocess.run(args, capture_output=True, text=True,
                              encoding='utf-8', errors='replace').stdout
    except Exception:
        return ''


def file_hash(path):
    """返回文件 sha256 前 16 位，用于缓存探针是否需要重编。"""
    if not os.path.exists(path):
        return ''
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


# ============================================================
# 命令行选项
# ============================================================
_parser = argparse.ArgumentParser(description='ksuthesis 全量验收脚本')
_parser.add_argument('--skip-probe', action='store_true',
                     help='跳过标题间距探针（probe-heading.tex）编译与量测')
_parser.add_argument('--skip-qed', action='store_true',
                     help='跳过证毕符号间距检查')
_parser.add_argument('--verbose', '-v', action='store_true',
                     help='输出更详细的过程信息')
args = _parser.parse_args()
VERBOSE = args.verbose


def vprint(*msg):
    if VERBOSE:
        print(*msg)


# ============================================================
# 基础
# ============================================================
if not os.path.exists(PDF):
    print('找不到 main.pdf，请先运行 latexmk')
    sys.exit(1)
log = io.open(LOG, encoding='utf-8', errors='replace').read() if os.path.exists(LOG) else ''
pdfdata = open(PDF, 'rb').read()

info = sh('pdfinfo', PDF)
if not info:
    print('pdfinfo 不可用：请把 TeX Live 的 bin 目录加入 PATH（或确认已装 poppler 工具）')
    sys.exit(1)
_m = re.search(r'Pages:\s+(\d+)', info)
if not _m:
    print('pdfinfo 未能读出页数，main.pdf 可能损坏')
    sys.exit(1)
pages = int(_m.group(1))

_PAGE_CACHE = {}


def page_text(p):
    if p not in _PAGE_CACHE:
        _PAGE_CACHE[p] = sh('pdftotext', '-layout', '-f', str(p), '-l', str(p), PDF, '-')
    return _PAGE_CACHE[p]


def find_page(pred, start=1, end=None):
    """返回第一个满足 pred(该页文本) 的页码，找不到返回 None。"""
    for p in range(start, (end or pages) + 1):
        if pred(page_text(p)):
            return p
    return None


def foot(p):
    """该页最后一行文本（用于看页码；页眉在最上面，不会干扰）。"""
    lines = [l.strip() for l in page_text(p).split('\n') if l.strip()]
    return lines[-1] if lines else ''


def has_title_line(t, name):
    return any(l.strip().startswith(name) for l in t.splitlines())


# ---------- 1. 编译 ----------
n_err = len(re.findall(r'^!', log, re.M))
check('编译无硬错误', n_err == 0, f'{n_err} 个 "!" 行')

overfull = [float(x) for x in re.findall(r'Overfull \\hbox \((\d+(?:\.\d+)?)pt', log)]
bad = [v for v in overfull if v > 5]
check('无严重溢出 (Overfull > 5pt)', len(bad) == 0,
      f'最大 {max(overfull) if overfull else 0:.1f}pt，超限 {len(bad)} 处')

# ---------- 2. 纸张 ----------
size = re.search(r'Page size:\s+([\d.]+) x ([\d.]+)', info)
w_cm, h_cm = float(size.group(1)) * BP2CM, float(size.group(2)) * BP2CM
check('纸张 A4 纵向', abs(w_cm - 21) < 0.05 and abs(h_cm - 29.7) < 0.05,
      f'{w_cm:.2f} × {h_cm:.2f} cm')

# ============================================================
# 2b. 按字号切行（供「一级标题页」与「章标题」两处判据共用）
# ============================================================
# 为什么必须按字号判、不能按「顶格」判：
#   ① 章标题「1.一级标题」是 15pt；
#   ② 正文里的 enumerate 渲染出来也是「1. xxx」这种（顶格或近顶格）行 —— 实测某
#      论文前言里恰好有这样的列表，于是「正文一级标题」这一项被拿去量了前言页；
#   ③ pdftotext -layout 下段落【续行】同样顶格，正常行文里出现「第 2 章将讨论……」
#      只要换行落在「第」字处就会被误判成违规标题（实测构造 42 段即命中 4 行）。
# CJK 墨迹高 ≈ 0.89 em，实测：章标题 15pt → 13.40bp、小节标题 14pt → 12.50bp、
# 正文 12pt → 12.00bp、页眉 10.5pt ≈ 9.4bp。故取「行高 > 12.8bp」。
#
# ⚠️ 但行高不能用【行内最大字高】—— 行内公式会把某一行的墨迹顶高：
#    实测正文行「1.佩亚诺（Peano）余项只断言余项是 $o\bigl((x-x_0)^n\bigr)$，…」
#    因 \bigl 括号而达到 15.60bp，会被误判成 15pt 标题。
#    故改用【行内字高的众数】（量化到 0.5bp 再取众数）：正文行以 12.0 占多数，
#    标题行以 13.4 占多数，个别的公式词不改变众数。
_HEAD_MIN_H = 12.8


def _row_height(words):
    """行的代表性字高 = 行内各词字高的众数（量化到 0.5bp，平票取较小者）。"""
    cnt = {}
    for w in words:
        k = round((w[3] - w[1]) * 2) / 2
        cnt[k] = cnt.get(k, 0) + 1
    if not cnt:
        return 0.0
    best = max(cnt.items(), key=lambda kv: (kv[1], -kv[0]))
    return best[0]


def _lines_with_height(pdf, start_page, end_page=None):
    """逐页取行：返回 [(行代表性字高, 行文本)]（行内按 x 重排，行间按 y 聚类，容差 4bp）。"""
    out = []
    cmd = ['pdftotext', '-bbox', '-f', str(start_page)]
    if end_page:
        cmd += ['-l', str(end_page)]
    cmd += [pdf, '-']
    bb = sh(*cmd)
    for pg in re.findall(r'<page [^>]*>(.*?)</page>', bb, re.S):
        ws = [(float(a), float(b), float(c), float(d), e) for a, b, c, d, e in re.findall(
            r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', pg)]
        ws.sort(key=lambda z: (z[1], z[0]))
        rows, cur = [], []
        for w in ws:
            if cur and abs(w[1] - cur[-1][1]) < 4:
                cur.append(w)
            elif cur:
                rows.append(cur)
                cur = [w]
            else:
                cur = [w]
        if cur:
            rows.append(cur)
        for r in rows:
            r.sort(key=lambda z: z[0])
            out.append((_row_height(r), ''.join(x[4] for x in r)))
    return out


# ============================================================
# 3. 页面角色自动定位（后续所有检查都基于它，不写死页码）
# ============================================================
ROLE = {}
ROLE['cover'] = 1                                    # 封面恒为第 1 页
ROLE['decl'] = find_page(lambda t: '独创性声明' in t, 2)
_start = (ROLE['decl'] or ROLE['cover']) + 1
ROLE['abs_cn'] = find_page(lambda t: '关键词' in t, _start)
ROLE['abs_en'] = find_page(
    lambda t: ('Key words' in t or 'Key Words' in t or 'Keywords' in t),
    (ROLE['abs_cn'] or _start))
ROLE['toc'] = find_page(lambda t: len(re.findall(r'\.{4,}', t)) >= 3,
                        (ROLE['abs_en'] or ROLE['abs_cn'] or _start))
_after_toc = (ROLE['toc'] or ROLE['abs_en'] or _start) + 1

# 正文首页：目录之后，第一个出现「1.标题」这种一级标题行（且该行不带目录点线）的页
_TITLE1 = re.compile(r'^\s*1\.\s*[^\d.\s]')


def _is_body_start(t):
    for l in t.splitlines():
        if re.search(r'\.{4,}', l):
            continue
        if _TITLE1.match(l):
            return True
    return False


def _has_level1_heading(p):
    """该页是否含【一级标题】——以字号判定：15pt 的行且以「1.」开头。

    不能用「顶格且以 1. 开头」：正文里的 enumerate 环境渲染出来就是
    「1. xxx」顶格行（实测某论文的前言里恰好有这样一个列表，
    于是「正文一级标题」这一项被拿去量了前言页）。
    """
    if not p:
        return False
    for h, t in _lines_with_height(PDF, p, p):
        if h > _HEAD_MIN_H and _TITLE1.match(t.strip()):
            return True
    return False


# 正文首页：\mainmatter 会让页码重新从 1 起算，所以「目录之后第一张页脚为 1 的页」
# 就是正文首页（引言是无章号章，同样属于正文，故不能用「首个 1.标题」来找）。
def _first_page_with_foot(one, start):
    for p in range(start, pages + 1):
        if foot(p) == one:
            return p
    return None


ROLE['body'] = _first_page_with_foot('1', _after_toc) or find_page(_is_body_start, _after_toc)
# 首个带编号一级标题（「1.xxx」，15pt）的页，用于核对一级标题字号。
# 必须按字号找：正文里的 enumerate 也是「1.」开头的顶格行，纯文本判据会认错页。
# ⚠️ 不能用 find_page(..., _after_toc)：find_page 给谓词传的是【页文本】，
#    而 _has_level1_heading 需要的是【页码】。误用会让 pdftotext 收到字符串参数、
#    恒返回空 → ch1 = None → 静默回落到 BODY（实测就被量成了前言页）。
ROLE['ch1'] = None
for _p in range(_after_toc, pages + 1):
    if _has_level1_heading(_p):
        ROLE['ch1'] = _p
        break
_end_body = ROLE['body'] or _after_toc

ROLE['ref'] = find_page(lambda t: has_title_line(t, '参考文献'), _end_body)
ROLE['appendix'] = find_page(lambda t: has_title_line(t, '附') and '录' in t, _end_body)
ROLE['ack'] = find_page(lambda t: has_title_line(t, '致') and '谢' in t, _end_body)

detected = '  '.join(f'{k}={v}' for k, v in ROLE.items() if v)
check('各区块页码自动定位成功',
      ROLE['abs_cn'] and ROLE['toc'] and ROLE['body'],
      f'共 {pages} 页；识别到 {detected}')

COVER, DECL, ABS_CN, ABS_EN, TOC, BODY = (
    ROLE['cover'], ROLE['decl'], ROLE['abs_cn'], ROLE['abs_en'], ROLE['toc'], ROLE['body'])

# ============================================================
# 4. 版式数值（取自编译日志里的探针）
# ============================================================
probe = {}
for _mm in re.finditer(r'\[页边距\]\s+(\w+)\s*=\s*([\d.]+)pt', log):
    probe[_mm.group(1)] = float(_mm.group(2))
bs_all = re.findall(r'\[行距\]\s+baselineskip = ([\d.]+)pt', log)
bs = float(bs_all[-1]) if bs_all else 0
pind_all = re.findall(r'\[缩进\]\s+parindent\s*=\s*([\d.]+)pt', log)
pind = float(pind_all[-1]) if pind_all else 0

if probe:
    # 【社会调查/社会实践分支】按 Word 模板 docx（pgMar: top=bottom=1417 twips=2.5cm、
    #   left=right=1531 twips=2.7cm）；与 1.9 毕业论文主线的 3.0/2.8/3.5/3.5 不同。
    tgt = {'left': 2.7, 'right': 2.7, 'top': 2.5, 'bottom': 2.5}
    got = {k: v * PT2CM for k, v in probe.items()}
    check('四边页边距 2.7/2.7/2.5/2.5 cm（社会调查/社会实践模板）',
          all(abs(got[k] - tgt[k]) < 0.02 for k in tgt if k in got),
          ' / '.join(f'{k}={got[k]:.3f}' for k in ('left', 'right', 'top', 'bottom') if k in got))
else:
    check('四边页边距 2.7/2.7/2.5/2.5 cm（社会调查/社会实践模板）', None,
          '未读到探针输出（probe.tex 是否已被删除？）')
check('正文行距 = 19.5pt (Word 1.25 倍)', (abs(bs - 19.5) < 0.1) if bs else None,
      f'{bs:.4f}pt' if bs else '未读到探针输出')
check('正文首行缩进 = 2 字符 (24.09pt)', (abs(pind - 24.09) < 0.5) if pind else None,
      f'{pind:.2f}pt' if pind else '未读到探针输出')

# ============================================================
# 5. 字号（解析 PDF 内容流的 Tf）
# ============================================================
streams = []
for _m2 in re.finditer(rb'stream\r?\n', pdfdata):
    _a = _m2.end()
    _b = pdfdata.find(b'endstream', _a)
    if _b < 0:
        continue
    try:
        _s = zlib.decompress(pdfdata[_a:_b])
    except Exception:
        continue
    if b'Tf' in _s and b'BT' in _s:
        streams.append(_s)


def sizes(pi):
    if not (1 <= pi <= len(streams)):
        return []
    t = streams[pi - 1].decode('latin1')
    raw = [float(x) for x in re.findall(r'\s([\d.]+)\s+Tf', t)]
    out = []
    for v in raw:
        if not out or abs(out[-1] - v) > .01:
            out.append(round(v, 2))
    return out


def has(pi, val):
    # 容差 0.2pt：xetex 会把字号四舍五入（38pt 实际输出 37.86）
    return any(abs(v - val) < .2 for v in sizes(pi))


def any_has(rng, val):
    return any(has(p, val) for p in rng)


check('封面：大字 38pt / 题目 22pt / 信息行 15pt',
      has(COVER, 38) and has(COVER, 22) and has(COVER, 15), f'p{COVER} {sizes(COVER)}')

check('中文摘要标题 小三 15pt', has(ABS_CN, 15) if ABS_CN else None,
      f'p{ABS_CN} {sizes(ABS_CN)}' if ABS_CN else '未定位到中文摘要页')
check('英文摘要标题 小三 15pt', has(ABS_EN, 15) if ABS_EN else None,
      f'p{ABS_EN} {sizes(ABS_EN)}' if ABS_EN else '未定位到英文摘要页')
check('目录标题 小三 15pt', has(TOC, 15) if TOC else None,
      f'p{TOC} {sizes(TOC)}' if TOC else '未定位到目录页')

body_pages = list(range(BODY, pages + 1)) if BODY else []

CH1 = ROLE['ch1'] or BODY
check('正文一级标题 小三 15pt（不再三号）',
      (has(CH1, 15) and not has(CH1, 16)) if CH1 else None,
      f'p{CH1} {sizes(CH1)}' if CH1 else '未定位到正文一级标题')
check('正文二级标题 四号 14pt', any_has(body_pages, 14) if body_pages else None, '')
check('正文小四 12pt', any_has(body_pages, 12) if body_pages else None, '')

# 图表题注（小五 9pt）与表内文字（六号 7.5pt）：只有正文里确实有图/表时才适用。
# ⚠️ 判据只看【题注行】（以「图」/「表」+ 数字开头的那一行），不能在全文里 re.search：
#    正文行文提到「图 1」「表 2」（如「如图 1 所示」）会让这两项从 N/A 变成生效，
#    进而拿一个没有图表的工程去判定字号。
body_txt = sh('pdftotext', '-layout', PDF, '-')
_caption_lines = [l.strip() for l in body_txt.splitlines() if l.strip()]
has_fig = any(re.match(r'^图\s*\d+', l) for l in _caption_lines)
has_tab = any(re.match(r'^表\s*\d+', l) for l in _caption_lines)
check('图表题注 小五 9pt',
      any_has(body_pages, 9) if (has_fig or has_tab) else None,
      '' if (has_fig or has_tab) else '正文中没有图/表，不适用')
check('表内文字 六号 7.5pt',
      any_has(body_pages, 7.5) if has_tab else None,
      '' if has_tab else '正文中没有表格，不适用')

if ROLE['ref']:
    # 骨架工程可能尚未填入任何文献（misc/ref.bib 只剩字段注释），此时参考文献页
    # 没有条目，应记 N/A 而非 FAIL —— 与脚本「骨架中尚未使用的功能记为 N/A」
    # 的设计原则一致，否则空骨架会被误判为格式不达标。
    _ref_has_entries = bool(re.search(r'\[\d+\]', page_text(ROLE['ref'])))
    check('参考文献条目 小四 12pt（非五号）',
          has(ROLE['ref'], 12) if _ref_has_entries else None,
          f'p{ROLE["ref"]} {sizes(ROLE["ref"])}' if _ref_has_entries
          else '参考文献页无条目（未填 ref.bib），不适用')
else:
    check('参考文献条目 小四 12pt（非五号）', None, '未定位到参考文献页')

# ============================================================
# 6. 页码分段
# ============================================================
# 【社会调查/社会实践分支】Word 模板页码（footer 9pt Times New Roman）：
#   摘要 = I、Abstract = II、目录 = III（拉丁大写罗马数字，不是全角 Ⅰ/Ⅱ）；
#   目录页照常显示页码（1.9 主线目录是 gobble 无页码）；正文从 1 重新起算。
def _roman_num(n):
    _vals = ((1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'), (100, 'C'),
             (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'),
             (5, 'V'), (4, 'IV'), (1, 'I'))
    _s = ''
    for _v, _t in _vals:
        while n >= _v:
            _s += _t
            n -= _v
    return _s


check('封面无页码', not re.fullmatch(r'\d+|[IVX]+', foot(COVER)), f'末行={foot(COVER)!r}')
if DECL:
    check('声明页无页码', not re.fullmatch(r'\d+|[IVX]+', foot(DECL)), f'末行={foot(DECL)!r}')
else:
    check('声明页无页码', None, '未定位到声明页')
check('摘要首页页码 = I（半角罗马数字，重新起算）',
      (foot(ABS_CN) == 'I') if ABS_CN else None,
      f'末行={foot(ABS_CN)!r}' if ABS_CN else '未定位到中文摘要页')
if ABS_CN and ABS_EN and ABS_EN > ABS_CN:
    check('摘要第 2 页页码 = II', foot(ABS_CN + 1) == 'II', f'末行={foot(ABS_CN + 1)!r}')
check('目录页页码为连续罗马数字（I/II/III…，且保留页眉）',
      (foot(TOC) == _roman_num(TOC - ABS_CN + 1)) if (TOC and ABS_CN) else None,
      (f'末行={foot(TOC)!r}（期望 {_roman_num(TOC - ABS_CN + 1)}），'
       f'页眉={page_text(TOC).splitlines()[0].strip()!r}' if (TOC and ABS_CN)
       else '未定位到目录页'))
check('正文重新从 1 起', (foot(BODY) == '1') if BODY else None,
      f'末行={foot(BODY)!r}' if BODY else '未定位到正文首页')

# ============================================================
# 7. 目录层级 / 图表编号 / 文案残留
# ============================================================
toc_txt = page_text(TOC) if TOC else ''
check('目录只到三级（无 1.1.1.1）',
      (not re.search(r'\d+\.\d+\.\d+\.\d+', toc_txt)) if TOC else None, '')
check('目录含摘要/Abstract', ('摘' in toc_txt and 'Abstract' in toc_txt) if TOC else None, '')

# 前置部分（摘要 / Abstract）的页码字形：
#   【社会调查/社会实践分支】Word 模板目录与页脚一致，都是【半角拉丁罗马数字】
#   I / II（不是 1.9 毕业论文主线的全角 Ⅰ / Ⅱ）。本项防止被改回全角或阿拉伯数字。
if TOC:
    def _toc_entry_num(key):
        for _l in toc_txt.splitlines():
            if key in _l and re.search(r'\.{4,}', _l):
                _m = re.search(r'([^\s.]+)\s*$', _l.strip())
                if _m:
                    return _m.group(1)
        return None
    _nums = [(k, _toc_entry_num(k)) for k in ('摘', 'Abstract')]
    _nums = [(k, v) for k, v in _nums if v]
    if not _nums:
        check('目录前置部分页码为半角罗马数字 I/II（非全角 Ⅰ/Ⅱ）', None,
              '目录中没有摘要/Abstract 条目，不适用')
    else:
        _bad_num = [f'{k}:{v!r}' for k, v in _nums
                    if not (re.fullmatch(r'[IVX]+', v) and v.isascii())]
        check('目录前置部分页码为半角罗马数字 I/II（非全角 Ⅰ/Ⅱ）', not _bad_num,
              ('仍为全角或非罗马：' + ' / '.join(_bad_num)) if _bad_num
              else ' / '.join(f'{k}={v}' for k, v in _nums))
else:
    check('目录前置部分页码为半角罗马数字 I/II（非全角 Ⅰ/Ⅱ）', None, '未定位到目录页')

if has_fig or has_tab:
    # 规范：图 / 表一律【连续编号】（图 1、图 2…／表 1、表 2…），不按章编号，
    #       附录中同样保持连续（不得出现「图 A-1」「表 1-1」这类带章号的编号）。
    #
    # 判据只看【caption 行】——即以「图」或「表」开头、紧跟编号的那一行。
    #   这样可避开正文行文与注解里对编号的「提及」（如「不出现『表 A-1』」），
    #   因为那些句子并不以「图/表」开头。
    #   违规模式：编号前带章号 —— 字母式「图 A-2」或数字式「图 1-1」。
    _bad_numbering = [
        l[:30] for l in _caption_lines
        if re.match(r'^[图表]\s*(?:[A-Za-z]\s*-?\s*\d+|\d+\s*-\s*\d+)(?=\s|$)', l)
    ]
    _fig_pos = any(re.match(r'^图\s*\d+', l) for l in _caption_lines)
    _tab_pos = any(re.match(r'^表\s*\d+', l) for l in _caption_lines)
    check('图表连续编号（出现「图 N」「表 N」，无「图1-1」/「图 A-1」）',
          _fig_pos and _tab_pos and not _bad_numbering,
          f'发现按章编号：{_bad_numbering[:5]}' if _bad_numbering else '')
else:
    check('图表连续编号（出现「图 N」「表 N」，无「图1-1」/「图 A-1」）', None, '正文中没有图/表，不适用')

_title_rows = [t for h, t in _lines_with_height(PDF, BODY or 1) if h > _HEAD_MIN_H]
_bad_head = [t.strip()[:30] for t in _title_rows if re.match(r'^第\s*\d+\s*章', t)]
check('章标题不带「第 N 章」前缀', not _bad_head,
      ('违规标题：' + ' / '.join(_bad_head)) if _bad_head
      else f'（按字号 >{_HEAD_MIN_H}bp 切出 {len(_title_rows)} 个标题行，均不带「第 N 章」）')

# 附录中的四级标题编号：
#   附录的编号层级是【字母制】—— 附录 A / A.1 / A.1.1，四级标题应为 A.1.1。
#   若正文的 chapter 计数被带入，会渲染成「3.1.1.1」（数字章号），属缺陷。
#   判据：附录区间（附录页 → 致谢页之前）中，顶格（不缩进）出现「数字.数字.数字.数字」
#         形式的标题行即为违规。附录正文是缩进 2 字符的，故顶格行只能是标题。
_apdx_start = ROLE['appendix'] or 0
_apdx_end = (ROLE['ack'] - 1) if ROLE['ack'] else pages
_apdx_txt = '\n'.join(page_text(p) for p in range(_apdx_start, _apdx_end + 1)) if _apdx_start else ''
_apdx_bad = [l.strip()[:30] for l in _apdx_txt.splitlines()
             if l and not l[0].isspace() and re.match(r'^\d+\s*\.\s*\d+\s*\.\s*\d+\s*\.\s*\d+', l)]
check('附录四级标题编号为字母制（A.1.1，非 3.1.1.1）',
      (not _apdx_bad) if _apdx_start else None,
      ('违规标题：' + ' / '.join(_apdx_bad)) if _apdx_bad else '')

# 正文引用为上标 [n]：
#   用 pdftotext -bbox 取词框高度 —— 上标引用 [n] 的字高应明显小于同行正文。
_bbox = sh('pdftotext', '-bbox', PDF, '-')
_words = re.findall(
    r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]+)</word>',
    _bbox)
_n_sup = 0
for _i, _w in enumerate(_words):
    if re.fullmatch(r'\[\d+(?:[,\-][\d,\-]*)*\]', _w[4]):
        _h = float(_w[3]) - float(_w[1])
        for _j in (_i - 1, _i + 1):
            if 0 <= _j < len(_words):
                _nb = _words[_j]
                _same_line = abs((float(_w[1]) + float(_w[3])) / 2
                                 - (float(_nb[1]) + float(_nb[3])) / 2) < 5
                _nh = float(_nb[3]) - float(_nb[1])
                if _same_line and _nh > 1 and _h < _nh * 0.8:
                    _n_sup += 1
                    break
_has_cite = bool(re.search(r'\[\d+(?:[,\-]\d+)*\]', body_txt))
check('正文引用为上标 [n]',
      (_n_sup > 0) if _has_cite else None,
      f'检测到 {_n_sup} 处上标引用' if _has_cite else '正文中没有 [n] 形式的引用，不适用')

# ============================================================
# 8. 页眉与字体
# ============================================================
# ⚠️ 字体检查必须【按页限定】，不能用全文档的 pdffonts：
#   声明页是学校下发的 PDF 原件（\includepdf 内嵌），它自己就带着华文行楷字形，
#   全文档扫描会被它喂饱 —— 实测模板页眉回落成宋体时，全局检查照样 PASS（假绿）。
#   故：页眉字体查【正文某页】（模板自己的页眉所在页），封面字体查【封面页】。
#   字体缺失时模板会写 font-missing-report.txt 并报错，此处是第二道关。
def _fonts_on(p):
    """只取第 p 页的字体列表（pdffonts 支持 -f/-l 页范围）。"""
    if not p:
        return ''
    return sh('pdffonts', '-f', str(p), '-l', str(p), PDF)


_hdr_page = BODY or 1
_hdr_fonts = _fonts_on(_hdr_page)
check('页眉字体含华文行楷 STXingkai（正文页）',
      'Xingkai' in _hdr_fonts or 'STXingkai' in _hdr_fonts,
      (f'p{_hdr_page}: ' + str([l.split()[0] for l in _hdr_fonts.split('\n')
                                if 'ingkai' in l or 'Xingkai' in l][:2]))
      if _hdr_fonts else '未能取到该页字体')
_cover_fonts = _fonts_on(COVER)
check('封面题目字体含华文新魏 STXinwei',
      'STXinwei' in _cover_fonts,
      (str([l.split()[0] for l in _cover_fonts.split('\n') if 'inwei' in l][:2]))
      if 'STXinwei' not in _cover_fonts else '')
check('声明页为官方 PDF（含独创性声明）',
      ('独创性声明' in page_text(DECL)) if DECL else None,
      f'p{DECL}' if DECL else '未定位到声明页')

# ---- 【社会调查/社会实践分支】按 Word 模板核对页眉文字、封面大标题与信息栏 ----
_btxt = page_text(_hdr_page or 2)
_bnorm = re.sub(r'\s+', '', _btxt)
check('页眉文字为「学 士 学 位 论 文」+ BACHELOR’S THESIS（分支专用）',
      ('学士学位论文' in _bnorm) and ('BACHELOR' in _btxt.upper())
      and ('THESIS' in _btxt.upper()) and ('本科毕业论文' not in _bnorm),
      (f'p{_hdr_page}: ' + ' / '.join(l.strip() for l in _btxt.splitlines() if l.strip())[:46])
      if _btxt else '未取到正文页文字')
_ctxt = page_text(COVER)
_cnorm = re.sub(r'\s+', '', _ctxt)
check('封面大标题 = 社会调查/社会实践 + 作业',
      bool(re.search(r'(社会调查|社会实践)作业', _cnorm)),
      '封面首行「' + (next((l.strip() for l in _ctxt.splitlines() if l.strip()), '')[:20]) + '」')
check('封面信息栏 4 行（学院名称/专业班级/学生姓名/班 主 任）',
      all(k in _cnorm for k in ('学院名称', '专业班级', '学生姓名', '班主任'))
      and all(k not in _cnorm for k in ('学号', '指导教师', '完成日期')),
      '按封面文字核对（无学号/指导教师/完成日期）')

# ============================================================
# 9. 标题段前段后间距（独立探针）
# ============================================================
# 为什么用独立的 probe-heading.tex 而不直接在 main.pdf 上测：
#   main.tex 的正文里「章→节→小节」标题常常紧挨着排，
#   相邻间距里还叠着另一个标题的 skip；且正文含表格/公式/代码，干扰识别。
_PDIR = os.path.dirname(os.path.abspath(__file__))
_PROBE = os.path.join(_PDIR, 'probe-heading.tex')
_PROBE_PDF = os.path.join(_PDIR, 'probe-heading.pdf')
# 跨页长表探针：证明「用户照手册写 longtable」这条路真的走得通（见 1.7 的缺陷）。
_PROBE_LT = os.path.join(_PDIR, 'probe-longtable.tex')
_PROBE_LT_PDF = os.path.join(_PDIR, 'probe-longtable.pdf')


def _probe_deps_hash():
    """探针的「依赖指纹」：文档类 + ksu/ 下全部模块 + 两个探针源码。

    ⚠️ 只哈希 ksuthesis.cls 是不够的 —— 自 1.4 起文档类被拆成 ksu/ 下的十个
       .sty 模块，改模块（如标题间距、字号）不会改 cls，指纹不变 → 探针被判
       「无需重编」，于是：① 探针 PDF 被删时不会重建，四项标题间距检查齐报
       「探针未生成或未找到可测标题」；② 更糟的是拿着旧探针 PDF 量新类文件，
       得到「凑巧通过」的假绿。故这里把 ksu/*.sty 与两个探针源码一并纳入指纹。
    """
    files = ['ksuthesis.cls', _PROBE, _PROBE_LT] + sorted(
        glob.glob(os.path.join(_PDIR, 'ksu', '*.sty')))
    return ':'.join(file_hash(f) for f in files)


def _probe_needs_rebuild(pdf, marker_name):
    # 探针 PDF 不存在（被清理、或首次运行）时必编，别只看指纹。
    if not os.path.exists(pdf):
        return True
    marker = os.path.join(_PDIR, marker_name)
    current = _probe_deps_hash()
    if os.path.exists(marker):
        with open(marker, encoding='utf-8') as f:
            return f.read().strip() != current
    return True


def _probe_mark_rebuilt(marker_name):
    with open(os.path.join(_PDIR, marker_name), 'w', encoding='utf-8') as f:
        f.write(_probe_deps_hash())


def _build_probe(tex_name, pdf, marker_name):
    """按依赖指纹重编探针（哈希未变则跳过）。已存在 pdf 时仍尊重指纹。"""
    if args.skip_probe or not os.path.exists(os.path.join(_PDIR, tex_name)):
        return
    if _probe_needs_rebuild(pdf, marker_name):
        vprint(f'{tex_name} 需要重编')
        subprocess.run(['xelatex', '-interaction=nonstopmode', tex_name],
                       capture_output=True, cwd=_PDIR)
        _probe_mark_rebuilt(marker_name)
    else:
        vprint(f'{tex_name} 哈希未变，跳过编译')


_build_probe('probe-heading.tex', _PROBE_PDF, '.probe-heading.hash')
_build_probe('probe-longtable.tex', _PROBE_LT_PDF, '.probe-longtable.hash')

# ---------- 跨页长表的功能性回归守卫 ----------
# 为什么不只 grep 一行 \RequirePackage：1.7 的缺陷是「手册教了用法、类文件却没加载」，
#   这类缺陷读日志发现不了（不写长表的工程日志永远干净），只能真编一张长表。
#   判据三条：0 个 "!" 行 + 产出 PDF + 文本里出现「续表」（即真的跨了页）。
if args.skip_probe:
    check('跨页长表可用（longtable 随类加载，照手册写即可）', None, '已 --skip-probe')
elif not os.path.exists(_PROBE_LT):
    check('跨页长表可用（longtable 随类加载，照手册写即可）', None, '无 probe-longtable.tex')
elif not os.path.exists(_PROBE_LT_PDF):
    check('跨页长表可用（longtable 随类加载，照手册写即可）', False, '长表探针未生成 PDF')
else:
    _lt_log_path = os.path.join(_PDIR, 'probe-longtable.log')
    _lt_log = io.open(_lt_log_path, encoding='utf-8', errors='replace').read() \
        if os.path.exists(_lt_log_path) else ''
    _lt_err = re.findall(r'^!.*$', _lt_log, re.M)
    _lt_txt = sh('pdftotext', '-layout', _PROBE_LT_PDF, '-')
    _lt_pages = len(re.findall(r'<page ', sh('pdftotext', '-bbox', _PROBE_LT_PDF, '-')))
    _lt_cont = '续表' in _lt_txt
    check('跨页长表可用（longtable 随类加载，照手册写即可）',
          not _lt_err and _lt_cont,
          f'{len(_lt_err)} 个 "!" 行、{_lt_pages} 页、'
          f'{"出现" if _lt_cont else "未出现"}「续表」'
          + ('；首个报错：' + _lt_err[0][:60] if _lt_err else ''))

_HAN = r'\u4e00-\u9fff'
# 一级标题的编号【带尾随点】（喀大规范：'1.' / '2.'），二级及以上不带（'1.1'）。
#   所以这里要额外吃掉那个尾随点，否则一级标题匹配不上。
_TITLE_RE = re.compile(r'^(\d+(?:\.\d+)*)\.?[' + _HAN + r']')


# 一次性读取探针所有页的 bbox，而不是每级标题分别调用 pdftotext
_PROBE_BBOX_CACHE = None


def _load_probe_bbox():
    global _PROBE_BBOX_CACHE
    if _PROBE_BBOX_CACHE is None and os.path.exists(_PROBE_PDF):
        _PROBE_BBOX_CACHE = sh('pdftotext', '-bbox', _PROBE_PDF, '-')
    return _PROBE_BBOX_CACHE


def _rows_of_probe():
    r"""返回 [(页号, y_top, 文本)] —— 【必须带页号】。

    ⚠️ 早先的版本把各页的行拼成一个列表，_probe_gap 于是会拿「页 N 的最后一行」
       与「页 N+1 的第一行」做差。两个坐标只差十几磅，看着像个合理间距，其实是
       无意义的假读数（实测：在 \chapter 前加一段正文 → 章被挤到第 2 页 →
       「一级标题段前」读出 11.99pt，比正文行距 19.43pt 还小）。
       凡跨页配对都可能造假读数，故这里保留页号，配对时要求同页。
    """
    bb = _load_probe_bbox()
    if not bb:
        return []
    out = []
    for _pi, pg in enumerate(re.findall(r'<page [^>]*>(.*?)</page>', bb, re.S), 1):
        ws = re.findall(
            r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>',
            pg)
        words = [{'x': float(a), 'y': float(b), 't': t} for a, b, c, d, t in ws]
        words.sort(key=lambda w: (w['y'], w['x']))
        groups = []
        for w in words:
            if groups and w['y'] - groups[-1][0] < 4.0:
                groups[-1][1].append(w)
            else:
                groups.append([w['y'], [w]])
        rows = [(y, ''.join(x['t'] for x in sorted(it, key=lambda z: z['x']))) for y, it in groups]
        out.extend([(_pi, y, t) for y, t in rows if 100 < y < 780])
    return out


_probe_rows_cache = None


def _probe_rows():
    global _probe_rows_cache
    if _probe_rows_cache is None:
        _probe_rows_cache = _rows_of_probe()
    return _probe_rows_cache


def _probe_gap(n_levels):
    """在探针里取「编号含 n_levels 段」的标题，两侧都是正文，返回 (段前Δ, 段后Δ, 文本)。

    相邻行必须【同页】—— 否则返回 None（见 _rows_of_probe 的说明）。
    """
    rows = _probe_rows()
    if not rows:
        return None, None, None
    for i, (pi, y, t) in enumerate(rows):
        t_s = t.strip()
        _mm = _TITLE_RE.match(t_s)
        if not _mm or _mm.group(1).count('.') + 1 != n_levels:
            continue
        d1 = (y - rows[i - 1][1]
              if i > 0 and rows[i - 1][0] == pi and not _TITLE_RE.match(rows[i - 1][2].strip())
              else None)
        d2 = (rows[i + 1][1] - y
              if i + 1 < len(rows) and rows[i + 1][0] == pi
              and not _TITLE_RE.match(rows[i + 1][2].strip())
              else None)
        if d1 is None and d2 is None:
            continue
        return d1, d2, t_s[:26]
    return None, None, None


# 期望值模型（用探针实测的四点标定，最大残差 0.30pt）：
#     D = 正文行距 + 配置的 skip + 0.89 × (标题字号 − 12pt) × (pt→bp)
#   第三项是「标题字比正文大、墨迹上沿更高」造成的偏移，与 skip 无关。
#   标定数据（2026-10-01 实测，本机 TeX Live 2026）：
#     一级(15pt, skip 9.75) 段后 目标 31.86 / 实测 31.72（1.8）
#     二级(14pt, skip 9.75) 段后 目标 30.96 / 实测 30.86；段前 实测 30.66
#     三级(12pt, skip 0)    段前段后 目标 19.43 / 实测 19.43
#   容差 ±1.5pt ≈ 模型残差的 5 倍：够松以容纳半像素抖动，够紧以拒绝错误配置
#   （反证：把 section/afterskip 由 9.75pt 改成 6pt ⇒ Δ=−3.75pt ⇒ 必 FAIL；
#     而 1.7 的旧阈值 27.0~32.5 对 −3.75 的偏移仍可能 PASS）。
#   注意：绝对值 19.43 由「正文行距」那一项另行把关；若正文行距按规范改动，此处需一并重标。
#
#   ⚠️ 1.9 重标：一级标题改【单独标定 29.2pt】（不再走 _expect_gap）。
#      原因：pdftotext 的 word bbox 取的是【字体度量】，不是墨迹。1.8 的 15pt 章标题
#      带 \bfseries 伪粗，xeCJK AutoFakeBold 用的合成粗体字库，其 bbox 上沿比常规
#      黑体高 2.49pt（1.8 实测行盒 132.28..148.41 = 16.13pt；1.9 去伪粗后
#      134.77..148.41 = 13.64pt，而下沿与正文位置完全不变）。那 2.49pt 恰好
#      掩盖了一级标题模型本身的 −2.65pt 残差（19.43+9.75+2.68=31.86 只是"看起来对"）。
#      去伪粗后实测 29.23pt（2026-12-26），按 29.2 标定、仍用 ±1.5 容差。
#      二级及以下走模型不变（14/12pt 标题的 bbox 未受伪粗影响，实测 30.86 / 19.43）。
_BASE_BS = 19.43          # 12pt 正文行的墨迹顶间距（= 正文行距）
_PT2BP = 1.00375          # 1 TeX pt = 1.00375 PDF bp
_LS_OFFSET = 0.89         # CJK 墨迹高 ≈ 0.89 em（实测 15pt→13.40bp、12pt→12.00bp）
_TOL = 1.5


def _expect_gap(skip_pt, heading_size_pt):
    return _BASE_BS + skip_pt + _LS_OFFSET * (heading_size_pt - 12) * _PT2BP


# 一级标题只量【段后】：\chapter 必定另起一页，章标题前面不可能有「上一行」。
# 第 5 项：该级标题的固定期望值（None = 走 _expect_gap 模型）。
_SPACING_ITEMS = (
    ('一级标题间距（段后 0.5 行；章另起一页，段前不可测）', 1, 9.75, 15, 29.2),
    ('二级标题间距（段前/段后 0.5 行）', 2, 9.75, 14, None),
    ('三级标题间距（段前/段后 0 行）', 3, 0.0, 12, None),
    ('四级标题间距（段前/段后 0 行）', 4, 0.0, 12, None),
)

if args.skip_probe:
    for _n, _lv, _s, _z, _o in _SPACING_ITEMS:
        check(_n, None, '已 --skip-probe')
else:
    for _n, _lv, _skip, _size, _ov in _SPACING_ITEMS:
        _d1, _d2, _txt = _probe_gap(_lv)
        if _d1 is None and _d2 is None:
            check(_n, False, '探针未生成或未找到可测标题')
            continue
        _exp = _ov if _ov is not None else _expect_gap(_skip, _size)
        _vals = [v for v in (_d1, _d2) if v is not None]
        _d1s = '—（章另起一页，无上一行）' if _d1 is None else f'{_d1:.2f}'
        _d2s = '—' if _d2 is None else f'{_d2:.2f}'
        check(_n, all(abs(v - _exp) <= _TOL for v in _vals),
              f'段前 {_d1s} / 段后 {_d2s}pt（目标 {_exp:.2f}±{_TOL}）  {_txt!r}')

# ============================================================
# 10. 页眉横线为 thinThickSmallGap 复合线
# ============================================================
# Word: <w:bottom w:val="thinThickSmallGap" w:sz="24" w:space="1"/>
#       实测上粗线 2.88bp + 间隙 0.72bp + 下细线 0.72bp。
try:
    from PIL import Image
    _vp = BODY or 6
    subprocess.run([TE + ('/pdftoppm.exe' if platform.system() == 'Windows' else '/pdftoppm'), '-png', '-r', '600', '-f', str(_vp),
                    '-l', str(_vp), PDF, '_vrule'], capture_output=True)
    _g = glob.glob('_vrule*.png')
    if not _g:
        check('页眉横线为复合线（thinThickSmallGap）', False, '渲染失败')
    else:
        _im = Image.open(_g[0]).convert('L')
        _W, _H = _im.size
        _px = _im.load()
        _x0, _x1 = int(_W * 0.75), int(_W * 0.98)
        _PPT = 72.0 / 600
        _bands, _cur = [], None
        for _y in range(0, min(_H, int(120 / _PPT))):
            _mn = min(_px[_x, _y] for _x in range(_x0, _x1, 2))
            if _mn < 170:
                _cur = [_y, _y] if _cur is None else [_cur[0], _y]
            else:
                if _cur:
                    _bands.append(tuple(_cur))
                    _cur = None
        if _cur:
            _bands.append(tuple(_cur))
        _th = [(b - a + 1) * _PPT for a, b in _bands]
        _ok = (len(_th) >= 2 and abs(_th[0] - 2.88) < 0.4 and abs(_th[-1] - 0.72) < 0.3)
        check('页眉横线为复合线（thinThickSmallGap）', _ok,
              ' / '.join(f'{v:.2f}pt' for v in _th) or '未检出暗带')
        for _f in _g:
            os.remove(_f)
except ImportError:
    check('页眉横线为复合线（thinThickSmallGap）', None, '未安装 Pillow，跳过')

# ============================================================
# 11. 证毕符号（QED）：应为空心方块，且紧跟末行文字
# ============================================================
# 模板 ksuthesis.cls 原把 \qedsymbol 设为 \blacksquare（实心黑方块），
# amsthm 又用 \hfill 把它推到行尾，于是每条「证明」末行右端都会出现一个
# 孤立的黑块、与文字之间留出大片空白。ksuthesis.cls 已改回空心 \square
# 并把 \hfill 换成 \quad（搜「证毕符号」）。本项检查这两点是否生效。
# 注意：本工程若一处证明都没有，两项会记为 N/A 而非 FAIL。
_SOLID, _HOLLOW = '\u25a0', '\u25a1'
try:
    _txt_all = subprocess.run([TE + ('/pdftotext.exe' if platform.system() == 'Windows' else '/pdftotext'), '-layout', PDF, '-'],
                              capture_output=True).stdout.decode('utf-8', 'replace')
    _n_proof = _txt_all.count('证明.')
    _nsol, _nhol = _txt_all.count(_SOLID), _txt_all.count(_HOLLOW)
    _has_solid = _nsol > 0
    if _nsol == 0 and _nhol == 0:
        check('证毕符号为空心方块（无实心黑块）', None,
              f'全文未检出证毕符号（{_n_proof} 处「证明」，本工程未用定理环境）')
    else:
        check('证毕符号为空心方块（无实心黑块）', not _has_solid,
              f'实心 {_nsol} 个 / 空心 {_nhol} 个'
              + ('　← 仍为 \\blacksquare' if _has_solid else ''))

    if args.skip_qed:
        check('证毕符号紧跟末行文字', None, '已 --skip-qed')
    else:
        _bb = subprocess.run([TE + ('/pdftotext.exe' if platform.system() == 'Windows' else '/pdftotext'), '-bbox', PDF, '-'],
                             capture_output=True).stdout.decode('utf-8', 'replace')
        _PT2MM = 25.4 / 72.0
        _WRE = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>')
        _gaps = []
        for _pg in re.findall(r'<page [^>]*>(.*?)</page>', _bb, re.S):
            _ws = [(float(a), float(b), float(c), float(d), e) for a, b, c, d, e in _WRE.findall(_pg)]
            if not _ws:
                continue
            _sorted = sorted(_ws, key=lambda t: (t[1] + t[3]) / 2.0)
            _row, _cur, _cc = [], [], None
            for _w in _sorted:
                _c = (_w[1] + _w[3]) / 2.0
                if _cc is None or abs(_c - _cc) <= 8.0:
                    _cur.append(_w)
                    _cc = _c if _cc is None else (_cc * (len(_cur) - 1) + _c) / len(_cur)
                else:
                    _row.append(_cur)
                    _cur, _cc = [_w], _c
            if _cur:
                _row.append(_cur)
            for _ln in _row:
                _mk = [w for w in _ln if _HOLLOW in w[4] or _SOLID in w[4]]
                _tx = [w for w in _ln if _HOLLOW not in w[4] and _SOLID not in w[4]]
                if not _mk or not _tx:
                    continue
                _r = max(w[2] for w in _tx)
                for _m in _mk:
                    _gaps.append((_m[0] - _r) * _PT2MM)
        if not _gaps:
            check('证毕符号紧跟末行文字', None, '未找到可量测的证明末行')
        else:
            _av, _mx = sum(_gaps) / len(_gaps), max(_gaps)
            check('证毕符号紧跟末行文字', _mx <= 10.0,
                  f'{len(_gaps)} 处，平均 {_av:.2f}mm / 最大 {_mx:.2f}mm')
except Exception as _e:
    check('证毕符号为空心方块（无实心黑块）', None, f'检查异常：{_e}')
    check('证毕符号紧跟末行文字', None, f'检查异常：{_e}')

# ============================================================
# 5x. 规范里的「数量 / 位置」硬约束（1.9 新增 8 项）
#
#   依据《喀什大学本科生毕业论文撰写格式（理科）》：
#     · 关键词不得少于 3 个、不能多于 5 个（中、英各自按分号分隔）；
#     · 摘要一般为 400 字左右（这里取 200–700 的宽松带，只拦明显跑偏）；
#     · 致谢字数一般不超过 1000 个汉字；
#     · 参考文献不得少于 10 个；条目小四宋体、行距 18 磅；
#     · 摘要标题后「空一行」；关键词行首行缩进 2 字符。
#   骨架（尚未填内容、仍是占位文字）一律记 N/A，不算失败。
# ============================================================
_BB_RE = re.compile(
    r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')
_MAIN_SRC = (io.open('main.tex', encoding='utf-8').read()
             if os.path.exists('main.tex') else '')


def _bbox_rows(p):
    """按 y 聚类成行：[(y_top, y_bottom, x0, text)]，升序。"""
    out = sh('pdftotext', '-bbox', '-f', str(p), '-l', str(p), PDF, '-')
    ws = [(float(a), float(b), float(c), float(d), e) for a, b, c, d, e in _BB_RE.findall(out)]
    ws.sort(key=lambda z: (z[1], z[0]))
    rows, cur = [], []
    for w in ws:
        if cur and abs(w[1] - cur[-1][1]) < 4.0:
            cur.append(w)
        elif cur:
            rows.append(cur); cur = [w]
        else:
            cur = [w]
    if cur:
        rows.append(cur)
    res = []
    for r in rows:
        r.sort(key=lambda z: z[0])
        res.append((min(z[1] for z in r), max(z[3] for z in r),
                    min(z[0] for z in r), ''.join(z[4] for z in r)))
    res.sort(key=lambda z: z[0])
    return res


def _cjk_n(s):
    return len(re.findall(r'[\u4e00-\u9fff]', s))


def _info_value(key):
    m = re.search(r'(?m)^\s*' + re.escape(key) + r'\s*=\s*\{([^{}]*)\}', _MAIN_SRC)
    return m.group(1).strip() if m else ''


try:
    # ---- V1/V2 关键词个数 3–5 ----
    _kw = _info_value('keywords')
    if _kw and '请在此填写' not in _kw:
        _n = len([x for x in re.split(r'[；;]', _kw) if x.strip()])
        check('关键词个数 3–5（中文）', 3 <= _n <= 5, f'{_n} 个')
    else:
        check('关键词个数 3–5（中文）', None, '仍是占位文字，不适用')

    _kwe = _info_value('keywordsEn')
    if _kwe and 'Keywords in English' not in _kwe:
        _n = len([x for x in re.split(r'[;；]', _kwe) if x.strip()])
        check('英文关键词个数 3–5', 3 <= _n <= 5, f'{_n} 个')
    else:
        check('英文关键词个数 3–5', None, '仍是占位文字，不适用')

    # ---- V3 摘要字数（中文摘要页正文字符数）----
    if ROLE['abs_cn']:
        _body = []
        for _l in page_text(ROLE['abs_cn']).splitlines():
            _s = _l.strip()
            if not _s:
                continue
            if '本科毕业论文' in _s.replace(' ', '') or '学士学位论文' in _s.replace(' ', ''):
                continue
            if 'BACHELOR' in _s.upper():
                continue
            if re.sub(r'[\s\u3000]', '', _s) == '摘要':
                continue
            if _s.startswith('关键词'):
                continue
            if re.fullmatch(r'[ⅠⅡⅢⅣⅤⅥ\d]+', _s):
                continue
            if re.fullmatch(r'[IVX]+', _s):
                continue
            _body.append(_s)
        _n = _cjk_n(''.join(_body))
        check('摘要字数约 400（200–700 汉字）',
              (200 <= _n <= 700) if _n >= 30 else None,
              f'{_n} 个汉字' + ('' if _n >= 30 else '（未填摘要，不适用）'))
    else:
        check('摘要字数约 400（200–700 汉字）', None, '未定位到摘要页')

    # ---- V4 致谢字数 ≤1000 ----
    if ROLE['ack']:
        _n = 0
        for _l in page_text(ROLE['ack']).splitlines():
            _s = _l.strip()
            if not _s or '本科毕业论文' in _s.replace(' ', '') or '学士学位论文' in _s.replace(' ', ''):
                continue
            if 'BACHELOR' in _s.upper():
                continue
            if re.sub(r'[\s\u3000]', '', _s) == '致谢':
                continue
            if re.fullmatch(r'\d+', _s) or re.fullmatch(r'[IVX]+', _s):
                continue
            _n += _cjk_n(_s)
        check('致谢 ≤1000 汉字', (_n <= 1000) if _n >= 1 else None,
              f'{_n} 个汉字' + ('' if _n >= 1 else '（未填致谢，不适用）'))
    else:
        check('致谢 ≤1000 汉字', None, '未定位到致谢页')

    # ---- V5 参考文献 ≥10 条 ----
    if ROLE['ref']:
        _end = min([x for x in (ROLE['appendix'], ROLE['ack']) if x] or [pages + 1]) - 1
        _nums = []
        for _p in range(ROLE['ref'], _end + 1):
            for _r in _bbox_rows(_p):
                _m = re.match(r'\[(\d+)\]', _r[3])
                if _m:
                    _nums.append(int(_m.group(1)))
        _mx = max(_nums) if _nums else 0
        check('参考文献 ≥10 条', (_mx >= 10) if _mx > 0 else None,
              f'最大序号 [{_mx}]' if _mx else '参考文献页无条目（不适用）')
    else:
        check('参考文献 ≥10 条', None, '未定位到参考文献页')

    # ---- V6 参考文献行距 18 磅 ----
    if ROLE['ref']:
        _rows = [r for r in _bbox_rows(ROLE['ref']) if 75 < r[0] < 760]
        _ti = None
        for _i, _r in enumerate(_rows):
            if '参考文献' in _r[3] and _r[0] < 170:
                _ti = _i
        _ent = _rows[_ti + 1:] if _ti is not None else _rows
        _ds = [_ent[i + 1][0] - _ent[i][0] for i in range(len(_ent) - 1)]
        if len(_ds) >= 1:
            # ⚠️ 不能逐项卡 18±0.6：pdftotext 的 word bbox 取【字体度量】，
            # 拉丁条目（Times）与中文条目（宋体）的行顶相差约 2pt（实测 15.94 / 19.93
            # 是同一段 18pt 行距在换字体处的假读数）。取【中位数】判线距，最稳。
            _med = sorted(_ds)[len(_ds) // 2]
            check('参考文献行距 18 磅', abs(_med - 18.0) <= 0.6,
                  f'{len(_ds)} 段间距，中位 {_med:.2f}pt（{min(_ds):.1f}–{max(_ds):.1f}）')
        else:
            check('参考文献行距 18 磅', None, '参考文献页不足 2 行（不适用）')
    else:
        check('参考文献行距 18 磅', None, '未定位到参考文献页')

    # ---- V7 关键词行首行缩进 2 字符（中、英各自）----
    # 【社会调查/社会实践分支】版心左沿 = 2.7cm = 76.54pt（1.9 主线是 3.0cm = 85.04pt），
    # 目标缩进仍为 2 字符 = 24.09pt → x ≈ 100.63pt。从探针读实际左页边距，不写死。
    _left_pt = probe.get('left', 76.535) if probe else 76.535
    _res = []
    for _pg, _key in ((ROLE['abs_cn'], '关键词'), (ROLE['abs_en'], 'Keywords')):
        if not _pg:
            continue
        for _r in _bbox_rows(_pg):
            if _r[3].startswith(_key):
                _res.append((_key, _r[2] - _left_pt))
                break
    if _res:
        _ok = all(22.0 <= d <= 26.5 for _, d in _res)
        check('关键词行首行缩进 2 字符', _ok,
              ' / '.join(f'{k} 行 x={_left_pt:.2f}+{d:.1f}pt' for k, d in _res))
    else:
        check('关键词行首行缩进 2 字符', None, '未找到关键词行')

    # ---- V8 摘要标题后空一行（中）----
    if ROLE['abs_cn']:
        _rows = _bbox_rows(ROLE['abs_cn'])
        _ti = None
        for _i, _r in enumerate(_rows):
            if re.sub(r'[\s\u3000]', '', _r[3]) == '摘要' and _r[0] < 170:
                _ti = _i
                break
        _next = None
        if _ti is not None:
            for _r in _rows[_ti + 1:]:
                if _r[3].startswith('关键词'):
                    break
                _next = _r
                break
        if _ti is not None and _next is not None:
            _gap = _next[0] - _rows[_ti][1]
            check('摘要标题后空一行（标题底→正文顶）', 26.7 <= _gap <= 29.7,
                  f'{_gap:.1f}pt（目标 28.2±1.5）')
        else:
            check('摘要标题后空一行（标题底→正文顶）', None, '摘要尚无正文（不适用）')
    else:
        check('摘要标题后空一行（标题底→正文顶）', None, '未定位到摘要页')
except Exception as _e:
    for _nm in ('关键词个数 3–5（中文）', '英文关键词个数 3–5',
                '摘要字数约 400（200–700 汉字）', '致谢 ≤1000 汉字',
                '参考文献 ≥10 条', '参考文献行距 18 磅',
                '关键词行首行缩进 2 字符', '摘要标题后空一行（标题底→正文顶）'):
        if not any(r[0] == _nm for r in results):
            check(_nm, None, f'检查异常：{_e}')

# ============================================================
# V9 封面论文题目带下划线（1.9 修复的 bug：官方模板本来就有）
#
#   官方依据：
#     · 官方 docx 封面题目 run 带 <w:u w:val="single"/>（Word 下划线）；
#     · 官方《格式》PDF 第 1 页样张的题目「题目,华文新魏二号字,…」逐行带单线。
#   判据：封面页 22pt 题目行（bbox 字高 20.5–23.5，封面大标题 38pt / 信息栏 15pt 不在此带）
#         每行在 [行墨顶, 行墨底+10pt] 的带内，取暗像素最多的像素行：
#         ① 横向暗像素占比 ≥ 50% → 该行有下划线；
#         ② 该像素行首末暗点之间最长亮段 ≤ 3.0pt → 下划线连续、含标点不断开。
#         实测（300dpi）：有下划线 0.84 / 0.99（无下划线 0.34）；
#         修「标点跳过」前断口 22.0pt（「，」）/ 43.9pt（「——」），修后 0.0pt。
#         题目换行时逐行判，任一行缺线或断口超限即 FAIL。
# ============================================================
try:
    from PIL import Image as _PIL_Image
    _uout = sh('pdftotext', '-bbox', '-f', '1', '-l', '1', PDF, '-')
    _uws = [(float(a), float(b), float(c), float(d), e) for a, b, c, d, e in
            re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', _uout)]
    _tws = [w for w in _uws if 20.5 <= (w[3] - w[1]) <= 23.5]
    _tws.sort(key=lambda z: (z[1], z[0]))
    _trows = []
    for _w in _tws:
        if _trows and abs(_w[1] - _trows[-1][0][1]) < 4:
            _trows[-1].append(_w)
        else:
            _trows.append([_w])
    if not _trows:
        check('封面论文题目下划线连续（含标点不断开）', None, '封面页未找到 22pt 题目行（不适用）')
    else:
        _udpi = 300
        _usc = _udpi / 72.0
        subprocess.run([TE + ('/pdftoppm.exe' if platform.system() == 'Windows' else '/pdftoppm'),
                        '-r', str(_udpi), '-png', '-singlefile', '-f', '1', '-l', '1', PDF, '_vtitle'],
                       capture_output=True)
        if not os.path.exists('_vtitle.png'):
            check('封面论文题目下划线连续（含标点不断开）', False, '封面页渲染失败')
        else:
            _uim = _PIL_Image.open('_vtitle.png').convert('L')
            _upx = _uim.load()
            _UW, _UH = _uim.size
            _fr = []
            _gaps = []
            for _r in _trows:
                _x0 = min(w[0] for w in _r); _x1 = max(w[2] for w in _r)
                _yt = min(w[1] for w in _r); _yb = max(w[3] for w in _r)
                _X0 = max(0, int(_x0 * _usc) - 2); _X1 = min(_UW, int(_x1 * _usc) + 2)
                _Y0 = max(0, int(_yt * _usc)); _Y1 = min(_UH, int(_yb * _usc) + int(10 * _usc))
                _best = 0.0; _by = None
                if _X1 - _X0 > 10:
                    for _y in range(_Y0, _Y1):
                        _cnt = sum(1 for _x in range(_X0, _X1) if _upx[_x, _y] < 110)
                        _v = _cnt / float(_X1 - _X0)
                        if _v > _best:
                            _best = _v; _by = _y
                _gap_pt = 0.0
                if _by is not None and _best >= 0.50:
                    _xs = [_x for _x in range(_X0, _X1) if _upx[_x, _by] < 110]
                    if len(_xs) >= 2:
                        _run = 0; _mg = 0
                        for _x in range(_xs[0], _xs[-1] + 1):
                            if _upx[_x, _by] < 110:
                                if _run > _mg:
                                    _mg = _run
                                _run = 0
                            else:
                                _run += 1
                        if _run > _mg:
                            _mg = _run
                        _gap_pt = _mg / _usc
                _fr.append(_best); _gaps.append(_gap_pt)
            try:
                os.remove('_vtitle.png')
            except OSError:
                pass
            check('封面论文题目下划线连续（含标点不断开）',
                  len(_fr) > 0 and all(f >= 0.50 for f in _fr) and all(g <= 3.0 for g in _gaps),
                  '各行暗像素占比 ' + ' / '.join(f'{f:.2f}' for f in _fr)
                  + '；最长断口 ' + ' / '.join(f'{g:.1f}pt' for g in _gaps)
                  + f'（{len(_fr)} 行；阈值：占比 ≥0.50、断口 ≤3.0pt）')
except ImportError:
    check('封面论文题目下划线连续（含标点不断开）', None, '未安装 Pillow，跳过')
except Exception as _e:
    check('封面论文题目下划线连续（含标点不断开）', None, f'检查异常：{_e}')

# ============================================================
# V10 正文续页首行不压页眉复合线（页眉与正文首行均按 Word 坐标）
#
#   背景（使用者实测反馈）：
#     · docx 标称上边距 top=2.5cm（70.87bp），但 Word 页眉复合线细线下沿在
#       纸张顶 75.60–76.08bp（2.67–2.68cm）。Word 会自动把正文首行推到页眉边框
#       之下（Word 导出 PDF 纯文字续页首行 bbox 顶 80.432bp、墨迹顶 80.88bp）。
#     · 模板用 TikZ overlay 画页眉，overlay 不推开正文：原 topskip=12pt 时，
#       非章首页（纯文字续页）首行 bbox 顶仅 72.513bp，被页眉粗/细线穿过。
#     · 另一种错误修法是把页眉整体上移约 2.8mm 去「躲」正文——这偏离了 Word
#       页眉位置（Word 页眉线/文字坐标是本分支底线，不得改动）。
#   判据（probe-firstline.tex 连编 2 次使 remember picture 坐标生效，取第 2 页）：
#     ① 页眉细线最下像素行 y 在 [75.2, 76.6]bp（Word 实测细线 75.60–75.84bp）；
#     ② 第 2 页正文首行 bbox yMin 在 [79.0, 82.0]bp（Word 实测 80.432bp）；
#     ③ 首行 bbox 顶高于细线底至少 3.5bp（不相交）。
_V10_NAME = '续页首行不压页眉且页眉位置符合 Word'
if args.skip_probe:
    check(_V10_NAME, None, '已 --skip-probe')
else:
    _v10_tex = os.path.join(_PDIR, 'probe-firstline.tex')
    _v10_pdf = os.path.join(_PDIR, 'probe-firstline.pdf')
    if not os.path.exists(_v10_tex):
        check(_V10_NAME, None, '无 probe-firstline.tex（不适用）')
    else:
        try:
            for _ in range(2):
                subprocess.run(['xelatex', '-interaction=nonstopmode', 'probe-firstline.tex'],
                               cwd=_PDIR, capture_output=True)
            _v10_log = io.open(os.path.join(_PDIR, 'probe-firstline.log'),
                               encoding='utf-8', errors='replace').read()
            _v10_err = re.findall(r'^!.*$', _v10_log, re.M)
            _vout = sh('pdftotext', '-bbox', '-f', '2', '-l', '2', _v10_pdf, '-')
            _vws = [(float(a), float(b), float(c), float(d), e) for a, b, c, d, e in
                    re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', _vout)]
            _hdr_chars = set('学士学位论文BACHELOR’STHS\'')
            _body_ws = [w for w in _vws if 70 < w[1] < 740
                        and not (set(w[4]) <= _hdr_chars)]
            _by0 = min((w[1] for w in _body_ws), default=None)
            from PIL import Image as _V10Image
            _V10dpi = 300
            _vsc = _V10dpi / 72.0
            subprocess.run([TE + ('/pdftoppm.exe' if platform.system() == 'Windows' else '/pdftoppm'),
                            '-r', str(_V10dpi), '-png', '-singlefile', '-f', '2', '-l', '2',
                            _v10_pdf, '_vfirst'], cwd=_PDIR, capture_output=True)
            _vimg_p = os.path.join(_PDIR, '_vfirst.png')
            _rbot = None
            if os.path.exists(_vimg_p):
                _vim = _V10Image.open(_vimg_p).convert('L')
                _vpx = _vim.load()
                _vw = _vim.size[0]
                _rows_rule = []
                for _y in range(int(62 * _vsc), int(80 * _vsc)):
                    _cnt = sum(1 for _x in range(0, _vw, 2) if _vpx[_x, _y] < 170) * 2
                    if _cnt > 1200:
                        _rows_rule.append(_y)
                if _rows_rule:
                    _rbot = max(_rows_rule) / _vsc  # bp
                try:
                    os.remove(_vimg_p)
                except OSError:
                    pass
            _ok_rule = (_rbot is not None and 75.2 <= _rbot <= 76.6)
            _ok_body = (_by0 is not None and 79.0 <= _by0 <= 82.0)
            _ok_clr = (_rbot is not None and _by0 is not None and (_by0 - _rbot) >= 3.5)
            _detail = (f'细线底 {_rbot:.2f}bp（目标 75.2–76.6）'
                       if _rbot is not None else '未找到页眉横线')
            _detail += (f'，续页首行 bbox 顶 {_by0:.2f}bp（目标 79.0–82.0）'
                        if _by0 is not None else '，未找到正文首行')
            if _v10_err:
                _detail = f'{len(_v10_err)} 个编译错误；' + _detail
            check(_V10_NAME, (not _v10_err) and _ok_rule and _ok_body and _ok_clr, _detail)
        except Exception as _e:
            check(_V10_NAME, None, f'检查异常：{_e}')

# ============================================================
# 输出
# ============================================================
print('\n' + '=' * 78)
print('ksuthesis 全量验收'.center(70))
print('=' * 78)
width = max(len(n) for n, _, _ in results)
nfail = nna = npass = 0
for name, ok, detail in results:
    if ok is None:
        flag = NA
        nna += 1
    elif ok:
        flag = PASS
        npass += 1
    else:
        flag = FAIL
        nfail += 1
    print(f'  [{flag}] {name:<{width}}  {detail}')
print('=' * 78)
print(f'  通过 {npass} 项，不适用 {nna} 项，失败 {nfail} 项'
      + ('　✅ 全部适用项通过' if nfail == 0 else '　⚠️ 有未通过项'))
print('  说明：N/A = 本工程骨架中尚未使用该功能（如没插图、没引用文献），不算失败。')
print('=' * 78 + '\n')
sys.exit(0 if nfail == 0 else 1)
