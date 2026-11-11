# CodeLens Lite – Use Case Specifications

**Phase:** 1 – Team Formation and Environment Setup  
**Responsible Member:** K4  
**Module:** `history/`

---

## UC-07: Save and List Analysis History

### 1. Description
This use case allows the developer to save the results of a code analysis and view previously saved analysis records. The system stores analysis information so that users can access their analysis history later.

### 2. Actor
- Primary Actor: Developer

### 3. Preconditions
- The application is running.
- The developer has uploaded a valid Python file or ZIP file.
- At least one code analysis has been completed before saving a record.

### 4. Main Flow
1. The developer uploads source code to the application.
2. The system analyzes the uploaded code.
3. The system displays the analysis results.
4. The developer chooses to save the analysis.
5. The system stores the analysis record in the database.
6. The system displays a confirmation message.
7. The developer opens the analysis history section.
8. The system retrieves and displays previously saved analysis records.

### 5. Alternative Flows
- **A1 – No Previous History:** If no analysis records exist, the system displays an informative message indicating that the history is empty.
- **A2 – Save Failure:** If the system cannot save the analysis, it displays an error message without falsely confirming success.
- **A3 – Invalid Analysis Data:** If the analysis result is incomplete or invalid, the system prevents the record from being saved and informs the developer.

### 6. Postconditions
- The analysis record is stored in the database if the save operation succeeds.
- The saved record is available in the analysis history.
- Previously saved records remain accessible.

### 7. Acceptance Criteria
- The developer can save a completed analysis.
- Each saved record has a unique identifier.
- Each record stores the analysis date and time.
- The history page lists previously saved analyses.
- The system displays an appropriate message when the history is empty.
- Failed save operations are reported clearly.
- Saving a new analysis does not overwrite existing records.

---

## UC-08: Compare Two Previous Analyses

### 1. Description
This use case allows the developer to select two previously saved analysis records and compare their results. The system displays the differences in cyclomatic complexity and quality score.

### 2. Actor
- Primary Actor: Developer

### 3. Preconditions
- The application is running.
- At least two analysis records exist in the history.
- Both selected records contain valid analysis results.

### 4. Main Flow
1. The developer opens the analysis history section.
2. The system displays previously saved analysis records.
3. The developer selects two different analysis records.
4. The developer starts the comparison.
5. The system retrieves the selected analysis results.
6. The system compares their cyclomatic complexity values.
7. The system compares their quality scores.
8. The system displays the comparison results and differences.

### 5. Alternative Flows
- **A1 – Insufficient History:** If fewer than two analysis records exist, the system informs the developer that at least two records are required.
- **A2 – Same Record Selected:** If the developer selects the same record twice, the system requests two different records.
- **A3 – Missing Data:** If one of the selected records contains incomplete comparison data, the system displays an appropriate warning.
- **A4 – Record Not Found:** If a selected record cannot be retrieved, the system reports the error and does not display an incorrect comparison.

### 6. Postconditions
- The comparison results are displayed to the developer.
- The original analysis records remain unchanged.
- No existing history record is deleted or overwritten during comparison.

### 7. Acceptance Criteria
- The developer can select two different historical analysis records.
- The system compares cyclomatic complexity values.
- The system compares quality scores.
- The system displays the difference between the selected records.
- The system prevents comparison of the same record with itself.
- The system handles cases where fewer than two records exist.
- The comparison does not modify the original analysis records.

---

## 3. Scope Notes

- Analysis history is stored using SQLite.
- Each analysis record should have a unique identifier and a timestamp.
- UC-07 and UC-08 are implemented in the `history/` module.
- These use cases focus on saving, listing, and comparing analysis records.
- The actual implementation and database integration will be completed in later project phases.

