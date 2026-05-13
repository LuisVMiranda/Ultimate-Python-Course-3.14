from difflib import unified_diff


before = [
    "# Learning Log\n",
    "Stores practice entries locally.\n",
    "Uses sample data.\n",
]

after = [
    "# Learning Log\n",
    "Stores practice entries locally.\n",
    "Uses fictional sample data only.\n",
    "Not production ready.\n",
]

diff_lines = unified_diff(
    before,
    after,
    fromfile="README-before.md",
    tofile="README-after.md",
)

print("".join(diff_lines))
