# Markdown Code Block Formatting

## Language Specifiers
Always specify language for syntax highlighting:
```cpp
// C++ code
```
```mermaid
// Mermaid diagram
```
```text
// Plain text / ASCII art
```
```bash
# Shell commands
```
```python
# Python code
```

## Empty Blocks — REMOVE
```cpp
```  ❌ Creates empty rendered block

## ASCII Art / Memory Layouts
Use `text` language:
```text
Base object:     [vptr (8)] [x (4)] [padding (4)] = 16 bytes
Derived object:  [vptr (8)] [x (4)] [padding (4)] [y (4)] [padding (4)] = 24 bytes
```

## Language Inference Rules
| Context Keywords | Language |
|-----------------|----------|
| class, int, void, std::, template, virtual, public:, private: | cpp |
| vptr, Memory Layout, Non-virtual, Base object, Derived object | text |
| sequenceDiagram, classDiagram, stateDiagram, flowchart | mermaid |
| #!, bash, shell, apt, pip | bash |
| def, import, class (Python) | python |

## Verification
```python
# Check all blocks have language
for i, m in enumerate(re.finditer(r'```', content)):
    if i % 2 == 0:  # Opening
        after = content[m.end():m.end()+20]
        lang = re.match(r'(\w*)', after).group(1)
        if not lang:
            print(f'Block {i//2} missing language')
```