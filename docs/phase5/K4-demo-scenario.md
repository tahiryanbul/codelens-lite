# Phase 5 – K4 Demo Scenario

**Author:** Kasım Tahir Yanbul
**Role:** K4 – Analysis History and DevOps
**Project:** CodeLens Lite
**Use Cases:** UC-07 and UC-08
**Presentation Date:** 17 December 2026
**Documentation Date:** 20 December 2026

## 1. Demonstration Objective

The objective of the K4 demonstration was to present the Analysis History and Compare functionality of CodeLens Lite and demonstrate how users can track changes in software quality between different versions of Python source code.

## 2. Presentation Context

During the group presentation, each team member demonstrated their respective area of responsibility.

I was responsible for demonstrating UC-07 (Analysis History) and UC-08 (Compare Analyses).

The demonstration was conducted using the local application environment.

## 3. Demonstration Scenario

The scenario involved analyzing two versions of Python source code and comparing their analysis results.

| Step | Demonstration Action | Expected Behavior |
|---|---|---|
| 1 | Analyze the initial source code | Display analysis results |
| 2 | Save the first analysis | Store the analysis in SQLite |
| 3 | Analyze the modified source code | Display updated analysis results |
| 4 | Save the second analysis | Store a separate analysis record |
| 5 | Open Analysis History | Display previously saved records |
| 6 | Select two analysis records | Prepare the selected records for comparison |
| 7 | Compare the analyses | Display differences in software quality metrics |
| 8 | Explain the comparison results | Demonstrate how changes in code affect measured quality |

## 4. Demonstration Outcome

During the live presentation, I successfully demonstrated the History and Compare functionality by saving two analyses and comparing their results.

No major errors were recalled during the demonstration.

The demonstration illustrated the practical purpose of maintaining analysis history and comparing software quality across different source code versions.

Exact numerical values from the presentation were not recorded in this document.

## 5. Technical Verification

The demonstrated functionality was supported by automated testing, including:

- History repository and database tests.
- Analysis comparison tests.
- Independent black-box tests.
- Streamlit application integration tests.
- Regression tests for duplicate function names.

These tests provided additional verification beyond the live demonstration.

## 6. Post-Presentation Improvements

Following the presentation, additional development and verification activities were completed:

- Resolution of the cloud deployment package import problem.
- Identification and documentation of the SQLite cloud persistence limitation.
- Correction of a comparison chart defect identified during peer review.
- Integration of Gemini as an optional AI provider.
- Final local regression verification with 440 passing tests and 96% overall combined coverage.

These activities were completed after the presentation and were not part of the original live demonstration.

## 7. Known Limitations

The local demonstration does not establish that analysis history remains persistent across cloud application restarts.

Subsequent deployment testing revealed that SQLite records were lost following an application reboot on Streamlit Community Cloud.

This limitation was documented and retained with the agreement of the team.

## 8. Supporting Evidence

- [UC-07 and UC-08 Documentation](../uc-07-uc-08-history.md)
- [Phase 4 Test Results](../phase4/K4-test-results.md)
- [History Tests](../../tests/history/)
- [Application Integration Test](../../tests/history/test_app_integration.py)
- [K4 Lessons Learned](K4-lessons-learned.md)
- [PR #35 – Duplicate Function Correction](https://github.com/tahiryanbul/codelens-lite/pull/35)
- [PR #36 – Application Integration Testing](https://github.com/tahiryanbul/codelens-lite/pull/36)
