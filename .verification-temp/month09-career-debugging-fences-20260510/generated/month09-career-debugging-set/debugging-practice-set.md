# Debugging Interview Practice Set

Use these fictional cards to rehearse symptom, reproduction, cause, fix, test, and limitation explanations.

## Fictional invoice total skips discount
- Status: ready
- Symptom: A fictional invoice summary ignores a valid discount.
- Reproduction steps:
  1. Create a sanitized invoice with subtotal 5000 cents.
  2. Apply a 500-cent fictional discount.
  3. Compare the expected 4500 cents with the actual output.
- Suspected cause: The total function calculates subtotal but never subtracts the discount.
- Fix strategy: Subtract the validated discount after calculating the subtotal.
- Regression test idea: Add a unit test for subtotal 5000 and discount 500.
- Limitation: This test covers one discount path, not every currency or tax rule.
- Safety boundary: Use fictional invoice data only.

## Fictional task filter keeps archived items
- Status: ready
- Symptom: A fictional dashboard shows archived tasks as active.
- Reproduction steps:
  1. Create sanitized task rows with active and archived statuses.
  2. Run the active-task filter.
  3. Check that archived rows are not included.
- Suspected cause: The filter checks for deleted tasks but not archived tasks.
- Fix strategy: Require status to equal active before displaying the task.
- Regression test idea: Add a test with one active and one archived fictional task.
- Limitation: This does not prove permission or pagination behavior.
- Safety boundary: Use fictional task names and no private project boards.
