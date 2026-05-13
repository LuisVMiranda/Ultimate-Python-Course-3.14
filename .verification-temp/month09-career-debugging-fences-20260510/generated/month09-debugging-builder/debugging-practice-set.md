# Debugging Practice Set

## Empty checklist count
- Status: ready
- Symptom: A fictional checklist summary shows zero completed items.
- Reproduction:
  1. Create two fictional completed items.
  2. Run the summary function.
- Suspected cause: The filter checks the wrong status field.
- Regression test idea: Add a test for two completed fictional items.
- Safety boundary: Use fictional task names only.
