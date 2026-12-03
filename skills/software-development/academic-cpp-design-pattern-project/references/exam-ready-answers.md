# Exam-Ready Answers Structure

Template for creating exam-ready answer documents for OOAD/Design Pattern courses.

## Format

Each answer follows this structure:

```markdown
### Q{N}: {Question Text} ({Exam Type} {Year})

**Answer:** **{Option}** ✓

**Theory:** {2-4 sentences explaining the concept, with code example if applicable}

```cpp
// Code example if applicable
```

**Mermaid Diagram** (if applicable):
```mermaid
{diagram}
```

**Verification:** [Link to official source]
```

## Required Elements

1. **Clear answer** — State the correct option/answer first
2. **Theory explanation** — 2-4 sentences, not just one-liner
3. **Code example** — Minimal, compilable C++17 snippet
4. **Mermaid diagram** — Where visual helps (class diagrams, sequences, state machines)
5. **Verification link** — cppreference, Refactoring.Guru, UML spec, GoF patterns

## Question Categories & Templates

### C++ Fundamentals
- Preprocessor directives (`#ifndef`, `#pragma once`)
- Lambda capture modes
- Operators that cannot be overloaded (`::`, `.`, `.*`, `?:`)
- Access specifiers (`.`, `->`)

### Classes & Memory
- Delegating constructors (C++11+)
- Multiple destructors → compile error
- Rule of Three/Five / Rule of Zero
- Shallow vs deep copy

### Inheritance & Access Control
- Protected/private inheritance access matrix
- Diamond problem + virtual inheritance
- Ambiguity resolution (`Base::member`)
- Abstract class creation (pure virtual)

### Polymorphism & Virtual Functions
- Static vs dynamic binding table
- Virtual function mechanism
- Pure virtual syntax + rules
- Virtual destructor requirement
- Base→Derived pointer danger

### Operator Overloading & Type Conversions
- Binary operator (`operator+`) example
- Prefix vs postfix increment (`operator++` vs `operator++(int)`)
- Three conversion directions table

### UML Diagrams
- Illegal relationship combinations
- Multiplicity notations
- Activity/Sequence/State diagrams (Mermaid)
- Class diagram notations

### Design Patterns (GoF)
- Strategy: Context + Strategy interface + Concrete strategies
- Observer: Subject/Observer interfaces + notification flow
- Factory Method: Creator hierarchy + Product hierarchy
- Adapter: Target/Adaptee/Adapter (object adapter preferred)
- Decorator: Component/ConcreteComponent/Decorator hierarchy
- Proxy: Subject/RealSubject/Proxy
- Singleton, Abstract Factory, Prototype

### GRASP & SOLID
- Polymorphism for OCP
- GRASP violations identification
- LSP violation scenarios
- High vs loose coupling
- DIP: "Program to an interface"

### Class Relationships
- Association vs Aggregation vs Composition spectrum
- Statement → Relationship mapping
- UML notation for each

### Code Analysis
- Pure virtual with body errors
- EBook/Book inheritance errors
- AbstractSort design
- Base→Derived cast danger

## Verification Sources

| Topic | Primary Source |
|-------|----------------||
| C++ Standard | [cppreference.com](https://en.cppreference.com) |
| Design Patterns | [Refactoring.Guru](https://refactoring.guru/design-patterns) |
| UML Specification | [OMG UML](https://www.uml.org/) |
| SOLID Principles | [DigitalOcean](https://www.digitalocean.com/community/conceptual-articles/s-o-l-i-d-the-first-five-principles-of-object-oriented-design) |
| GRASP Patterns | [Craig Larman](https://www.craiglarman.com/wiki/index.php?title=GRASP_patterns) |
| CMake | [Official Tutorial](https://cmake.org/cmake/help/latest/guide/tutorial/index.html) |

## Formatting Rules

- Use **bold** for correct answers
- Use `code` for keywords, identifiers
- Use `cpp` fenced blocks for C++ code
- Use `mermaid` fenced blocks for diagrams
- Include verification link at end
- Keep theory to 2-4 sentences max
- Code must be minimal and compilable

## Output Format

Generate as Markdown file:

```markdown
# OOAD Exam-Ready Answers — {Course} {Year}

{Table of Contents}

{Questions grouped by topic}

*All answers verified against C++17/20 standard, GoF Design Patterns, UML 2.5, GRASP/SOLID.*
```