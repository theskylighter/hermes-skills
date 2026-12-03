---
name: academic-cpp-design-pattern-project
description: Build academic C++ design pattern projects with UML & demos.
version: 1.0.0
author: Nous Research
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [cpp, cmake, design-patterns, ooad, uml, plantuml, presentation, academic]
    category: software-development
    related_skills: [productivity/powerpoint, creative/claude-design, creative/frontend-slides]
---

# Academic C++ Design Pattern Project

Build complete, submission-ready academic projects demonstrating design patterns in C++17. Covers the full workflow from research through viva preparation.

## When to Use

- Creating OOAD/SE course projects that demonstrate Strategy, Observer, Factory, etc.
- Need single-folder delivery with: working demo, UML diagrams, design docs, presentations
- Target audience: examiners, professors, viva panels
- Must build with standard toolchain (CMake + C++17 compiler)

## Prerequisites

- CMake 3.16+
- C++17 compiler (GCC 7+, Clang 5+, MSVC 19.1+)
- PlantUML + GraphViz (for diagram generation)
- Python 3.10+ with python-pptx (for PPTX)
- Optional: frontend-slides skill (for HTML presentations)

## Procedure

### Phase 1: Research & Plan (30 min)

1. **Search pattern references** — Use web_search for:
   - Pattern name + "C++" + "Refactoring.Guru" + "GeeksforGeeks" + "ModernesCpp"
   - "UML diagram" + problem domain (e.g., "campus placement system UML")
   - "OOAD project structure" + "academic" + "C++"
2. **Save research** — Write `PHASE1_RESEARCH.md` with:
   - Pattern participants mapped to project classes
   - Expected UML diagrams (class, sequence, activity, use case, state, component, deployment)
   - SOLID principle mapping table
   - Demo scenario design (what output proves each pattern)
3. **Create execution plan** — 4 phases over ~4 days

### Phase 2: Project Skeleton & Core Domain (Day 1)

1. **Create folder structure** (mirror src/include):
   ```bash
   mkdir -p project/{src/{core,patterns/{strategy,observer},portal},include/{core,patterns/{strategy,observer},portal},diagrams,docs,build}
   ```
2. **Write CMakeLists.txt** — C++17, warnings on, include_directories(include), file(GLOB_RECURSE src/*.cpp)
3. **Core domain classes** — Student, Company, PlacementDrive (Context for Strategy)
   - Student: domain data + implements IObserver
   - Company: criteria holder + StrategyType enum (factory input)
   - PlacementDrive: HAS-A unique_ptr<SelectionStrategy>, delegates evaluateStudent()
4. **Verify compile** — `cmake -B build && cmake --build build`

### Phase 3: Pattern Implementation (Days 1-2)

#### Strategy Pattern
1. **Interface** — `SelectionStrategy` with `evaluate(Student)`, `getDescription()`, `getName()`
2. **Concrete strategies** — One class per algorithm (CGPA, Coding, Interview, Composite)
   - CompositeStrategy demonstrates AND logic (multiple criteria)
3. **Context delegation** — `PlacementDrive::evaluateStudent()` calls `strategy_->evaluate()`
4. **Factory in Portal** — `addDrive()` reads Company::StrategyType, creates appropriate Strategy via switch
5. **Runtime swap demo** — Manual `setStrategy()` call in main.cpp Step 7 (same company, different drive)

#### Observer Pattern
1. **Interfaces** — `IObserver` (update), `ISubject` (attach/detach/notify)
2. **ConcreteSubject** — PlacementPortal with `vector<IObserver*> observers_` (non-owning)
3. **ConcreteObserver** — Student implements `update()`
4. **Auto-registration** — `registerStudent()` calls `attach(student.get())`
5. **Notification flow** — `announceDrive()` → `notify(message)` → all students' `update()`

#### Key C++17 Practices
- `unique_ptr` for Strategy ownership (clear, move-only)
- Raw `IObserver*` for non-owning observer list (Students owned by Portal's `unique_ptr<Student>`)
- Virtual destructors on all interfaces
- `override` on all implementations
- `enum class` for StrategyType, Status

### Phase 4: Integration & Demo (Day 2-3)

1. **main.cpp structure**:
   - `demonstrateStrategyPattern()` — isolated, shows same students × different strategies
   - `demonstrateObserverPattern()` — explains concept
   - `demonstrateFullSystem()` — 7 steps integrating both patterns
   - `printSummary()` — viva talking points
2. **Console labeling** — Every output line tagged:
   - `[Strategy]` — pattern executing
   - `[Observer]` — pattern executing
   - `[Portal]` — orchestration
3. **Verify demo** — Run `./bin/ProjectName`, confirm all 7 steps produce labeled output

### Phase 5: UML Diagrams (Day 3)

Create 7 PlantUML diagrams in `diagrams/*.puml`:

| Diagram | Purpose | Pattern Annotations |
|---------|---------|---------------------|
| Class | Static structure | Composition (Drive◄──Strategy), Interface realization (Student►IObserver) |
| Sequence | Runtime flow | Observer notify loop, Strategy factory + delegation |
| Activity | End-to-end process | Fork/join for parallel flows |
| Use Case | Actors + features | UC8=Observer, UC10=Strategy |
| State | Drive lifecycle | ANNOUNCED→OPEN→COMPLETED with pattern notes |
| Component | Module decomposition | Strategy module, Observer module as packages |
| Deployment | Build/run artifacts | Single-folder: cmake + make + PlantUML |

**Generate images**: `cd diagrams && java -jar plantuml.jar *.puml`

### Phase 6: Documentation (Day 3-4)

| File | Purpose |
|------|---------|
| `docs/DESIGN.md` | Architecture decisions, pattern justifications, SOLID mapping, trade-offs |
| `docs/DEVELOPER_GUIDE.md` | Complete walkthrough with reference links for each subtopic |
| `docs/PRESENTATION_OUTLINE.md` | Slide structure, demo script, viva Q&A |
| `README.md` | Build/run, pattern summary, file structure |

**DEVELOPER_GUIDE.md must include**:
- Quick reference links table at top (cppreference, Refactoring.Guru, SOLID, CMake, etc.)
- Inline 🔗 Reference links after each major section
- File-by-file code walkthrough
- Viva Q&A map with answers
- One-page cheat sheet

### Phase 7: Presentations (Day 4)

#### PPTX (via productivity/powerpoint skill)
1. Write `presentation_spec.json` with 20-26 slides
2. Run: `python /path/to/pptx_create.py presentation_spec.json Project.pptx`

#### HTML (via creative/frontend-slides skill)
1. Use Bold Signal preset (dark, high-impact) or similar
2. Include: fixed 16:9 stage, reveal animations, edit mode (E key), progress bar
3. Single self-contained `.html` with inline CSS/JS

### Phase 8: Final Review (Day 4)

1. Clean build, run demo, verify all pattern labels visible
2. Check all 7 UML diagrams render
3. Verify both presentations open correctly
4. Package as single folder

## Pitfalls & Rules

- **Obsidian Vault only** — Never write to home directory. All deliverables under `~/Documents/Obsidian Vault/Projects/`.
- **Console labels are mandatory** — `[Strategy]`, `[Observer]`, `[Portal]` prefixes on every demo output line. Viva clarity depends on this.
- **Runtime swap proves OCP** — Demo Step 7 must show same company, different drive = different strategy via `setStrategy()`.
- **CompositeStrategy = AND logic** — All criteria must pass. Shows Strategy handles complexity without if-else.
- **Observer list = raw pointers** — Portal owns Students (`unique_ptr`), observers list is non-owning `IObserver*`. Document lifetime assumption.
- **Singleton Portal trade-off** — Acceptable for demo; note in DESIGN.md (global state, harder to test).
- **No persistence layer** — Focus on patterns, not infrastructure. State in DESIGN.md.
- **Reference links in DEVELOPER_GUIDE** — Every major section gets 🔗 Reference links to official sources (cppreference, Refactoring.Guru, etc.).
- **7 UML diagrams minimum** — Academic expectation. PlantUML source in repo, images generated for presentations.
- **Dual presentation formats** — HTML (web, interactive) via **creative/frontend-slides** + PPTX (native PowerPoint, editable). **Use frontend-slides for beautiful HTML presentations** — the user was dissatisfied with PPTX output.
- **Demo data variety** — Students must pass some strategies and fail others to show "same students, different results".
- **Verify answers online** — All exam-ready answers must be cross-referenced against cppreference, Refactoring.Guru, UML spec, GoF patterns.
- **Filter midterm questions** — PYQ datasets and exam guides must filter to end-term only (user requirement).
- **Exam-ready answers with Mermaid** — Every question gets theory answer + Mermaid diagram where applicable.
- **Use creative/frontend-slides for HTML presentations** — Fixed 16:9 stage, reveal animations, edit mode (E key), progress bar, zero dependencies.
- **Use creative/claude-design for design artifacts** — Surface-first composition, anti-slop rules, distinctive typography.
- **Add reference links to developer guide** — Quick reference table at top + inline 🔗 links after each section.
- **PYQ dataset creation from multiple sources** — Extract from text-based PDFs (PyMuPDF) + image-based PDFs (pdf2image + Tesseract OCR). Combine all sources into single topic-wise dataset.
- **Answers document must be synchronized with dataset** — Same question count, same section organization, same question text. Remove duplicate questions from answers document (renumber sequentially); dataset duplicates across sections are intentional (same question relevant to multiple topics).
- **Question text cleaning** — Strip question number prefixes from question text (e.g., "11 What does..." → "What does...") in both documents.
- **Code block language specifiers mandatory** — Every code block must have explicit language: `cpp`, `mermaid`, `text`, `sql`, `json`, `bash`, etc. Zero code blocks without language.
- **Dataset Table of Contents with anchors** — Include TOC linking to each section via markdown anchors.
- **Topic frequency analysis** — Include priority table (🔴 Critical, 🟠 High, 🟡 Medium) for exam prep.
- **Study order recommendations** — Include week-by-week study plan based on topic frequency.
- **End-term only filter** — Exclude all Mid-Term, MTE, Mid-Semester questions. Search for "End-Term", "End-Semester" keywords; exclude "Mid-Term", "Mid Semester".
- **Class notes exclusion** — Filter out class note questions that aren't exam questions ("Class Notes" markers).
- **Mermaid diagram coverage** — Include Mermaid for all UML/pattern questions: class, sequence, activity, state, use case diagrams.
- **Verification sources in answers** — Every answer must end with verification link to official source (cppreference, Refactoring.Guru, UML spec, GoF).
- **Answer format consistency** — Each answer: Clear answer → Theory (2-4 sentences) → Code example → Mermaid diagram → Verification link.
- **Question numbering in answers** — Sequential Q1-QN with no gaps. Remove duplicates before renumbering.
- **Section mapping between documents** — Answers and dataset must use identical section names and question-to-section mapping.
- **Answers doc is the single source of truth** — Build the topic-wise dataset BY PARSING the answers document, never by hand-authoring a parallel table. Two independently-authored tables drift in count, wording, and marks; one parsed source cannot.
- **No separate mapping document** — The user does not want a `DATASET_ANSWERS_MAPPING.md`. Matching is implicit because both files derive from one source; a mapping file is a symptom that the two drifted apart.
- **Never regex-delete code blocks from a markdown deliverable** — A cleanup pattern like ```` re.sub(r'```(\w+)\n\s*```', '', text) ```` matches far more than empty blocks once the file is large, and silently removed all 41 fenced blocks in one pass. Inspect matches with `re.finditer` and print a count/preview BEFORE writing, and copy the file to a `.bak` first.
- **Rebuild by parsing, not by splitting on headers** — `re.split(r'### Q(\d+):', text)` and reassembling loses fenced blocks because the fence content lands in an unexpected group. Prefer line-index edits that leave untouched regions byte-identical.
- **Photographed exam papers need Tesseract, not vision** — `vision_analyze` returns a prose description of a photo of paper held in a hand, not the text. Use `pytesseract.image_to_string(Image.open(path))` in the terminal; it produced the full question text on the same images.
- **Tesseract install without sudo** — `sudo apt install` fails without a TTY; `tesseract` and `pytesseract`/`pdf2image` are already present under `/usr/bin` and user site-packages. Check with `which tesseract` before assuming a missing-OCR dead end.
- **Patch fails on non-unique table anchors** — Table separator/header rows (`| Year | Exam | Question | Marks |`) repeat per section, so `patch` reports N matches and retries never converge. Switch to a Python line-index edit that asserts on surrounding context instead of retrying the same anchor.

## Safe Editing of Large Markdown Deliverables

When programmatically restructuring, merging, or synchronizing a long markdown deliverable, see
`references/markdown-doc-surgery.md` — backup-first discipline, match-count inspection before
writing, line-index editing over regex rewriting, and the verification pass that proves code blocks,
question numbering, and bold/italic markers survived.

## Verification Checklist

- [ ] `cmake -B build && cmake --build build` succeeds
- [ ] `./bin/ProjectName` runs, shows all 3 demo sections with labels
- [ ] Step 7 shows runtime strategy swap
- [ ] All 7 UML diagrams render to PNG/SVG
- [ ] `docs/DESIGN.md` has SOLID mapping table
- [ ] `docs/DEVELOPER_GUIDE.md` has reference links table + inline 🔗 links
- [ ] `docs/PRESENTATION_OUTLINE.md` has viva Q&A
- [ ] `Project.pptx` opens in PowerPoint (26 slides)
- [ ] `Project.html` opens in browser, keyboard nav works
- [ ] Single folder delivery ready
- [ ] PYQ dataset created with end-term only questions
- [ ] Exam-ready answers with Mermaid diagrams and verified references

## Related Skills

- `productivity/powerpoint` — For PPTX generation from JSON spec
- `creative/frontend-slides` — For HTML presentation with visual style discovery
- `creative/claude-design` — For custom HTML artifact design principles
- `software-development/test-driven-development` — If adding unit tests later