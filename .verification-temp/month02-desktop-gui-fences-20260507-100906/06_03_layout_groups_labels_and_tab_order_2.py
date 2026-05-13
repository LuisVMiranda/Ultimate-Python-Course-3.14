import unittest


FIELD_PLAN = (
    ("Contact Details", ("Name", "Email")),
    ("Ticket Details", ("Priority", "Note")),
)


def flattened_fields() -> tuple[str, ...]:
    fields: list[str] = []
    for _group_name, group_fields in FIELD_PLAN:
        fields.extend(group_fields)
    return tuple(fields)


class LayoutPlanTests(unittest.TestCase):
    def test_expected_field_order(self) -> None:
        self.assertEqual(flattened_fields(), ("Name", "Email", "Priority", "Note"))

    def test_every_group_has_fields(self) -> None:
        for group_name, fields in FIELD_PLAN:
            self.assertTrue(group_name)
            self.assertGreaterEqual(len(fields), 1)


if __name__ == "__main__":
    unittest.main()
