# Obsidian Canvas File Format

Obsidian Canvas files (`.canvas`) are JSON with two top-level keys: `nodes` and `edges`.

## Node Schema

```json
{
  "id": "unique-string-id",
  "type": "text",
  "x": <number>,          // horizontal position in pixels
  "y": <number>,          // vertical position in pixels
  "width": <number>,       // node width in pixels
  "height": <number>,      // node height in pixels
  "text": "markdown content",  // USE 'text' NOT 'label' — Obsidian renders 'text' as node content; 'label' shows empty
  "color": "#hex-color",   // optional, node background color
  "file": "/absolute/path/to/file.md"  // optional, link to a file
}
```

## Edge Schema

```json
{
  "fromNode": "parent-node-id",
  "toNode": "child-node-id",
  "label": "edge label text",     // optional
  "fromEnd": "bottom",           // connector end on source: top|bottom|left|right|none
  "toEnd": "arrow"              // connector end on target: top|bottom|left|right|arrow|none
}
```

## Root Document

A canvas can have one root document shown in the read-only header area:

```json
"rootDocument": "/absolute/path/to/notebook.md"
```

## Layout Rules

- **Use absolute coordinates.** Do not use relative positioning.
- **No overlapping nodes.** Space nodes vertically with enough y-offset per branch.
- **Color-code by category.** Use consistent colors: dark blue for projects, green for skills, orange for behavioral, red for warnings/roast.
- **Root node at top center.** Branches spread downward.
- **Keep labels concise.** The canvas is a navigation aid — full content lives in the companion `.md` file.
- **Edges connect parent to child.** Use `fromNode` / `toNode` with the node `id` values. Connector ends use `fromEnd` and `toEnd` (not `fromSide`/`toSide`). Common pairings: parent bottom → child top (`fromEnd: "bottom"`, `toEnd: "top"`). When a connector should attach to a specific side, set the corresponding field; when it should attach to a named port or no connector at all, use `fromEnd: "none"` / `toEnd: "none"`.
- **Never omit edge connector fields.** An edge without `fromEnd` and `toEnd` is invisible in Obsidian. Always specify both.

## Example Minimal Canvas

```json
{
  "nodes": [
    {
      "id": "root",
      "type": "text",
      "x": 600, "y": 40,
      "width": 400, "height": 80,
      "text": "# Title\n## Subtitle",
      "color": "#1a1a2e"
    },
    {
      "id": "branch1",
      "type": "text",
      "x": 60, "y": 160,
      "width": 300, "height": 60,
      "text": "## Branch 1",
      "color": "#e94560"
    }
  ],
  "edges": [
    {"fromNode": "root", "toNode": "branch1", "label": "link", "fromEnd": "bottom", "toEnd": "top"}
  ]
}
```
