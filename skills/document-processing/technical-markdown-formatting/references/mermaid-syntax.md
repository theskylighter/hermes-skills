# Mermaid Syntax Reference

## Supported Diagram Types
- `classDiagram` — Class diagrams
- `sequenceDiagram` — Sequence diagrams  
- `stateDiagram-v2` — State machine diagrams
- `flowchart` / `graph` — Flowcharts
- `erDiagram` — Entity relationship
- `journey` — User journey
- `gantt` — Gantt charts
- `pie` — Pie charts
- `gitGraph` — Git graphs

## NOT Supported
- `useCaseDiagram` — Use classDiagram with `<<actor>>` stereotypes instead
- `componentDiagram` — Use classDiagram
- `deploymentDiagram` — Use classDiagram

## Note Syntax
```mermaid
# Single-line (NO space before colon)
note right of ClassName: This is a note

# Multi-line (preferred for longer notes)
note right of ClassName
    Line 1 of note
    Line 2 of note
end note
```

## State Diagram
- No `(alt)` syntax — use separate transitions:
```mermaid
stateDiagram-v2
    State1 --> State2 : Input A
    State1 --> State3 : Input B  # Not: Input A (alt)
```

## Class Diagram Relationships
| Notation | Meaning |
|----------|---------|
| `--` | Association |
| `-->` | Directed Association |
| `*--` | Composition (filled diamond) |
| `o--` | Aggregation (hollow diamond) |
| `<|--` | Generalization (inheritance) |
| `<|..` | Realization (interface) |
| `..>` | Dependency |
| `..|>` | Template Binding |

## Common Patterns
```mermaid
classDiagram
    class ActorName {
        <<actor>>
    }
    class InterfaceName {
        <<interface>>
    }
```