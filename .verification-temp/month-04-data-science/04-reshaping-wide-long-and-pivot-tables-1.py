from io import StringIO

import pandas as pd


MONTHLY_TARGETS = """region,category,jan_target,feb_target,mar_target,owner_email
North,Books,12000,13000,12500,north-books@example.com
North,Games,8000,8500,8700,north-games@example.com
South,Books,7000,7200,7600,south-books@example.com
South,Games,5400,5600,5900,south-games@example.com
"""


def load_targets(csv_text: str) -> pd.DataFrame:
    return pd.read_csv(StringIO(csv_text), dtype=str)


def make_long_targets(targets: pd.DataFrame) -> pd.DataFrame:
    public_columns = ["region", "category", "jan_target", "feb_target", "mar_target"]
    safe_targets = targets.loc[:, public_columns].copy()

    long_targets = safe_targets.melt(
        id_vars=["region", "category"],
        value_vars=["jan_target", "feb_target", "mar_target"],
        var_name="month",
        value_name="target",
    )
    long_targets["month"] = long_targets["month"].str.replace("_target", "", regex=False)
    long_targets["target"] = pd.to_numeric(long_targets["target"], errors="raise")
    return long_targets


def make_target_matrix(long_targets: pd.DataFrame) -> pd.DataFrame:
    matrix = long_targets.pivot_table(
        index="category",
        columns="month",
        values="target",
        aggfunc="sum",
        fill_value=0,
    )
    return matrix.loc[:, ["jan", "feb", "mar"]]


targets = load_targets(MONTHLY_TARGETS)
long_targets = make_long_targets(targets)
target_matrix = make_target_matrix(long_targets)

print(long_targets)
print(target_matrix)