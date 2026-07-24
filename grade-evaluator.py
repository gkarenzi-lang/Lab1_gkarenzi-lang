import csv
import sys
import os

def load_csv_data():
    """
    Prompts the user for a filename, checks if it exists,
    and extracts all fields into a list of dictionaries.
    """
    filename = input("Enter the name of the CSV file to process (e.g., grades.csv): ")

    if not os.path.exists(filename):
        print(f"Error: The file '{filename}' was not found.")
        sys.exit(1)

    assignments = []

    try:
        with open(filename, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                # Convert numeric fields to floats for calculations
                assignments.append({
                    'assignment': row['assignment'],
                    'group': row['group'],
                    'score': float(row['score']),
                    'weight': float(row['weight'])
                })
        return assignments
    except Exception as e:
        print(f"An error occurred while reading the file: {e}")
        sys.exit(1)


def evaluate_grades(data):
    """
    'data' is a list of dictionaries containing the assignment records.

    Implements:
      a) Score range validation (0-100)
      b) Weight validation (Total=100, Summative=40, Formative=60)
      c) Final Grade + GPA calculation
      d) Pass/Fail decision (>=50% in BOTH categories)
      e) Resubmission logic (highest-weight failed formative(s))
      f) Prints final decision
    """
    print("\n--- Processing Grades ---")

    # --- Edge case: empty CSV (e.g. freshly reset by organizer.sh) ---
    if not data:
        print("Error: No assignment data found. The CSV file appears to be empty.")
        print("Please add grade records to the CSV before running the evaluator.")
        sys.exit(1)

    # ------------------------------------------------------------------
    # a) Grade Validation: every score must be within 0-100
    # ------------------------------------------------------------------
    invalid_scores = [a for a in data if a['score'] < 0 or a['score'] > 100]
    if invalid_scores:
        print("Error: The following assignments have scores outside the valid 0-100 range:")
        for a in invalid_scores:
            print(f"  - {a['assignment']}: {a['score']}")
        sys.exit(1)

    # ------------------------------------------------------------------
    # b) Weight Validation: Total = 100, Summative = 40, Formative = 60
    # ------------------------------------------------------------------
    formative = [a for a in data if a['group'].strip().lower() == 'formative']
    summative = [a for a in data if a['group'].strip().lower() == 'summative']

    unknown_group = [a for a in data if a['group'].strip().lower() not in ('formative', 'summative')]
    if unknown_group:
        print("Error: The following assignments have an unrecognized 'group' value "
              "(expected 'Formative' or 'Summative'):")
        for a in unknown_group:
            print(f"  - {a['assignment']}: {a['group']}")
        sys.exit(1)

    total_weight = sum(a['weight'] for a in data)
    formative_weight = sum(a['weight'] for a in formative)
    summative_weight = sum(a['weight'] for a in summative)

    weight_errors = []
    if abs(total_weight - 100) > 1e-9:
        weight_errors.append(f"Total weight is {total_weight}, expected exactly 100.")
    if abs(formative_weight - 60) > 1e-9:
        weight_errors.append(f"Formative weight is {formative_weight}, expected exactly 60.")
    if abs(summative_weight - 40) > 1e-9:
        weight_errors.append(f"Summative weight is {summative_weight}, expected exactly 40.")

    if weight_errors:
        print("Error: Weight validation failed:")
        for err in weight_errors:
            print(f"  - {err}")
        sys.exit(1)

    # ------------------------------------------------------------------
    # c) Final Grade + GPA Calculation
    # ------------------------------------------------------------------
    # Each assignment contributes score * (weight / 100) points toward the
    # 0-100 Total Grade scale (weight is already expressed on a 0-100 scale).
    total_grade = sum(a['score'] * (a['weight'] / 100) for a in data)
    gpa = (total_grade / 100) * 5.0

    # Category percentages (weighted average within each category, 0-100 scale)
    formative_pct = (sum(a['score'] * a['weight'] for a in formative) / formative_weight) if formative_weight else 0
    summative_pct = (sum(a['score'] * a['weight'] for a in summative) / summative_weight) if summative_weight else 0

    # ------------------------------------------------------------------
    # d) Pass/Fail Decision: must be >= 50% in BOTH categories
    # ------------------------------------------------------------------
    passed = formative_pct >= 50 and summative_pct >= 50
    status = "PASSED" if passed else "FAILED"

    # ------------------------------------------------------------------
    # e) Resubmission Logic
    # Failed formative assignments (score < 50). Resubmission is offered
    # for the failed formative assignment(s) with the highest weight.
    # Ties (same highest weight) are all shown.
    # ------------------------------------------------------------------
    failed_formatives = [a for a in formative if a['score'] < 50]
    resubmission_candidates = []
    if failed_formatives:
        highest_weight = failed_formatives[0]['weight']
        for a in failed_formatives:
            if a['weight'] > highest_weight:
                highest_weight = a['weight']
        resubmission_candidates = [a for a in failed_formatives if a['weight'] == highest_weight]

    # ------------------------------------------------------------------
    # f) Print Report
    # ------------------------------------------------------------------
    print(f"\nFormative Score: {formative_pct:.2f}% (weight sum: {formative_weight})")
    print(f"Summative Score: {summative_pct:.2f}% (weight sum: {summative_weight})")
    print(f"Total Grade:     {total_grade:.2f}/100")
    print(f"GPA:             {gpa:.2f}/5.0")
    print(f"\nFinal Status: {status}")

    # Resubmission is offered whenever a formative assignment individually
    # scored below 50, regardless of the overall pass/fail outcome.
    if failed_formatives:
        print("\nEligible for Resubmission (highest-weight failed formative assignment(s)):")
        for a in resubmission_candidates:
            print(f"  - {a['assignment']} (score: {a['score']}, weight: {a['weight']})")
    else:
        print("\nNo formative assignments are eligible for resubmission.")

    return {
        'total_grade': total_grade,
        'gpa': gpa,
        'formative_pct': formative_pct,
        'summative_pct': summative_pct,
        'status': status,
        'resubmission': resubmission_candidates,
    }


if __name__ == "__main__":
    # 1. Load the data
    course_data = load_csv_data()

    # 2. Process the features
    evaluate_grades(course_data)
