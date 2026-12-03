# Reusable Card & Diagram Styles

## Card Title/Label Commands
```latex
\newcommand{\cardtitle}[1]{{\bfseries\color{brandblue}\normalsize #1\par}\vspace{1mm}}
\newcommand{\cardlabel}[1]{{\bfseries\color{labelgold}\scriptsize #1\par}\vspace{0.5mm}}
```

## Numbered Circle
```latex
\newcommand{\numcircle}[1]{\tikz[baseline=(c.base)]\node[circle,fill=brandyellow,text=brandblue,
  font=\bfseries\footnotesize,inner sep=0pt,minimum size=6.2mm](c){#1};}
```

## Principle Row (number + title + desc)
```latex
\newcommand{\principle}[3]{%
  \begin{card}[top=1.2mm,bottom=1.2mm]
    \begin{minipage}[c]{0.09\linewidth}\numcircle{#1}\end{minipage}%
    \begin{minipage}[c]{0.88\linewidth}\raggedright%
      {\bfseries\color{brandblue}\small #2}\[-0.2mm]{\scriptsize #3}%
    \end{minipage}
  \end{card}\vspace{1.6mm}}
```

## Diagram Styles (TikZ)
```latex
\tikzset{
  flowbox/.style={rounded corners=2.5mm,draw=none,fill=lavender,text=brandblue!85!black,
    align=center,minimum height=8mm,text width=2.5cm,font=\small,inner sep=4pt},
  flowarrow/.style={-{Stealth[length=2mm]},thick,draw=brandblue},
  smallbox/.style={rounded corners=2mm,draw=none,fill=lavender,text=brandblue!85!black,
    align=center,minimum height=7mm,text width=2.15cm,font=\scriptsize,inner sep=3pt},
  pill/.style={rounded corners=3.2mm,draw=none,fill=lavender,text=brandblue,
    align=center,font=\scriptsize\bfseries,inner sep=5pt,minimum height=6.5mm},
  stepcard/.style={rounded corners=3mm,draw=none,fill=softblue,
    drop shadow={shadow xshift=0.5mm,shadow yshift=-0.6mm,fill=black,opacity=0.2},
    align=left,text width=2.75cm,minimum height=2.75cm,inner sep=3mm,font=\small,anchor=north west}
}
```

## Numbered Row (for overview slides)
```latex
\newcommand{\prow}[3]{%
  \begin{minipage}[c]{0.10\linewidth}\raisebox{2.4mm}{\numcircle{#1}}\end{minipage}%
  \begin{minipage}[c]{0.88\linewidth}\raggedright
    {\bfseries\color{brandblue}\footnotesize #2}{\footnotesize : #3}%
  \end{minipage}\par\vspace{3.5mm}}
```

## Table in Card
```latex
\begin{card}[top=0.5mm,bottom=0.5mm]
  \cardtitle{Title}
  \centering\fontsize{8}{10}\selectfont
  \begin{tabular}{@{}lr@{}}
    \textbf{Item} & Value \\
    \textbf{Item} & Value \\
  \end{tabular}
\end{card}
```

## Ablation Table (compact)
```latex
\begin{card}[top=0.5mm,bottom=0.5mm]
  \cardtitle{Ablation Study}
  \centering\fontsize{7}{8.5}\selectfont
  \begin{tabular}{@{}lccc@{}}
    \toprule
    Config & R@5 & P@5 & Comp. \\
    \midrule
    Vector only & 0.61 & 0.58 & 41\% \\
    + Chronological & \textbf{0.84} & \textbf{0.79} & \textbf{92\%} \\
    \bottomrule
  \end{tabular}
\end{card}
```