# Custom Backgrounds & Logos on Every Frame

## Background Pattern (TikZ in `\usebackgroundtemplate`)
```latex
\usebackgroundtemplate{%
  \begin{tikzpicture}[remember picture,overlay]
    \fill[gray!8] (current page.south west) rectangle (current page.north east);
    \fill[mnitblue!12, opacity=0.6] 
      (current page.north west) -- 
      (current page.north east) -- 
      ([xshift=-3cm]current page.south east) -- 
      ([xshift=-3cm]current page.south west) -- cycle;
    \fill[mnityellow!15, opacity=0.6]
      ([xshift=3cm]current page.north west) -- 
      ([xshift=3cm]current page.north east) -- 
      (current page.south east) -- 
      (current page.south west) -- cycle;
  \end{tikzpicture}%
}
```
- Use `current page` anchors for full-page coverage
- Layer with opacity for subtle effect behind content
- Define colors in preamble so they're reusable

## Logo on Every Frame (via `\addtobeamertemplate{frametitle}`)
```latex
\addtobeamertemplate{frametitle}{}{%
  \begin{tikzpicture}[remember picture,overlay]
    \node[anchor=north east, xshift=-0.5cm, yshift=-0.3cm] at (current page.north east)
      {\includegraphics[height=1.1cm]{presentation_assets/mnit_emblem.png}};
  \end{tikzpicture}%
}
```
- Appends to existing frametitle template (doesn't replace it)
- Uses `current page.north east` anchor for consistent top-right placement
- Adjust `xshift`/`yshift` for margin from edge

## Watermark on Content Pages Only (Conditional)
```latex
% In frametitle template:
\ifnum\value{framenumber}>1%
  \ifnum\value{framenumber}<14%
    \begin{tikzpicture}[remember picture,overlay]
      \node[anchor=center, opacity=0.06] at (current page.center)
        {\includegraphics[width=0.55\paperwidth]{presentation_assets/watermark.png}};
    \end{tikzpicture}%
  \fi%
\fi%
```
- Conditional on frame number (skip title page and closing page)
- Low opacity (0.06) for subtle watermark effect
- Centered on page

## Title Page Logo Positioning (User Preference)
- **MNIT logo**: `yshift=0.45cm`, `height=4.2cm` (large, prominent)
- **Bottom bar**: `height=0.45cm` (thin accent line)
- User explicitly restored this after template used smaller logo/thicker bar

## Footline Template (Bottom Bar + Page Number on ALL Pages)
```latex
\setbeamertemplate{footline}
{
    \begin{tikzpicture}[remember picture,overlay]
        % Bottom bar on all pages
        \node[anchor=south, inner sep=0pt, outer sep=0pt] at (current page.south)
            {\includegraphics[width=\paperwidth, height=0.45cm]{presentation_assets/bottom_bar.png}};
        % Page number bottom right
        \node[anchor=south east, xshift=-0.1cm,yshift=0.02cm] at (current page.south east)
            {\textcolor{white}{\scriptsize \insertframenumber{}}};
    \end{tikzpicture}
}
```
- Bottom bar on ALL pages (including title page)
- White page number bottom right
- Matches reference template exactly

## Title Page Template (User's Preferred Layout)
```latex
\setbeamertemplate{title page}{
    \vspace*{-0.4cm}
    \begin{center}
        {\fontsize{26}{32}\selectfont \textcolor{mnitblue}{\textbf{Training Seminar}}}\[0.1cm]
        {\fontsize{16}{20}\selectfont \textcolor{mnitblue}{\textbf{for Summer Internship 2026}}}\[0.3cm]
        {\fontsize{12}{14}\selectfont \textcolor{mnitblue}{\textbf{by}}}\[0.05cm]
        {\fontsize{15}{18}\selectfont \textcolor{mnitblue}{\textbf{Shivam Singh (2023UAI1819)}}}\[0.1cm]
        {\fontsize{10}{12}\selectfont \textcolor{mnitblue}{\textbf{Indian Oil Corporation Limited (IOCL) \\quad |\\quad Mathura Refinery \\quad |\\quad June--July 2026 (6 weeks)}}}
    \end{center}
    \begin{tikzpicture}[remember picture,overlay]
        \node[anchor=south, yshift=0.45cm] at (current page.south)
            {\includegraphics[width=\paperwidth, height=4.2cm, keepaspectratio]{presentation_assets/mnit.png}};
        \node[anchor=south, inner sep=0pt, outer sep=0pt] at (current page.south)
            {\includegraphics[width=\paperwidth, height=0.45cm]{presentation_assets/bottom_bar.png}};
        \node[anchor=south east, xshift=-0.1cm,yshift=0.02cm] at (current page.south east)
            {\textcolor{white}{\scriptsize \insertframenumber{}}};
    \end{tikzpicture}
}
```
- Large MNIT logo (`yshift=0.45cm`, `height=4.2cm`)
- Thin bottom bar (`height=0.45cm`)
- Page number on title page too
- Matches reference template exactly (user explicitly preferred this over template's smaller logo)