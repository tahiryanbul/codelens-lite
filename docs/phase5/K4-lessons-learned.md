# Phase 5 – Lessons Learned

**Author:** Kasım Tahir Yanbul
**Role:** K4 – Analysis History and DevOps
**Use Cases:** UC-07 and UC-08
**Project:** CodeLens Lite
**Date:** 16 December 2026
**Technical evidence updated:** 20 December 2026

## 1. Continuous Integration and Quality Gates

Throughout this project, I learned that software quality should be continuously evaluated during development.

Implementing GitHub Actions and automated quality gates helped establish consistent and measurable quality standards across the project.

The following checks were incorporated into our development and verification processes:

- Automated regression testing with Pytest.
- Code coverage measurement and minimum coverage thresholds.
- Static code analysis using Ruff.
- Cyclomatic complexity analysis using Radon.
- Security analysis using Bandit.
- Dependency vulnerability scanning using pip-audit.
- Secret detection through pre-commit hooks.

These practices helped identify potential problems before changes were integrated into the main branch.

Final local regression verification on 20 December 2026, following the Gemini integration merge, produced the following results:

- 440 passing automated tests.
- 96% overall combined statement and branch coverage.
- Successful Ruff lint and formatting checks.
- Successful cyclomatic complexity gate (CC ≤ 10).
- No security findings reported by Bandit.
- No known vulnerabilities reported for the audited dependencies.

These results demonstrate compliance with the evaluated quality gates but do not guarantee the absence of defects.

## 2. Limitations of Code Coverage

One of the most valuable lessons was understanding the
limitations of code coverage.

Although the History module achieved 100% statement and
branch coverage, independent black-box testing performed
by K2 identified a defect involving duplicate function names.

The defect caused one of the repeated functions to be lost
during analysis comparison.

This issue was addressed by introducing occurrence-based
function matching and additional regression tests.

The experience demonstrated that executing every statement
and branch does not guarantee that all possible input
combinations and expected behaviors have been verified.

Related evidence:

- [PR #35](https://github.com/tahiryanbul/codelens-lite/pull/35)
- [Duplicate function regression tests](../../tests/history/test_duplicate_functions.py)
- [K2 black-box tests](../../tests/history/test_blackbox_k2.py)

## 3. Importance of Integration Testing

During the peer review of PR #36, the reviewer requested
an automated integration test covering the main application
and the History and Compare functionality.

The resulting Streamlit AppTest verified:

- Execution of the analysis pipeline.
- Saving analysis results into SQLite.
- Persistence across application sessions.
- Retrieval of previously saved analyses.
- Comparison of two analysis results.
- Identification of improved function complexity.

The following results were recorded during integration
verification.

| Metric | Before integration | After integration |
|---|---:|---:|
| Full regression tests | 296 | 297 |
| History tests | 60 | 61 |
| History statement coverage | 100% | 100% |
| History branch coverage | 100% | 100% |

The integration test simulated file uploading while using
the actual analysis pipeline and SQLite implementation.

This experience demonstrated the importance of testing
interactions between independently developed modules.

Related evidence:

- [PR #36](https://github.com/tahiryanbul/codelens-lite/pull/36)
- [Application integration test](../../tests/history/test_app_integration.py)

## 4. Dependency Security and Maintenance

During dependency auditing, 73 vulnerability entries
were initially reported for application dependencies.
Some advisory identifiers were duplicated.

Dependency updates were evaluated in an isolated
environment and verified through compatibility checks
and regression testing.

The subsequent audit reported no known vulnerabilities
at the time of verification.

This process taught me that dependency management is
an ongoing software maintenance responsibility.

A successful security scan cannot guarantee absolute
security, as new vulnerabilities may be discovered later.

The final dependency audit on 20 December 2026 reported no known vulnerabilities among the audited dependencies. However, the locally installed CodeLens Lite package (version 0.1.0) was excluded from pip-audit because it was not published on PyPI. This limitation must be considered when interpreting the audit results.

## 5. Peer Review and Collaboration

Peer reviews contributed significantly to the quality
of the project.

Reviewing another team member's AI module helped me
develop a better understanding of timeout handling,
dependency management and sensitive information masking.

Receiving feedback on my own implementation also helped
identify missing integration tests and outdated
documentation.

I learned that independent reviews can reveal assumptions
that developers may overlook when evaluating their own work.

During the review of PR #46, I identified a defect in which functions with identical names from different files were represented as a single chart category. Independent testing reproduced the problem and subsequently verified the correction.

This experience helped me understand that reviewing and testing another developer's work can reveal defects that the original developer may overlook. Peer code review and independent behavioral testing therefore complement each other.

## 6. Responsible Use of Artificial Intelligence

AI tools assisted me with implementation, testing,
documentation, debugging and CI/CD configuration.

However, AI-generated outputs required independent
verification through:

- Automated tests.
- Manual inspection.
- Static analysis.
- Peer code reviews.
- Comparison with actual execution results.

This experience reinforced the importance of maintaining
human responsibility for technical decisions and
software quality.

The Gemini integration helped me understand that sensitive information masking cannot guarantee complete protection of confidential data.

I learned that users remain responsible for the information contained in the source code they upload and choose to share with external AI providers. Masking and explicit user consent are important safeguards, but they do not eliminate privacy risks.

## 7. Deployment Experience and Quality Trade-offs

During deployment to Streamlit Community Cloud, the application initially encountered a Python package import problem. This issue was resolved by configuring CodeLens Lite as an installable Python package.

Deployment testing also revealed that SQLite history records remained available after a browser refresh but were lost following an application reboot.

This experience taught me that an application working correctly in a local environment may still produce unexpected results when deployed to a different environment.

Although software quality was the primary focus of this course, retaining the existing SQLite architecture involved a quality trade-off. Given the remaining project time, I considered documenting the persistence limitation more practical than introducing a late-stage database migration.

This decision was made with the agreement of the team. The tested cloud deployment does not satisfy acceptance criterion AC-07.8 regarding persistence across application restarts.

The limitation remains unresolved and should be addressed in future development through persistent cloud storage or a managed database service.

## 8. Future Improvements

In future software engineering projects, I would:

- Introduce integration testing earlier.
- Design more boundary-value and negative test cases.
- Establish automated quality gates from the beginning.
- Perform regular dependency security audits.
- Encourage independent testing between team members.
- Maintain documentation alongside implementation changes.
- Record AI usage and verification activities consistently.
- Test deployment environments earlier in the development lifecycle.
- Evaluate persistent storage requirements before selecting a database architecture for cloud deployment.

## 9. Final Reflection

The most important lesson I learned from this project
is that software quality requires a combination of
automated verification, independent testing, collaboration
and continuous improvement.

CI/CD pipelines provide consistent and repeatable checks,
while human judgment remains essential for evaluating
requirements, unexpected behavior and the limitations
of automated tools.

## 10. Supporting Evidence

- [Phase 4 Test Results](../phase4/K4-test-results.md)
- [McCabe Complexity Analysis](../phase4/K4-mccabe.md)
- [UC-07 and UC-08 Documentation](../uc-07-uc-08-history.md)
- [AI Usage Record](../dir/tahiryanbul.md)
- [CI Workflow](../../.github/workflows/ci.yml)
- [History Module](../../codelens/history/)
- [History Tests](../../tests/history/)
- [PR #45 – Cloud Deployment Fix](https://github.com/tahiryanbul/codelens-lite/pull/45)
- [PR #46 – UI Improvements and Peer Review](https://github.com/tahiryanbul/codelens-lite/pull/46)
- [PR #47 – Gemini Integration and Privacy Consent](https://github.com/tahiryanbul/codelens-lite/pull/47)
