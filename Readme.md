# Lab 1: Grade Evaluator & Archiver

## Files
- `grade-evaluator. reads a CSV of assignment grades, validates it, calculates thepy` 
  final grade/GPA, determines PASSED/FAILED status, and reports formative resubmission
  eligibility.
- `organizer. archives `grades.csv` with a timestamped filename, resets the workspacesh` 
  with a fresh empty `grades.csv`, and logs each run to `organizer.log`.
- `grades. sample grade data used for testing.csv` 

## Requirements
- Python 3
- Bash (Linux/macOS, or WSL/Git Bash on Windows)

## Running the Python Grade Evaluator

```bash
python3 grade-evaluator.py
```

You will be prompted for a filename:

```
Enter the name of the CSV file to process (e.g., grades.csv): grades.csv
```

The CSV must have the columns: `assignment,group,score,weight`, where `group` is either
`Formative` or `Summative`.

The script will:
1. Validate that every score is between 0 and 100.
2. Validate that weights sum to exactly 100 overall (60 for Formative, 40 for Summative).
3. Calculate the Total Grade and GPA (`GPA = (Total Grade / 100) * 5.0`).
4. Determine PASSED/ a student must score at least 50% in **both** the FormativeFAILED 
   and Summative categories to pass.
5. Report which failed formative assignment(s) are eligible for resubmission (the
   highest-weight failed formative assignment(s); ties are all shown).

It also handles errors gracefully: a missing file, an empty CSV, invalid score ranges, and
incorrect weight totals all print a clear message and exit instead of crashing.

## Running the Archiver Shell Script

Make sure the script is executable (only needed once):

```bash
chmod +x organizer.sh
```

Run it from the directory containing `grades.csv`:

```bash
./organizer.sh
```

Each run will:
1. Create an `archive/` directory if it doesn't already exist.
2. Rename `grades.csv` to `grades_<timestamp>.csv` (e.g. `grades_20260724-180323.csv`) and
   move it into `archive/`. If the exact same timestamp already exists (e.g. running the
   script twice within the same second), a numeric suffix is appended so no file is ever
   overwritten.
3. Create a fresh, empty `grades.csv` in the current directory.
4. Append a line to `organizer.log` recording the timestamp, original filename, and the
   new archived filename.

## Suggested Workflow

```bash
python3 grade-evaluator.py    # evaluate the current batch of grades
./organizer.sh                # archive it and reset grades.csv for the next batch
```
