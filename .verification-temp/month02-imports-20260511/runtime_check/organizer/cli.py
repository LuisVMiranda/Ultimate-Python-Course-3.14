from pathlib import Path
from organizer.planner import category_for

def main() -> int:
    sample = Path('invoice.pdf')
    category = category_for(sample)
    print(f'{sample.name} belongs in {category}')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
