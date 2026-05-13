from deskcheck.app import parse_default_items, summarize_items


def test_default_item_parser_keeps_titles():
    items = parse_default_items("- Review metadata\n- Run smoke checks\n")
    assert [item.title for item in items] == ["Review metadata", "Run smoke checks"]


def test_summary_counts_done_items():
    items = parse_default_items("- A\n- B\n")
    updated = [items[0].__class__(items[0].title, True), items[1]]
    assert summarize_items(updated) == "1/2 complete"
