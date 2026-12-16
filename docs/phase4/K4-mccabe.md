# Phase 4 - McCabe Complexity Analysis (K4)

Date: 2026-12-09
Module: codelens/history/
Use Cases: UC-07 and UC-08

## 1. Automated Measurement

Command:

    radon cc codelens/history/ -s -a --total-average

| Metric | Result |
|---|---|
| Analyzed blocks | 18 |
| Average complexity | 2.94 (A) |
| Maximum complexity | 7 (B) |
| Rank A blocks | 16 |
| Rank B blocks | 2 |
| Functions exceeding CC 10 | 0 |

All measured functions satisfy the complexity threshold.

## 2. Manual Analysis: render_saved_report

File: codelens/history/ui.py
Lines: 40-68

| Decision | Contribution |
|---|---:|
| Base complexity | 1 |
| Label fallback (or) | 1 |
| Functions condition | 1 |
| Function list comprehension | 1 |
| Findings condition | 1 |
| Finding list comprehension | 1 |
| Warning loop | 1 |
| Total | 7 |

Decision points + 1 = 6 + 1 = 7

CFG: E = 20, N = 15

V(G) = E - N + 2 = 20 - 15 + 2 = 7

Radon result: 7 (B)
Manual result: 7
Results match.

### Control Flow Graph

```mermaid
flowchart TD
    S([Start]) --> L{Label exists?}
    L -->|Yes| A[Existing label]
    L -->|No| B[Default label]
    A --> F{Functions exist?}
    B --> F
    F -->|Yes| FC{Next function?}
    F -->|No| FE[No functions message]
    FC -->|Yes| FB[Process function]
    FB --> FC
    FC -->|No| G{Findings exist?}
    FE --> G
    G -->|Yes| GC{Next finding?}
    G -->|No| GE[No findings message]
    GC -->|Yes| GB[Process finding]
    GB --> GC
    GC -->|No| W{Next warning?}
    GE --> W
    W -->|Yes| WB[Display warning]
    WB --> W
    W -->|No| X([End])
```

## 3. Manual Analysis: render_compare

File: codelens/history/ui.py
Lines: 181-222

| Decision | Contribution |
|---|---:|
| Base complexity | 1 |
| Insufficient records condition | 1 |
| Same analysis ID condition | 1 |
| Compare button condition | 1 |
| Analysis availability condition | 1 |
| Boolean and operator | 1 |
| Exception handler | 1 |
| Total | 7 |

Decision points + 1 = 6 + 1 = 7

CFG: E = 18, N = 13

V(G) = E - N + 2 = 18 - 13 + 2 = 7

Radon result: 7 (B)
Manual result: 7
Results match.

### Control Flow Graph

```mermaid
flowchart TD
    S([Start]) --> T[Try block]
    T -->|Normal flow| A{At least two records?}
    T -->|Exception| J[Database error]
    A -->|No| B[Insufficient records message]
    A -->|Yes| C{Same analysis ID?}
    B --> X([End])
    C -->|Yes| D[Same ID warning]
    C -->|No| E{Compare clicked?}
    D --> X
    E -->|No| X
    E -->|Yes| F{Old analysis exists?}
    F -->|Yes| G{New analysis exists?}
    F -->|No| I[Missing record error]
    G -->|Yes| H[Render comparison]
    G -->|No| I
    H --> X
    I --> X
    J --> X
```

Note: The CFG abstracts the exception handler as a
single exceptional path, consistently with the
Radon complexity calculation.

## 4. White-box Testing Relationship

| Metric | Before Phase 4 | After improvement |
|---|---:|---:|
| History tests | 20 | 31 |
| Combined line and branch coverage | 82% | 100% |
| UI combined coverage | 68% | 100% |
| Local project tests | 98 | 109 |
| Local project line coverage | 80% | 86% |

White-box tests cover normal behavior, decision
branches, database errors and transaction rollback.

Full coverage does not guarantee that every independent
execution path or input combination has been tested.

## 5. Conclusion

The History module has an average complexity of 2.94
and a maximum complexity of 7.

Manual calculations match the automated Radon results.

No complexity-driven refactoring is required because
all functions satisfy the CC <= 10 threshold.

These results apply to the current local development
branch, not the fully integrated team application.
