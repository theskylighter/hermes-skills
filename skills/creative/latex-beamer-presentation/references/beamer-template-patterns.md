# Beamer Template Extraction Patterns

## Color Definitions
```latex
\definecolor{brandblue}{RGB}{R, G, B}
\definecolor{brandyellow}{RGB}{R, G, B}
```
Extract from template's `\definecolor` calls.

## Font Setup
```latex
\usepackage[T1]{fontenc}
\usepackage[scaled=0.92]{helvet}
\renewcommand{\familydefault}{\sfdefault}
```
Check `scaled` value and font family.

## Frame Title Template
```latex
\newsavebox{\ttlbox}
\setbeamertemplate{frametitle}{%
  \vspace{0mm}%
  \sbox{\ttlbox}{\fontsize{20}{24}\selectfont\bfseries\color{brandblue}\insertframetitle}%
  \begin{center}%
    \ifdim\wd\ttlbox>\textwidth\resizebox{\textwidth}{!}{\usebox{\ttlbox}}\else\usebox{\ttlbox}\fi\par
    \vspace{0.5mm}%
    {\footnotesize\color{black!60}\insertframesubtitle\par}%
  \end{center}%
  \vspace{3mm}%
}
```
Centered, bold, colored, with subtitle support.

**Critical**: End with positive `\vspace{3mm}` (or 3–5mm), NOT negative. Negative vspace pulls body content up into the title area, causing overlap. This was a silent visual bug — LaTeX compiles but output has title overlapping first card.

## Title Page with Overlay Images
```latex
\setbeamertemplate{title page}{
    \vspace*{-0.4cm}
    \begin{center}...
    \end{center}
    \begin{tikzpicture}[remember picture,overlay]
        \node[anchor=south, yshift=0.45cm] at (current page.south)
            {\includegraphics[width=\paperwidth, height=4.2cm, keepaspectratio]{assets/logo.png}};
        \node[anchor=south, inner sep=0pt, outer sep=0pt] at (current page.south)
            {\includegraphics[width=\paperwidth, height=0.45cm]{assets/bottom_bar.png}};
        \node[anchor=south east, xshift=-0.1cm,yshift=0.02cm] at (current page.south east)
            {\textcolor{white}{\scriptsize \insertframenumber{}}};
    \end{tikzpicture}
}
```
`remember picture,overlay` is mandatory for absolute positioning.

## Bullet Style
```latex
\setbeamertemplate{itemize item}{\color{brandyellow}$\bullet$}
\setbeamertemplate{itemize subitem}{\color{brandyellow}$\bullet$}
\setbeamercolor{itemize item}{fg=brandyellow}
\setlength{\leftmargini}{1.1em}
```

## Card Styles (tcolorbox)
```latex
\tcbset{cardbase/.style={enhanced,boxrule=0pt,arc=3mm,
  left=3.5mm,right=3.5mm,top=1.8mm,bottom=1.8mm,
  colback=softblue,colframe=softblue,
  drop fuzzy shadow=black!22,fontupper=\footnotesize,before upper=\raggedright}}
\newtcolorbox{card}[1][]{cardbase,#1}
\newtcolorbox{darkcard}[1][]{cardbase,colback=brandblue,colframe=brandblue,coltext=white,#1}
\newtcolorbox{greencard}[1][]{cardbase,colback=softgreen,colframe=softgreen,#1}
\newtcolorbox{redcard}[1][]{cardbase,colback=softred,colframe=softred,#1}
```