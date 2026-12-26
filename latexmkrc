# https://mirror.ctan.org/support/latexmk/example_rcfiles/xelatex_latexmkrc
$pdf_mode = 5;
$dvi_mode = 0;
$postscript_mode = 0;

# 明确 *.bbl 由其它文件生成，可被删除。（latexmk 未能从 *.fls 检测）
$bibtex_use = 2;

# 启用 SyncTeX
$xelatex = "xelatex -synctex=1 %O %S";

# 只编译 main.tex。
# 不加这一行时，latexmk 会把目录下所有 *.tex 都当作独立文档去编译，
# 于是共享片段（如 probe.tex、chapters/*.tex）会报 "Missing \begin{document}"。
@default_files = ('main.tex');

# 默认清理掉辅助文件（latexmk -c）
$clean_ext = "bbl run.xml nav snm thm out";
