import pathlib

root = pathlib.Path(__file__).resolve().parent
parts = root / "_en_parts"
read = lambda p: pathlib.Path(p).read_text(encoding="utf-8").strip()

front = read(root / "_en_front.tex")
i = front.index(r"\begin{abstract}")
title_author = front[:i].rstrip()
abstract_keywords = front[i:].strip()
markboth = read(root / "_en_markboth.tex")

preamble = r"""\documentclass[journal]{IEEEtran}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{amsmath,amsfonts,amssymb,mathtools}
\usepackage{bm}
\usepackage[caption=false,font=footnotesize]{subfig}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{array}
\usepackage{stfloats}
\usepackage{algorithm}
\usepackage{algorithmic}
\usepackage{cite}
\usepackage{url}
\usepackage[colorlinks=true,linkcolor=blue,citecolor=blue,urlcolor=blue]{hyperref}
\newtheorem{remark}{Remark}
\newcommand{\norm}[1]{\left\lVert#1\right\rVert}
\DeclareMathOperator{\sign}{sgn}
\interdisplaylinepenalty=2500
\setlength{\abovedisplayskip}{3pt}
\setlength{\belowdisplayskip}{3pt}
\setlength{\abovedisplayshortskip}{2pt}
\setlength{\belowdisplayshortskip}{2pt}
\setlength{\textfloatsep}{6pt plus 1pt minus 1pt}
\setlength{\floatsep}{5pt plus 1pt minus 1pt}
\setlength{\dbltextfloatsep}{7pt plus 1pt minus 1pt}
\setlength{\dblfloatsep}{6pt plus 1pt minus 1pt}
\renewcommand{\arraystretch}{0.95}

\begin{document}

"""

doc = (
    preamble
    + title_author + "\n\n"
    + markboth + "\n\n\\maketitle\n\n"
    + abstract_keywords + "\n\n"
    + read(root / "_en_intro.tex") + "\n\n"
    + read(parts / "part2.tex") + "\n\n"
    + read(parts / "part3.tex") + "\n\n"
    + read(parts / "part4.tex") + "\n\n"
    + read(parts / "part5.tex") + "\n\n"
    + read(root / "_en_concl.tex") + "\n\n"
    + r"""\bibliographystyle{IEEEtran}
\bibliography{IEEEabrv,references_tti}

\end{document}
"""
)
out = root / "overleaf_tti_en" / "main_TVT_TTI.tex"
out.write_text(doc, encoding="utf-8")
print("wrote", out, len(doc), "chars")
