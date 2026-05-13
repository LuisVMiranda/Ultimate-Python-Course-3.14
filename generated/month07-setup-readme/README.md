# Ledger Tools

## Requirements

- Python 3.14 or later.
- A local CSV file that does not contain real customer data.

## Installation

Create a virtual environment, then install the local project during practice.

```console
python -m pip install -e .
```

## Quickstart

```console
ledger-tools review examples/sample-ledger.csv
```

Expected result: a short summary of rows, totals, and validation warnings.
