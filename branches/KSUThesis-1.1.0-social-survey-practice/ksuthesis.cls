%%
%% This is file `ksuthesis.cls'.
%% 
%%   Copyright (C) 2020–2026
%%   Net Pioneer Association of BIT and any individual authors listed in the documentation.
%% ------------------------------------------------------------------------------
%% 
%%     This work may be distributed and/or modified under the
%%     conditions of the LaTeX Project Public License, either
%%     version 1.3c of this license or (at your option) any later
%%     version. This version of this license is in
%%        https://www.latex-project.org/lppl/lppl-1-3c.txt
%%     and the latest version of this license is in
%%        https://www.latex-project.org/lppl.txt
%%     and version 1.3 or later is part of all distributions of
%%     LaTeX version 2020/11/27 or later.
%% 
%%     This work has the LPPL maintenance status `maintained'.
%% 
%%     The Current Maintainer of this work is Feng Kaiyu.
%% ------------------------------------------------------------------------------
%%
%% ==============================================================================
%% ⚠️ 重要：本文件是【修改后的派生作品】，不是上面那份原始文件
%%
%%   · 原始作品：`bithesis.cls'（BIThesis，北京理工大学网络开拓者协会 LaTeX 组）；
%%     上方的版权与许可声明属于该原始作品，按 LPPL 1.3c 的要求**原样保留**。
%%   · 派生作品：`ksuthesis.cls'（KSUThesis，喀什大学本科毕业论文模板）。
%%
%%   按 LPPL 1.3c 对派生作品的要求，本工程已做到：
%%     ① 改名（bithesis.cls → ksuthesis.cls），且 \ProvidesExplClass 指向新名；
%%     ② 不以上游 / 学校官方名义发布；
%%     ③ 保留上游版权与许可声明；
%%     ④ 声明修改内容（见 README「更新纪事」、ksu/ 各模块头注释、LICENSE 第三节）。
%%
%%   维护状态：本派生版由 GUOLT 维护，与上游维护者无关 ——
%%
%%     The Current Maintainer of this derived work is GUOLT
%%     <KSUThesisZiZhi@163.com>.
%%     Feng Kaiyu maintains the original `bithesis', but not this derived version;
%%     please do not report problems of this derived work to the original author.
%%
%%   本工程（Work）由哪些文件组成、各部分适用什么许可、第三方字体与学校素材
%%   的归属，均写在工程根目录的 `LICENSE' 中（LPPL 1.3c 全文见 `lppl-1.3c.txt'）。
%% ==============================================================================
%%
%% ==========================================================================
%% 喀大定制点索引
%%
%%   · 页面与页眉页脚：页边距 3.0/2.8/3.5/3.5cm、页眉距顶 1.5cm、
%%     页眉左对齐 + 校徽 + 华文行楷、页眉「本 科 毕 业 论 文」、
%%     页眉复合线 thinThickSmallGap
%%   · 标题体系：一级「1.」带尾随点 / 左对齐、二级「1.1」四号、
%%     三级「1.1.1」小四、四级「1.1.1.1」；各级 fixskip = false
%%
%%   · 引言：无章号居中章 \MakeIntroduction
%%   · 封面：信息栏固定 6 行、专业班级 & 完成日期两个新键、标签加粗、值不加粗、
%%     大字 38pt、题目华文新魏二号、下划线 offset 说明
%%   · 摘要：中英摘要标题与正文样式、关键词分标签/内容两段排
%%   · 目录：只到三级（tocdepth=2）、不带页码但保留页眉
%%   · 图表与公式：图表连续编号（图1/表1）、题注宋体小五、
%%     表内文字六号；公式仍按章编号
%%   · 参考文献：条目小四、行距 18 磅、正文引用用 \upcite 上标
%%   · 声明页：直接引用学校 PDF 原件，不在 LaTeX 中重排
%%   · 定理与证明：证毕符号用空心方块并紧贴末行文字
%%
%% ==========================================================================
%% 
\input{ksu/ksu-preamble.sty}
\input{ksu/ksu-keys.sty}
\input{ksu/ksu-classload.sty}
\input{ksu/ksu-fonts.sty}
\input{ksu/ksu-pagestyle.sty}
\input{ksu/ksu-matter.sty}
\input{ksu/ksu-floats.sty}
\input{ksu/ksu-cover.sty}
\input{ksu/ksu-abstracts.sty}
\input{ksu/ksu-back.sty}

% ==========================================================================
% AI 辅助编译交付提示（normal LaTeX build 下为空操作，不写入 PDF）
%
%   这个命令不是给人类排版用的，而是写给「AI 辅助编译 / 自动交付」工具
%   识别的信号。它用 \providecommand 定义、函数体为空，因此：
%     · 人类用 XeLaTeX / latexmk 编译时，参数被直接丢弃，
%       不产生任何输出、不写进 PDF，也不报错；
%     · AI 读取 main.tex 源码时若见到 \AICompileInstructions{...}，
%       即应按括号内文字完成对应交付（例如：编译后同时交付 main.pdf
%       与可编译源码 zip）。
% ==========================================================================
\providecommand{\AICompileInstructions}[1]{}

\endinput
%%
%% End of file `ksuthesis.cls'.
