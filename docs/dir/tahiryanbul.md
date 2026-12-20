
# DIR – AI Usage Record

**Author:** tahiryanbul  
**Role:** K4 – Analysis History and DevOps

| Tarih | Phase | AI aracı | Görev | Prompt özeti | Ne kadarı kullanıldı / nasıl değiştirildi | Doğrulama |
|---|---|---|---|---|---|---|
| 11–12.11.2026 | 1 | ChatGPT | Repository kurulumu, CI/CD, branch protection, Kanban | Proje ortamının ve GitHub altyapısının kurulması için adım adım destek istendi. | AI tarafından önerilen yapılandırmalar ve terminal komutları kullanıldı. | GitHub Actions, pre-commit ve repository ayarları kontrol edildi. |
| 12.11.2026 | 2 | ChatGPT | UC-07/08 kabul kriterleri, ER diyagramı, quality gates ve risk analizi | Proje gereksinimlerine göre K4 dokümantasyonunun hazırlanması istendi. | AI tarafından oluşturulan dokümantasyon taslağı kullanıldı. | Dosya GitHub branch'ine gönderildi ve CI kontrolleri gerçekleştirildi. |
| 25.11.2026 | 3 | ChatGPT | ADR-004 ve SQLite tasarımı | SQLite ve JSON seçeneklerinin karşılaştırılması, ortak veri modeline uygun veritabanı tasarımı istendi. | AI tarafından önerilen ADR metni ve üç tabloluk veritabanı şeması kullanıldı. | Ortak models.py incelendi. SQLite tabloları ve foreign key kontrolü doğrulandı. |
| 25.11.2026 | 3 | ChatGPT | UC-07 ve UC-08 geliştirme | Analiz kaydetme, listeleme, tekrar eden kayıtları tespit etme ve analiz karşılaştırma kodları istendi. | AI tarafından üretilen Python kodları kullanıldı. | 15 birim test başarıyla çalıştırıldı. Ruff, Radon ve Bandit kontrolleri yapıldı. |
| 25.11.2026 | 3 | ChatGPT | Streamlit arayüzü ve demo | History ve Compare ekranlarının oluşturulması istendi. | AI tarafından üretilen arayüz ve örnek veri kodları kullanıldı. | Tarayıcıda iki örnek analiz kaydedildi ve karşılaştırıldı. Kalite puanı 73'ten 100'e yükseldi. |
| 25.11.2026 | 3 | ChatGPT | Otomatik arayüz testleri | Coverage değerinin artırılması için Streamlit AppTest testleri istendi. | AI tarafından üretilen beş arayüz testi kullanıldı. | History coverage %49'dan %86'ya yükseldi. 20 History testi başarılı oldu. |
| 25.11.2026 | 3 | ChatGPT | CI/CD ve Git işlemleri | Quality gate entegrasyonu, merge, stash, commit ve format sorunları için destek istendi. | Önerilen CI yapılandırması ve Git komutları kullanıldı. | Yerel projede 21 test başarılı oldu. Coverage %87.25, Ruff 0 hata ve Bandit 0 High bulgu olarak ölçüldü. Pre-commit kontrolleri başarılı oldu. |
| 26.11.2026 | 3 | ChatGPT | Peer code review - K3 PR #20 | AI modülünün kod farklarının incelenmesi ve kalite sorunlarının belirlenmesi istendi. | AI destekli inceleme sonucunda timeout, eksik SDK ve eski öneri durumuna ilişkin üç yorum gönderildi. | PR dosyaları ve ilgili kod satırları incelendi. Request Changes gönderildi. |
| 09.12.2026 | 4 | ChatGPT | White-box testing | History modülündeki eksik satır ve dalların test edilmesi istendi. | AI tarafından önerilen AppTest, monkeypatch ve tmp_path testleri kullanıldı. SQLite rollback testi eklendi. | 31 History testi başarılı. 181 statement ve 36 branch tamamen kapsandı. |
| 09.12.2026 | 4 | ChatGPT | McCabe ve CFG | En karmaşık iki History fonksiyonunun manuel CC hesabı ve kontrol akış grafikleri istendi. | AI destekli hesaplamalar ve Mermaid diyagramları rapora aktarıldı. | Karar noktaları ve CFG hesapları Radon sonuçlarıyla karşılaştırıldı. Her iki fonksiyon CC 7. |
| 09.12.2026 | 4 | ChatGPT | Bug detection and fixing | Eksik hata geri bildiriminin test edilmesi ve düzeltilmesi istendi. | Regresyon testi ve Streamlit warning düzeltmesi kullanıldı. | Test düzeltmeden önce başarısız, sonra başarılı oldu. Issue #27 ve ce8f880 commit'i oluşturuldu. |
| 09.12.2026 | 4 | ChatGPT | Dependency security | pip-audit bulgularının değerlendirilmesi ve uyumlu bağımlılık sürümlerinin belirlenmesi istendi. | Önerilen sürümler ayrı sanal ortamda aşamalı olarak denendi. Requirements dosyaları güncellendi. | Uygulama bağımlılık taraması 73 bildirilen bulgudan 0 bulguya indi. pip check ve 109 regresyon testi başarılı. |
| 09.12.2026 | 4 | ChatGPT | Streamlit API compatibility | Deprecated parametrelerin güncel API ile değiştirilmesi istendi. | Beş use_container_width parametresi width="stretch" ile değiştirildi. | Git diff, Ruff, 109 regresyon testi ve History %100 coverage ile doğrulandı. |
| 09.12.2026 | 4 | ChatGPT | CI/CD quality gates | Ingest coverage, Radon eşiği ve bağımlılık güvenlik kontrollerinin CI sistemine eklenmesi istendi. | Önerilen workflow ve Python complexity gate scripti kullanıldı. | Ingest coverage %97.20. CC 10, CC 11 ve geçersiz syntax testleri başarılı. Main CI #73 başarılı. |
| 09.12.2026 | 4 | ChatGPT | Black-box testing - K2 | UC-03/04 için beklenen CC, rank, security ve quality score değerlerine dayalı testler istendi. | AI destekli test girdileri ve toplu API test scripti kullanıldı. | af6effb commit'inde 8/8 test başarılı. İlk UI kontrolleri ayrıca gerçekleştirildi. |
| 09.12.2026 | 4 | ChatGPT | Follow-up code review - K3 | Önceki PR yorumlarına yapılan düzeltmelerin bağımsız doğrulanması istendi. | AI destekli test komutları ve follow-up review metni kullanıldı. | fb8bb3f commit'inde 151 passed, 1 xfailed, coverage %76.01. Timeout testinin sınırları ve maskeleme riski belirtildi. |
| 09.12.2026 | 4 | ChatGPT | Test reporting and documentation | Test, güvenlik, CI ve review sonuçlarının raporlanması istendi. | AI tarafından hazırlanan Markdown rapor taslakları ve issue metinleri kullanıldı. | Raporlanan ölçümler terminal çıktıları, commit kimlikleri ve GitHub Actions sonuçlarıyla karşılaştırıldı. |
| 15.12.2026 | 4 | Codex | K4 dokümantasyonu ve test doğrulaması | Phase 4 çalışmalarının belgelenmesi ve GitHub bağlantısının paylaşılması istendi. | Codex, commit geçmişini ve test raporlarını inceleyerek bu kaydı ve UC-07/08 belgesini güncelledi. | Ana uygulama bağlantıları kod üzerinden kontrol edildi. Geçici ortamda History testleri tekrarlandı. |
| 15.12.2026 | 4 | ChatGPT | PR verification and merge conflict resolution | Önceki phase'lerden kalan işlerin belirlenmesi, PR #33, #35 ve #36'nın incelenmesi ve DIR dosyasındaki merge conflict'in çözülmesi istendi. | AI destekli PR incelemesi, merge sıralaması ve birleştirilmiş dokümantasyon taslağı hazırlandı. | GitHub PR durumları, code review kayıtları, CI sonuçları ve dosya farkları incelendi. PR #35 ve #33 kullanıcı tarafından merge edildi. PR #36 için conflict çözümü ve yeniden doğrulama bekleniyor. |
| 16.12.2026 | 4 | ChatGPT | PR #36 peer review resolution and integration regression testing | Review isteklerinin incelenmesi, BUG-K4-01 dokümantasyonunun güncellenmesi ve ana uygulama için AppTest regresyon testi hazırlanması istendi. | AI tarafından önerilen test kodu, dokümantasyon metni ve doğrulama komutları kullanıldı. Test kodu gerçek Streamlit giriş noktasını çalıştıracak ve geçici SQLite veritabanı kullanacak şekilde hazırlandı. | 29 hedefli regresyon testi, 1 entegrasyon testi, 61 History testi ve 297 proje testi başarılı. History coverage %100, genel coverage %98, app.py coverage %86. XFAIL bulunmuyor. Ruff lint, Radon, Bandit medium/high ve detect-secrets kontrolleri başarılı. |
| 16.12.2026 | 5 | ChatGPT | Post-merge verification and documentation closure | PR #36 merge durumunun, CI sonuçlarının ve önceki phase belgelerinin güncelliğinin kontrol edilmesi istendi. | AI destekli GitHub incelemesi ve dokümantasyon güncelleme taslakları kullanıldı. | PR #36 onayı, cdeccac merge commit'i ve başarılı GitHub Actions quality job doğrulandı. Kullanıcının yerel test çıktısında 297 başarılı test, %98 genel coverage ve %100 History coverage görüldü. |

## Phase 4 – K4 çalışmaları

9 Aralık 2026 tarihli çalışmalar aşağıda özetlenmiştir. AI kullanım kayıtlarının tarihleri ilgili çalışma veya dokümantasyon güncelleme tarihlerini göstermektedir.

- [Test raporuna](../phase4/K4-test-results.md) göre 11 yeni testle History test sayısı 20'den 31'e çıktı. SQLite yazma hatasında üç tabloda da kısmi kayıt kalmadığı doğrulandı. #27 kapsamında yüklenemeyen kayıtlar için uyarı eklendi.
- [McCabe analizinde](../phase4/K4-mccabe.md) 18 kod bloğunun ortalama karmaşıklığı 2,94, en yüksek değeri 7 olarak ölçüldü.
- [CI iş akışına](../../.github/workflows/ci.yml) kapsam eşikleri, karmaşıklık ve bağımlılık kontrolleri eklendi.
- `8f947b7` ile History integration branch'inde analiz raporundan kaydetme, Geçmiş ve Karşılaştır sekmeleri bağlandı. [UC-07 ve UC-08 belgesi](../uc-07-uc-08-history.md) bu akışı açıklar.

### 15 Aralık 2026 doğrulaması

`requirements-dev.txt` ile kurulan geçici ortamda `python -m pytest tests/history -q --cov=codelens.history --cov-branch` çalıştırıldı.

İlk çalıştırmada bir arayüz testi zaman aşımına uğradı. Tekrarda 55 test geçti, 1 test beklenen başarısızlık (XFAIL) olarak sonuçlandı.

History modülünde 181 ifadenin ve 36 dalın tamamı çalıştırıldı (%100). Bu ölçüm K2 kara kutu testlerini de içerir.

Bu sonuçlar BUG-K4-01 düzeltmesinin main branch'ine alınmasından önceki doğrulamayı temsil eder.

### BUG-K4-01 resolution

[PR #35](https://github.com/tahiryanbul/codelens-lite/pull/35) resolves the duplicate function matching defect.

Repeated function names are indexed by source order without modifying the shared data model or database schema.

Reported PR verification results:

- Four additional regression tests.
- K2 History black-box tests: 25 passed.
- History tests: 60 passed.
- History statement coverage: 100% (191/191).
- History branch coverage: 100% (38/38).
- Full regression suite: 296 passed.
- Overall coverage: 96.17%.
- Ruff: passed.
- New indexing function cyclomatic complexity: 3 (Rank A).

PR #35 was approved, passed CI and was merged into main on 15 December 2026. The subsequent main CI run also passed.

The previous XFAIL result is retained above as historical testing evidence, not as a current unresolved defect.

### 16 December 2026 – PR #36 peer review verification

The reviewer requested updated BUG-K4-01 documentation and an automated main application integration test.

Both requests were addressed locally.

- PR #35 inclusion verified through merge commit `e994e3a`.
- Duplicate-function and K2 black-box regression tests: 29 passed.
- BB08-11: PASS, no longer XFAIL.
- Main application integration regression test: passed.
- History tests: 61 passed.
- History statement coverage: 100% (191/191).
- History branch coverage: 100% (38/38).
- Full regression suite: 297 passed, 0 XFAIL.
- Overall combined coverage: 98%.
- Main application combined coverage: 86%.
- Ruff lint, Radon, Bandit medium/high severity scan and detect-secrets: passed.

Compared with the main baseline at commit `6887a7c`, the measured application coverage increased from 58% to 86%, and overall combined coverage increased from 95% to 98%.

The AI-generated integration test was verified through local execution. It simulates file upload while exercising the real analysis pipeline, SQLite persistence, History retrieval and comparison UI.

The reviewer approved commit `d7f35b9`, and the remote CI quality job passed. PR #36 was merged into main on 16 December 2026 through merge commit `cdeccac`. Post-merge CI and local regression testing also passed.

### Integration status

- PR #18: merged.
- PR #35: merged.
- PR #33: merged.
- PR #36: approved, CI passed and merged into main on 16 December 2026 (`cdeccac`).
- K4 History and Compare integration: completed.
- Post-merge regression verification: 297 passed, 0 XFAIL.
- Post-merge overall combined coverage: 98%.
- History statement and branch coverage: 100%.
- Main application combined coverage: 86%.
- Post-merge GitHub Actions quality job: passed.
- Full K3 and K4 application integration: completed.
- PR #20 (K3 AI integration): merged.
- PR #42 (duplicate ZIP path validation): merged.
- PR #39 (K4 documentation closure): merged.
- Final documentation merge commit: `6ec6632`.
- Post-merge GitHub Actions CI: passed.
- Cloud deployment: completed on the test application on 20 December 2026. Nine manual smoke checks passed. SQLite persistence limitation and pending cloud AI verification are documented below.

### 17 December 2026 – Final Integrated System Verification

The final integrated system was verified locally at commit `7e10752` using Python 3.12.16 on macOS.

The verification included the complete regression suite, combined statement and branch coverage, static analysis, dependency auditing and pre-commit checks.

| Metric | Result |
|---|---|
| Passed tests | 387 |
| Failed tests | 0 |
| XFAIL | 0 |
| Warnings | 3 |
| Overall combined coverage | 93% |
| History statement and branch coverage | 100% |
| Ingest coverage | 100% |
| Main application combined coverage | 87% |
| AI UI combined coverage | 46% |
| Average cyclomatic complexity | 2.70 |
| Maximum cyclomatic complexity | 9 |
| Ruff lint and format | PASS |
| Complexity quality gate | PASS |
| Bandit medium/high severity scan | No findings |
| Dependency vulnerability audit | No known vulnerabilities found |
| Dependency compatibility | PASS |
| Pre-commit checks | PASS |

The final integrated application was demonstrated during the project presentation on 17 December 2026.

The previously reported K4 integration baseline of 297 passing tests and 98% overall combined coverage is retained as historical evidence. The final system includes additional AI functionality and therefore has a different coverage denominator.

On 19 December 2026, PR #39 was merged into main through commit `6ec6632`. The subsequent GitHub Actions CI run completed successfully.

## Limitations

- The standalone `history_demo.py` uses sample analysis results rather than integrated analysis output.
- AI-generated code was checked through automated tests, static analysis and selected browser tests.
- Full code coverage does not guarantee defect-free software or exhaustive input coverage.
- Dependency audit results reflect known vulnerabilities reported at the time of scanning.
- Streamlit AppTest timeouts were observed in earlier verification runs. Their root causes were not conclusively established.
- K4 black-box testing of K2 covered eight selected API-level scenarios and limited UI-level checks.
- K3 review identified residual masking and timeout verification limitations at the reviewed revision.
- BUG-K4-01 is fixed, but matching repeated function names by source order may become ambiguous if their relative order changes between versions.
- Historical coverage and regression results refer to different commits and test environments. They do not represent a single final integrated system measurement.
- Full application integration and basic cloud smoke testing are complete. SQLite persistence across application reboots is not guaranteed. Cloud Gemini verification remains pending.
- Automated AI UI coverage was 46% at the 17 December baseline and reached 50% on the locally tested Gemini branch. Further UI test improvement remains possible.
- The AI module retains a 20-second request timeout and a 200-line function input limit. Longer or more complex requests may not produce suggestions within the configured limits.
- Exact historical AI model versions were not recorded.
- Formal D, I, R assessments are being prepared separately in the AI Use Declaration using the official DIR guide.

## 20 December 2026 – Deployment, Peer Review and AI Integration

| Date | Phase | AI Tool | Task | Interaction and AI Contribution | Human Verification |
|---|---|---|---|---|---|
| 20.12.2026 | 4 | ChatGPT | Cloud deployment troubleshooting | AI assisted with diagnosing the package import failure, proposing Python packaging configuration and preparing deployment verification commands. | K4 performed isolated installation, regression testing, cloud deployment and nine manual smoke checks. PR #45 was merged. |
| 20.12.2026 | 4 | ChatGPT | SQLite persistence limitation | AI assisted with evaluating persistence alternatives and documenting the observed deployment limitation. | K4 observed that saved records survived browser refresh but were lost after an application reboot. The team agreed to document the limitation instead of introducing a late database migration. |
| 20.12.2026 | 5 | ChatGPT | Gemini provider integration | AI assisted with provider implementation, configuration, privacy consent, automated tests, troubleshooting and technical documentation. | K4 executed local tests, verified a live request using synthetic code, inspected the Streamlit suggestion interface and submitted the implementation for K3 peer review. |
| 20.12.2026 | 5 | ChatGPT | PR #46 peer review | AI assisted with identifying a comparison chart category collision, preparing a reproduction test and reviewing the developer's correction. | K4 independently reproduced the failure, requested changes, inspected the correction, repeated the same test successfully and ran 419 regression tests before approving the PR. |
| 20.12.2026 | 5 | ChatGPT | Gemini peer review corrections | AI assisted with interpreting K3 review feedback, correcting provider selection priority, preparing regression tests, verifying the masking and consent flow, and updating technical documentation. | K4 executed the tests, inspected the corrected implementation and submitted the changes for renewed K3 review. K3 approved the implementation and PR #47 was merged. |
| 20.12.2026 | 5 | ChatGPT | Final integrated regression verification | AI assisted with preparing verification commands, interpreting test and coverage results, comparing historical metrics and checking GitHub Actions status. | K4 executed local verification commands. All 440 tests passed with 96% overall combined coverage. The post-merge CI workflow completed successfully. |
| 20.12.2026 | 5 | ChatGPT | Lessons Learned documentation | AI assisted with organizing technical evidence, drafting the English document and structuring project lessons. | K4 provided personal observations about deployment, peer review, masking limitations and the trade-off between software quality and project time management. |
| 20.12.2026 | 5 | ChatGPT | Demo Scenario documentation | AI assisted with reconstructing and organizing the demonstration scenario and separating presentation evidence from subsequent verification results. | K4 confirmed personally demonstrating History and Comparison, saving and comparing two analyses, and not recalling any major demonstration failure. |
| 20.12.2026 | 5 | ChatGPT | Supporting Learning documentation | AI translated and organized the author's personal Turkish responses in English. | K4 provided the original personal reflections, learning experiences and statements of independent capabilities. AI was not used to generate the underlying personal answers. |
| 20.12.2026 | 5 | ChatGPT | Final technical documentation | AI assisted with reviewing and updating ADR-003, Phase 4 verification records and DIR documentation using observed test results and GitHub evidence. | K4 manually applied the documentation changes, executed Git verification commands and checked dependency consistency. |

### Deployment Verification

PR #45 introduced Python package installation support through
pyproject.toml and requirements.txt.

The deployment packaging fix was merged into main at commit 0a8ef29.

The Streamlit Community Cloud test application was successfully launched.
Nine manual smoke checks passed, covering upload, validation, analysis,
reporting, history, comparison and browser refresh.

A separate application reboot test revealed loss of saved SQLite records.
The team accepted this as a documented deployment limitation.
Persistent cloud storage remains a future improvement.

### PR #46 Peer Review

The initial review identified a chart category collision affecting
different files containing functions with the same name.

The independent reproduction used:

- a.py::calculate: CC 8 to 3.
- b.py::calculate: CC 2 to 6.

Before the correction, two distinct functions produced only one unique
chart category. K4 submitted a Request Changes review.

The developer corrected the issue in commit 91275d5 and added a
regression test.

The unchanged reproduction test subsequently passed with two distinct
categories.

Final local verification at commit 4e29444:

- 419 tests passed.
- Overall combined coverage: 94%.
- History UI combined coverage: 99%.
- Ruff lint and formatting: PASS.
- Detect Secrets: PASS.
- Radon complexity gate: PASS.

PR #46 was approved and merged into main at commit b312200.

### Gemini Provider Contribution

K4 contributed an optional Gemini provider to support cloud-based
AI suggestions while retaining Anthropic and Ollama integrations.

The implementation includes configurable provider and model selection,
explicit Gemini consent, sanitized error handling and automated tests.

Local verification before integration with PR #46:

- 18 additional automated tests.
- 405 tests passed.
- Overall combined coverage: 93%.
- Gemini and provider module coverage: 100%.
- Ruff lint and formatting: PASS.
- Detect Secrets: PASS.
- Radon complexity gate: PASS.

A live request using synthetic Python code completed in 3.01 seconds
and produced a suggestion reducing cyclomatic complexity from 2 to 1.
The suggestion was also displayed in the local Streamlit interface.

The Gemini branch was subsequently updated with the deployment and UI
changes from main and submitted for K3 peer review.

At the initial recording stage, Gemini peer approval and final integrated
regression evidence were pending. Both were subsequently completed
on 20 December 2026.

Following K3 review feedback, the automatic provider selection policy
was corrected to prioritize Ollama. Gemini requires explicit provider
selection and is not selected automatically.

Additional automated tests verified provider selection behavior and
the masking and consent flow using synthetic sensitive values.

K3 approved the corrected implementation and PR #47 was merged
into main through commit `e2ca1ee`.

Cloud Gemini activation and live cloud verification remain pending.

### Additional Limitations

- Cloud SQLite persistence across application reboots is not guaranteed.
- The comparison chart correction was verified through source inspection
  and automated data-level testing, not a separate browser visual test.
- Source masking does not guarantee complete removal of sensitive data.
- AI-generated refactoring suggestions require human review.
- Free-tier availability, quotas and applicable Gemini usage terms
  require confirmation before cloud activation.
- Coverage and regression measurements refer to their respective
  tested revisions and must not be treated as one final system result.

## 20 December 2026 – Final Verification and Phase 5 Documentation

### Final Integrated Regression Verification

Following the Gemini integration merge, K4 executed final local
regression and quality verification commands on main at commit
`e2ca1ee`.

| Metric | Result |
|---|---|
| Passed tests | 440 |
| Failed tests | 0 |
| Warnings | 3 |
| Test duration | 8.76 seconds |
| Overall combined coverage | 96% |
| History UI combined coverage | 99% |
| Other History modules combined coverage | 100% |
| Gemini and provider combined coverage | 100% |
| AI UI combined coverage | 76% |
| Ruff lint and format | PASS |
| Radon complexity gate | PASS |
| Bandit medium/high severity scan | PASS |
| Production dependency audit | PASS |
| Development dependency audit | PASS |
| Post-merge GitHub Actions CI | SUCCESS |

No known vulnerabilities were reported in the audited dependencies.
The local CodeLens Lite package was excluded from the dependency
vulnerability audit because it was not available on PyPI.

Dependency consistency was confirmed separately after the merge
of documentation PR #43.

AI assisted with preparing verification commands, interpreting
the results and organizing the technical evidence.

The commands were executed by K4 in the local development environment.

### Peer Review and Documentation Closure

PR #47 was approved by K3 following the provider selection and
privacy-related corrections.

ADR-003 Revision 2 was accepted through the peer review process.

PR #43 was approved by K1 and merged into main through commit
`bf392b7`, completing the previous K4 documentation integration.

The final ADR-003 and Phase 4 verification records were subsequently
updated to reflect the accepted architecture decision and final
regression evidence.

### Phase 5 Documentation

The following individual K4 documents were prepared with AI assistance:

- [Lessons Learned](../phase5/K4-lessons-learned.md)
- [Demo Scenario](../phase5/K4-demo-scenario.md)
- [Supporting Learning](../phase5/K4-supporting-learning.md)

AI assisted with English drafting, document organization, technical
evidence consolidation and translation.

K4 supplied personal observations and confirmed relevant demonstration
details. The Supporting Learning answers originated from K4's own
Turkish responses and were translated and organized with AI assistance.

### Remaining Limitations

- The tested cloud deployment does not satisfy AC-07.8 regarding
  persistence across application restarts.
- The team agreed to retain the SQLite architecture and document
  the persistence limitation.
- Gemini cloud activation and verification remain pending.
- K3 technical approval does not constitute instructor authorization
  for external AI provider usage.
- AI-generated code and documentation require human verification.
- Formal work-package-level D, I and R assessments are maintained
  separately in the AI Use Declaration.

### Evidence

- [PR #43 – K4 Documentation Closure](https://github.com/tahiryanbul/codelens-lite/pull/43)
- [PR #47 – Gemini Provider Integration](https://github.com/tahiryanbul/codelens-lite/pull/47)
- [K3 Peer Review Approval](https://github.com/tahiryanbul/codelens-lite/pull/47#pullrequestreview-6430667932)
- [Post-Merge CI Run #138](https://github.com/tahiryanbul/codelens-lite/actions/runs/50637895931)
- [ADR-003](../adr/ADR-003.md)
- [K4 Test Results](../phase4/K4-test-results.md)