# Linux AT-SPI Automation Patterns

**Use when:** driving Linux apps on Wayland (niri, sway, Hyprland, GNOME/KDE Wayland) where X11/XWayland is unavailable or unreliable, and you need to click, type, or read UI state via the AT-SPI accessibility tree using the `mcp__computer_use_linux__*` MCP tools.

**Not for:** web page content (use `browser_exec`), file edits (use `read_file`/`write_file`), shell commands (use `terminal`), or macOS/Windows.

Reference for driving Linux apps via the `mcp__computer_use_linux__*` MCP tools (AT-SPI accessibility tree).

## Core principle: use element indices, not coordinates

**AT-SPI coordinates are window-relative** — the tree's `bounds` have (0,0) at the window frame, NOT absolute screen coordinates. On multi-monitor setups (eDP1 + HDMI, niri workspaces), the window's absolute position is UNKNOWN to the tool. Coordinate clicks will land on the wrong monitor.

**Use element indices via `perform_action` instead:**

```python
# 1. Get fresh accessibility tree for target window
get_app_state(window_id=WINDOW_ID)

# 2. Search for element indices
get_tree_page(query="discount", tree_path=PATH)
# → returns nodes with stable `index` (e.g., 247 for entry, 248 for button)

# 3. Activate entry field (focuses via AT-SPI, not pixel click)
perform_action(action="activate", element_index=247)

# 4. Clear field (React inputs need explicit clear)
type_text(text="<ctrl>a<backspace>")

# 5. Type new value
type_text(text="FRACTION15")

# 6. Press button via AT-SPI
perform_action(action="press", element_index=248)
```

## Why this works

- `perform_action` targets the accessibility object directly — monitor position irrelevant
- Element indices are stable within a single tree snapshot
- Re-query tree after each state change to get fresh indices
- `activate` on an entry field = focus + caret placement; `press` on button = click

## Window focus on niri/Wayland

Focus can bounce back to previously focused window after `activate_window`.

**Pattern:**
```python
activate_window(window_id=TARGET)
list_windows()  # verify "focused": true
# if false, re-activate
get_app_state(window_id=TARGET)  # also confirms focus via "focused": true in window_context
```

Always verify before any input action.

## React input fields

React-controlled inputs often don't expose value changes through AT-SPI (tree shows stale cached value).

- Trust the action was sent; don't rely on tree text content for verification
- Always clear with `Ctrl+a` then `BackSpace` before typing
- Use `press_key` for actual key events — `type_text` sends literal text like "<ctrl>a<backspace>" instead of interpreting it
- **Clear pattern**: `press_key(key="Ctrl+a")` → `press_key(key="BackSpace")` → `type_text(text="NEW_VALUE")`
- **press_key vs type_text**: `press_key` sends real key events via ydotool (works for modifiers like Ctrl+a); `type_text` sends literal Unicode text via wtype (use only for the actual value, not control sequences)

## When to use browser_exec instead of AT-SPI for web forms

For web page content (checkout pages, discount fields, form inputs), **browser_exec is more reliable than AT-SPI**:

- AT-SPI reads the accessibility tree which caches stale React state
- browser_exec drives a headless Chromium via CDP — direct DOM access
- Use `js()` to set input values directly: `document.getElementById('id').value = 'CODE'; dispatchEvent(new Event('input', {bubbles: true}))`
- Click buttons via `js("document.querySelectorAll('button').forEach(b => { if(b.textContent.toLowerCase().includes('apply')) b.click(); })")`
- Wait for state changes with `wait_for_load()` and verify via `js('document.body.innerText')`

**Pattern**: Use AT-SPI for native desktop apps; browser_exec for web page DOM interaction.

## Checkout session handling

E-commerce checkout sessions expire quickly (often 5-15 minutes).

- Always re-navigate to the checkout URL before testing codes
- Verify page loaded: check for expected product name / total price in `js('document.body.innerText')`
- If page shows error state ("problem with checkout"), refresh and wait for fresh session
- Test one code to confirm error validation works before batch testing

## Discount code validation patterns

Many e-commerce sites accept codes without validation error but don't apply discount if:

- Product is already on sale / discounted
- Minimum order value not met
- Code is user-specific (loyalty, welcome, email-bound)
- Cart contains excluded items

**Verify actual discount applied** by checking:
```python
page_text = js('document.body.innerText')
if 'Total\n1 item\nINR' in page_text:
    total_match = re.search(r'Total\n1 item\nINR\n(₹[\d,]+\.?\d*)', page_text)
    discount_match = re.search(r'Discount\n(₹[\d,]+\.?\d*)', page_text)
    total = total_match.group(1) if total_match else '?'
    discount = discount_match.group(1) if discount_match else '₹0.00'
    if total != original_total:
        print(f'DISCOUNT APPLIED: {total}, Discount: {discount}')
```

Don't trust "code accepted" (no error) = discount applied.

## Tool reference

| Tool | Purpose |
|------|---------|
| `list_windows` | List all windows with focus state, workspace, PID |
| `activate_window` | Focus a window by window_id |
| `get_app_state` | Get AT-SPI tree for a window (scoped to window_id) |
| `get_tree_page` | Search/filter tree nodes by query (name, role, text) |
| `perform_action` | Invoke AT-SPI action on element_index: `activate`, `press`, `clickAncestor` |
| `type_text` | Send keystrokes via wtype (Wayland virtual keyboard) — **sends literal text, does NOT interpret `<ctrl>a` etc.** |
| `press_key` | Send actual key events via ydotool (e.g., `Ctrl+a`, `BackSpace`, `Return`) |
| `click` | Absolute screen coordinate click (AVOID on multi-monitor) |
| `screenshot` | Capture window (requires window bounds — often fails) |

## Common pitfalls

| Pitfall | Fix |
|---------|-----|
| Click coordinates from tree bounds land on wrong monitor | Use `perform_action` with element indices |
| Window focus reverts after activate | Verify with `list_windows`, re-activate if needed |
| Typed text appends instead of replaces | Clear with `<ctrl>a<backspace>` first |
| AT-SPI tree shows old value after typing | Tree caches React state; trust action was sent |
| Element index stale after state change | Re-query tree with `get_app_state` after each action |

## Example: discount code entry

```python
# Window verified focused
activate_window(window_id=218)
list_windows()  # confirms focused: true

# Get tree, find discount elements
get_app_state(window_id=218)
get_tree_page(query="discount", tree_path=PATH)
# → entry index=247, button index=248

# Clear + type + apply
perform_action(action="activate", element_index=247)
press_key(key="Ctrl+a")
press_key(key="BackSpace")
type_text(text="FRACTION15")
perform_action(action="press", element_index=248)
```