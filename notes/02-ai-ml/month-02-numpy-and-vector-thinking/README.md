# Month 02: NumPy And Vector Thinking

## 🎯 Month Goal

By the end of this month, learners can explain why arrays matter in AI and ML work, use NumPy arrays safely, inspect shape and dtype, transform numeric features, normalize data without leakage, and build a small feature transformation project that is ready for later pandas and scikit-learn lessons.

## Required Prior Knowledge

- Core Python lists, dictionaries, functions, files, and exceptions.
- Basic CSV reading and report writing from AI/ML Month 01.
- Comfort with arithmetic, percentages, and simple averages.
- Awareness that sensitive data, labels, and split boundaries must be protected.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Array mental models, shape, and dtype | Convert numeric records into trustworthy arrays. |
| 2 | Indexing, slicing, masks, and vectorized operations | Inspect and filter data without fragile loops. |
| 3 | Broadcasting, scaling, and feature engineering | Build reusable transformations with clear assumptions. |
| 4 | Leakage-safe normalization and capstone project | Produce a feature transformation notebook-style report. |

## 📚 Lessons

1. `01-arrays-as-feature-tables.md`
2. `02-shape-dtype-and-numeric-trust.md`
3. `03-indexing-slicing-and-masks.md`
4. `04-vectorized-operations-and-broadcasting.md`
5. `05-scaling-normalization-and-leakage-safety.md`
6. `06-feature-transformation-notebook-capstone.md`

## 🧪 Capstone

Build a **feature transformation notebook-style project** for a small customer-support dataset. The project should:

- Load numeric feature rows into NumPy arrays.
- Validate expected column order, shape, and dtype.
- Create boolean masks for safe subsets.
- Derive features such as text length buckets, response delay hours, and account age groups.
- Normalize training data without using validation or future information.
- Save transformation metadata as JSON so later model experiments are reproducible.
- Explain privacy, leakage, and operational risks in plain English.

## 🧼 Quality Gates

- Learner can explain an array as a compact table of same-kind values.
- Learner can inspect `shape`, `ndim`, and `dtype` before transforming data.
- Learner can use masks and vectorized operations without hiding data-quality problems.
- Learner can explain broadcasting with a real feature-scaling example.
- Learner can fit normalization values on training data only.
- Learner can document transformation assumptions for future model training.

## 🔗 Core References

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [NumPy documentation](https://numpy.org/doc/)
- [NumPy absolute beginner guide](https://numpy.org/doc/stable/user/absolute_beginners.html)
- [NumPy broadcasting guide](https://numpy.org/doc/stable/user/basics.broadcasting.html)
