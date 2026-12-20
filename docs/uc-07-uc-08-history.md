# CodeLens Lite – UC-07 and UC-08 Documentation

**Responsible Member:** tahiryanbul  
**Integration branch:** `feature/k4-history-integration`<br>
**Modules:** `history/`  
**Use Cases:** UC-07, UC-08  
**Status:** Phase 4 – integrated into the Streamlit application

---

## 1. UC-07 – Save and List Analysis History

### Description

The system shall allow users to save completed code analysis results and view their previous analyses.

### Main Flow

1. The user uploads a Python file and starts an analysis.
2. The system completes the analysis.
3. The user requests a save from the report and confirms if the result is a duplicate.
4. The system assigns a unique ID to the saved analysis.
5. The user opens the analysis history page.
6. The system retrieves and displays previously saved analyses.

### Acceptance Criteria

- AC-07.1: The system must save completed analysis results to persistent storage.
- AC-07.2: Each saved analysis must have a unique identifier.
- AC-07.3: The system must store the analysis date and time.
- AC-07.4: The system must store the associated file name.
- AC-07.5: The user must be able to view a list of previously saved analyses.
- AC-07.6: The history list must display relevant information, including file name, date and analysis result summary.
- AC-07.7: If no previous analyses exist, the system must display an informative message.
- AC-07.8: Saved analysis records must remain available after the application is restarted.
- AC-07.9: If saving an analysis fails, the system must display an understandable error message and must not report the operation as successful.

---

## 2. UC-08 – Compare Two Previous Analyses

### Description

The system shall allow users to select two previously saved analyses and compare their results.

### Main Flow

1. The user opens the analysis history page.
2. The system displays previously saved analyses.
3. The user selects two analyses.
4. The system retrieves both analysis results.
5. The system compares their complexity values, security findings and quality scores.
6. The system displays the comparison results.

### Acceptance Criteria

- AC-08.1: The user must be able to select two previously saved analyses.
- AC-08.2: The system must retrieve both selected analysis records.
- AC-08.3: The system must compare the cyclomatic complexity results.
- AC-08.4: The system must show differences in security findings.
- AC-08.5: The system must compare the quality scores.
- AC-08.6: The system must clearly display the differences between the two analyses.
- AC-08.7: The system must prevent comparison if fewer than two analyses are selected.
- AC-08.8: The system must display an understandable error message if either selected analysis cannot be retrieved.
- AC-08.9: The system must not modify the original saved analysis records during comparison.

---

## 3. Proposed SQLite Database Design

The following is a preliminary database design for the history module. The final structure must be agreed upon with the team, especially the shared data model.

### Proposed ER Diagram

```mermaid
erDiagram
    ANALYSES {
        INTEGER id PK
        TEXT filename
        DATETIME created_at
        REAL complexity_score
        REAL quality_score
        TEXT status
        TEXT result_json
    }

    ANALYSES ||--o{ ANALYSIS_FINDINGS : contains

    ANALYSIS_FINDINGS {
        INTEGER id PK
        INTEGER analysis_id FK
        TEXT severity
        TEXT finding_type
        TEXT description
        TEXT location
    }
```

### Table Descriptions

**ANALYSES**

Stores the main information about each completed analysis.

| Field | Description |
|---|---|
| id | Unique analysis identifier |
| filename | Name of the analyzed Python file |
| created_at | Date and time of analysis |
| complexity_score | Complexity result |
| quality_score | Overall quality score |
| status | Analysis status |
| result_json | Stored analysis result details |

**ANALYSIS_FINDINGS**

Stores security findings associated with an analysis.

| Field | Description |
|---|---|
| id | Unique finding identifier |
| analysis_id | Reference to the related analysis |
| severity | Finding severity |
| finding_type | Type of security finding |
| description | Explanation of the finding |
| location | Relevant file location |

### Database Design Notes

- SQLite will be used for persistent local storage.
- Each analysis must have a unique ID.
- Foreign key constraints should be enabled.
- Analysis history must remain available after application restarts.
- The database should store analysis results, not execute uploaded source code.
- The final schema must be aligned with the shared `models.py` structure.

---

## 4. Quality Gates

Quality gates define the minimum quality conditions that must be satisfied before code can be merged into the main branch.

### Current CI Checks

| Quality Gate | Requirement | Status |
|---|---|---|
| Ruff | No lint errors | Active |
| Pytest | All tests must pass | Active |
| GitHub Actions | CI workflow must pass | Active |

### Phase 4 CI configuration

The [quality workflow](../.github/workflows/ci.yml) also checks dependency compatibility with `pip check`, enforces 75% project coverage and 85% ingest coverage, and runs Radon, Ruff C901 and the project complexity script. Bandit checks for high-severity findings. The workflow runs `pip-audit` without a severity filter.

---

## 5. Security and Reliability Risk Assessment

| Risk | Description | Proposed Mitigation |
|---|---|---|
| Database loss | Saved analysis history may be lost due to database corruption or accidental deletion. | Use persistent storage and consider backup procedures. |
| Database errors | Database operations may fail during saving or retrieving records. | Handle database exceptions and show understandable error messages. |
| Dependency vulnerabilities | Third-party libraries may contain known security vulnerabilities. | Use pip-audit and Dependabot. |
| Unauthorized data exposure | Stored analysis results may contain sensitive information. | Avoid storing unnecessary source code or secrets and restrict access to stored data. |
| Inconsistent records | Analysis results may be only partially saved. | Use database transactions to ensure consistent writes. |
| Incorrect comparison | Different or incomplete analysis results may produce misleading comparisons. | Validate selected records and compare equivalent result fields. |

---

## 6. Phase 2 Deliverables

The responsibilities of tahiryanbul are:

- Define acceptance criteria for UC-07.
- Define acceptance criteria for UC-08.
- Prepare a proposed SQLite ER diagram.
- Define quality gates for the CI/CD workflow.
- Assess risks related to database reliability and dependency vulnerabilities.
- Align the history module's data structure with the shared team models.

## 7. Phase 4 integration

The schema proposal above records the Phase 2 design. The [History module](../codelens/history/) contains the implementation.

On 9 December 2026, commit `8f947b7` connected [the main application](../codelens/app.py) to History. The **Analiz** tab passes the current analysis result to the save form. **Geçmiş** lists saved analyses and opens their details. **Karşılaştır** compares two saved results.

See the [test report](phase4/K4-test-results.md) for rollback and regression tests and the [McCabe report](phase4/K4-mccabe.md) for complexity measurements.

**Resolved defect (BUG-K4-01)** — Duplicate function names previously caused comparison entries to overwrite one another when they shared the same comparison key. This defect was corrected in [PR #35](https://github.com/tahiryanbul/codelens-lite/pull/35), which was merged into `main` in commit `0e12ab1`.

The comparison implementation now distinguishes repeated function keys using occurrence-based indexing. The XFAIL marker was removed from the [BB08-11 regression test](../tests/history/test_blackbox_k2.py), and additional [duplicate-function regression tests](../tests/history/test_duplicate_functions.py) were introduced.

The History integration branch incorporates this fix through merge commit `e994e3a`.

**Residual limitation:** Functions sharing the same file path and name are matched by occurrence order. Reordering such functions between analyses may affect their correspondence.

## 8. Final K4 Integration Status

On 16 December 2026, [PR #36](https://github.com/tahiryanbul/codelens-lite/pull/36) was approved and merged into main through commit `cdeccac`.

The main application now includes the integrated UC-07 and UC-08 functionality:

- Saving actual analysis results to SQLite.
- Listing previously saved analyses.
- Opening saved analysis reports.
- Comparing two historical analysis results.
- Displaying changes in quality scores, function complexity and security findings.

The main application integration regression test verifies analysis execution, SQLite persistence, History retrieval and comparison behavior.

Post-merge verification results:

| Metric | Result |
|---|---|
| Full regression suite | 297 passed |
| XFAIL | 0 |
| History statement coverage | 100% |
| History branch coverage | 100% |
| Overall combined coverage | 98% |
| Main application combined coverage | 86% |
| GitHub Actions quality job | PASS |

The K4 implementation and main application integration are complete.

Full-system verification following K3 integration was completed on 17 December 2026. Subsequent cloud deployment and smoke testing were performed on 20 December 2026, as documented in Section 10.

Detailed verification evidence is available in the [Phase 4 test report](phase4/K4-test-results.md).

## 9. Final Integrated System Verification

Following the integration of K3 through PR #20 and the duplicate ZIP path validation fix through PR #42, the complete application was verified on 17 December 2026 at commit `7e10752`.

| Metric | Final result |
|---|---:|
| Full regression suite | 387 passed |
| Failed tests | 0 |
| XFAIL | 0 |
| History statement coverage | 100% |
| History branch coverage | 100% |
| Overall combined coverage | 93% |
| Main application combined coverage | 87% |
| Complexity quality gate | PASS |
| Dependency vulnerability audit | No known vulnerabilities found |

The History and Compare functionality was also exercised during local manual smoke testing, including:

- Saving analysis results to SQLite.
- Listing and opening previously saved analyses.
- Detecting duplicate analysis fingerprints.
- Comparing quality scores between two versions.
- Comparing function-level cyclomatic complexity.
- Comparing security findings by severity.

The final integrated application was demonstrated during the project presentation on 17 December 2026.

PR #39 was merged into main on 19 December 2026 through commit `6ec6632`, and the subsequent GitHub Actions CI run passed.

UC-07 and UC-08 implementation and integration are complete.

### 9.1 Residual Limitations

- Repeated function names are matched by occurrence order, which may introduce ambiguity when their relative order changes.
- SQLite persistence across cloud application restarts or redeployments is not guaranteed.
- Full automated coverage does not guarantee exhaustive verification of all possible inputs.
- Basic cloud smoke testing passed on 20 December 2026. Persistence across application reboots failed and remains a documented limitation.

Detailed final verification evidence is available in [K4 Test Results, Section 19](phase4/K4-test-results.md).

## 10. Cloud Deployment and Acceptance Verification

**Date:** 20 December 2026

The deployment packaging correction in PR #45 was merged into main
through commit `0a8ef29`.

The integrated History and Compare functionality was exercised on the
Streamlit Community Cloud test application.

| Verification scenario | Result |
|---|---|
| Save analysis results to History | PASS |
| Compare saved analysis results | PASS |
| Retrieve saved records after browser refresh | PASS |
| Retrieve saved records after application reboot | FAIL |

### 10.1 AC-07.8 – Cloud Persistence Limitation

AC-07.8 requires saved analysis records to remain available after the
application is restarted.

During cloud testing, records remained accessible after a browser
refresh but were lost following an application reboot.

Consequently, AC-07.8 is not satisfied in the tested cloud deployment
configuration.

The team agreed to retain the existing SQLite implementation and
document the limitation rather than introduce a database migration
near the submission deadline.

The original acceptance criterion is retained. The limitation is
accepted for the current submission but is not classified as a
successfully resolved defect.

Persistent cloud storage or a managed database service should be
considered in future development.

## 11. UC-08 Comparison Chart Regression Correction

**Date:** 20 December 2026

During K4 review of PR #46, a visualization defect was identified in
which different files containing functions with the same name were
represented by a single chart category.

The independent reproduction used two distinct function keys:

- a.py::calculate
- b.py::calculate

The initial test produced one unique category instead of two.

K4 requested changes. K2 corrected the issue in commit `91275d5`
and introduced an automated regression test.

The original reproduction test subsequently passed without modification.

Final local verification at commit `4e29444`:

- 419 tests passed.
- Overall combined coverage: 94%.
- History UI combined coverage: 99%.
- Ruff lint and formatting: PASS.
- Detect Secrets: PASS.
- Radon complexity gate: PASS.

PR #46 was approved and merged into main through commit `b312200`.

This correction concerns chart category labels and is distinct from
the earlier BUG-K4-01 comparison-key defect resolved in PR #35.

The earlier occurrence-order matching limitation remains applicable.

Detailed deployment and peer review evidence is available in
[K4 Test Results, Sections 20 and 21](phase4/K4-test-results.md).
