# Tectonic Common Errors → Fixes

| Error Pattern | Cause | Fix |
|---|---|---|
| `Undefined control sequence \quad` | `\quad` in frametitle | Replace with `\hspace{1em}` |
| `Misplaced alignment tab character &` | `&` in frame title or TikZ node | Escape as `\&` |
| `Missing $ inserted` | `\rightarrow`, `\approx`, `%`, `_` outside math mode | Wrap in `$...$` or escape (`\%`, `\_`) |
| `Extra }, or forgotten $` | Unmatched brace or math delimiter | Check TikZ node text, table cells |
| `Bad math environment delimiter` | `$$...$$` or `\[...\]` in Beamer | Use `$...$` for inline, `\begin{equation}...\end{equation}` for display |
| `! LaTeX Error: Bad math environment delimiter` | `\begin{frame}` with `&` in title | Escape `&` in `\begin{frame}[t]{Title \& Subtitle}` |
| `Overfull \vbox (XXpt too high)` | Content exceeds frame height | Reduce `\vspace`, card `height`, `\itemsep`, font size; or add `allowframebreaks` |
| `Overfull \hbox (XXpt too wide)` | Content exceeds frame width | `\resizebox{\linewidth}{!}{table}`, smaller font, abbreviate text |
| `Overfull \vbox` on title/content boundary | Negative `\vspace` in frametitle template pulls body into title | Change `\vspace{-4.5mm}` to `\vspace{3mm}` in `\setbeamertemplate{frametitle}` |
| `Frame title overlaps body content` | Same as above — frametitle template negative vspace | Ensure frametitle ends with positive `\vspace` (3–5mm) |
| `Undefined control sequence \nomic` | `\par\nomic` missing space | `\par nomic` (space after `\par`) |
| `Argument of \frame has an extra }` | Extra `}` in card title | Remove stray `}` after `\cardtitle{...}` |
| `! Undefined control sequence. <recently read> \nomic` | Same as above |

## Debug Commands
```bash
# Compile with logs
tectonic --keep-logs presentation.tex

# Check specific line
grep -n 'pattern' presentation.tex

# View log
cat presentation.log | tail -50
```