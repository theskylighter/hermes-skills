# Viva Preparation Reference

Quick-reference for OOAD/Design Pattern viva questions.

## Pattern-Specific Viva Questions

### Strategy Pattern
| Question | Answer |
|----------|--------|
| Why not if-else? | Violates OCP, tight coupling, hard to test, adding company = modifying core |
| How is strategy selected? | Factory in Portal reads `Company::StrategyType` and creates appropriate Strategy |
| Can strategy change at runtime? | Yes! `PlacementDrive::setStrategy()` — Demo Step 7 shows same company, different criteria |
| Difference from State Pattern? | Strategy = algorithm choice; State = behavior change with internal state |
| Show me the delegation | `PlacementDrive::evaluateStudent()` calls `strategy_->evaluate(student)` |

### Observer Pattern
| Question | Answer |
|----------|--------|
| Why not direct calls? | Portal would depend on Student concrete class. Observer = Portal depends on IObserver abstraction |
| How does Student register? | Auto in `registerStudent()` via `attach(this)` |
| Can we add SMS/Email? | Yes! New `IObserver` impl, zero Portal changes |
| Memory management? | Portal owns Students (`unique_ptr`), observers list is non-owning `IObserver*` |
| Polling vs Observer? | Polling wastes CPU, tight coupling. Observer = push notification, zero coupling |

### Factory Pattern
| Question | Answer |
|----------|--------|
| Where is the factory? | `PlacementPortal::addDrive()` switch on `Company::StrategyType` |
| Why not constructor? | Factory encapsulates creation logic, Strategy depends on Company config |
| Can we add new strategy without modifying Portal? | No — switch needs new case. Could use registry for full OCP |

### Adapter vs Decorator vs Proxy
| Pattern | Purpose | Key Difference |
|---------|---------|----------------|
| Adapter | Convert interface | Makes incompatible interfaces work together |
| Decorator | Add responsibilities dynamically | Wraps object, same interface |
| Proxy | Control access | Placeholder for another object |

## SOLID Quick Reference

| Principle | One-Liner | Project Example |
|-----------|-----------|----------------|
| **SRP** | One reason to change | Student(data+obs), Company(criteria), Drive(state+delegate) |
| **OCP** | Open for extension, closed for modification | New Strategy = new class, no existing changes |
| **LSP** | Subtypes substitutable for base | Any Strategy works in Drive; any Observer in Portal |
| **ISP** | Many specific interfaces > one fat interface | IObserver(1 method), ISubject(3), SelectionStrategy(3) |
| **DIP** | Depend on abstractions, not concretions | Portal→IObserver, Drive→SelectionStrategy |
| **Composition > Inheritance** | HAS-A over IS-A | Drive HAS-A Strategy; Student IMPLEMENTS IObserver |

## Design Pattern Viva Cheat Sheet

```
STRATEGY:
├── Interface: SelectionStrategy { evaluate(), getDescription(), getName() }
├── Concrete: CGPA, Coding, Interview, Composite (AND logic)
├── Context: PlacementDrive { unique_ptr<Strategy>, setStrategy(), evaluateStudent()→delegates }
├── Factory: PlacementPortal::addDrive() reads Company::StrategyType, creates Strategy
└── DEMO: Step 7 — Same company, different drive = different strategy at runtime

OBSERVER:
├── Subject: ISubject { attach(), detach(), notify() } → PlacementPortal
├── Observer: IObserver { update(msg) } → Student (auto-attaches on register)
├── Flow: announceDrive() → notify() → update() on all 5 students
└── DECOUPLING: Portal knows IObserver, not Student → add EmailNotifier w/o Portal changes

SOLID in Project:
SRP: Student(data+obs), Company(criteria), Drive(state+delegate), Portal(orchestrate), Strategies(algos)
OCP: New Strategy/Observer = new class, no existing changes
LSP: Any Strategy works in Drive; any Observer works in Portal
ISP: Minimal interfaces (1-3 methods each)
DIP: Portal→IObserver, Drive→SelectionStrategy

BUILD: mkdir build && cd build && cmake .. && make -j4 && ./bin/CampusPlacementSystem
OUTPUT: [Strategy] [Observer] [Portal] labels → viva-ready

EXTEND: Add MLStrategy (Strategy) or EmailNotifier (Observer) → zero core changes
```

## Common Pitfalls to Avoid

1. **Saying "if-else" instead of Strategy** → Always mention OCP violation
2. **Forgetting virtual destructor** → Always say "Base destructor MUST be virtual"
3. **Confusing Strategy with State** → Strategy = algorithm choice; State = internal state change
4. **Saying Observer = Pub/Sub** → Observer = direct subject-observer; Pub/Sub = broker-mediated
5. **Missing virtual on pure virtual** → `virtual void f() = 0;` not `void f() = 0;`
6. **Not explaining delegation** → `evaluateStudent()` calls `strategy_->evaluate()`
7. **Forgetting auto-registration** → `registerStudent()` calls `attach(this)`
8. **Confusing Aggregation vs Composition** → Composition = lifetime bound, exclusive ownership

## Quick Diagrams for Viva

### Strategy Pattern
```mermaid
classDiagram
    class SelectionStrategy { +evaluate() +getDescription() }
    class CGPAStrategy { +evaluate() }
    class CodingStrategy { +evaluate() }
    class InterviewStrategy { +evaluate() }
    class CompositeStrategy { +evaluate() }
    class PlacementDrive { -strategy: SelectionStrategy* +setStrategy() +evaluateStudent() }
    SelectionStrategy <|.. CGPAStrategy
    SelectionStrategy <|.. CodingStrategy
    SelectionStrategy <|.. InterviewStrategy
    SelectionStrategy <|.. CompositeStrategy
    PlacementDrive --> SelectionStrategy : delegates
```

### Observer Pattern
```mermaid
classDiagram
    class ISubject { +attach() +detach() +notify() }
    class IObserver { +update() }
    class PlacementPortal { -observers: IObserver*[] +attach() +detach() +notify() }
    class Student { -name, cgpa +update() }
    ISubject <|.. PlacementPortal
    IObserver <|.. Student
    PlacementPortal o-- IObserver : notifies
```

### Class Relationships
```mermaid
classDiagram
    class Car { }
    class Engine { }
    class Door { }
    class Driver { }
    class Passenger { }
    Car *-- Engine : Composition
    Car *-- Door : Composition
    Car o-- Driver : Association
    Passenger ..> Driver : Association (constraint)
```

## Exam Day Checklist

- [ ] Can explain Strategy pattern with project classes
- [ ] Can explain Observer pattern with project classes
- [ ] Can map all 5 SOLID principles to project code
- [ ] Can identify GRASP principles in pseudo-code
- [ ] Can draw all 7 UML diagrams with pattern annotations
- [ ] Can explain runtime strategy swap (Step 7)
- [ ] Can explain auto-registration in Observer
- [ ] Can distinguish Strategy vs State, Observer vs Pub/Sub
- [ ] Can identify class relationships (assoc/aggr/comp)
- [ ] Can find errors in C++ code snippets
- [ ] Can design AbstractSort with pure virtual sort()
- [ ] Can explain base→derived pointer danger

## Quick Reference Links

- [cppreference - Virtual Functions](https://en.cppreference.com/w/cpp/language/virtual)
- [Refactoring.Guru - Strategy](https://refactoring.guru/design-patterns/strategy)
- [Refactoring.Guru - Observer](https://refactoring.guru/design-patterns/observer)
- [Refactoring.Guru - SOLID](https://refactoring.guru/design-patterns/solid)
- [UML Class Diagram](https://www.uml-diagrams.org/class-diagram.html)
- [UML Sequence Diagram](https://www.uml-diagrams.org/sequence-diagram.html)
- [cppreference - Smart Pointers](https://en.cppreference.com/w/cpp/memory)
- [ModernesCpp - Virtual Destructor](https://www.modernescpp.com/index.php/c-virtual-destructor)