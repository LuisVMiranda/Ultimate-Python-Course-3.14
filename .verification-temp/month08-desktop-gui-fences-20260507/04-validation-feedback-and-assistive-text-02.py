def apply_validation_result(self, result) -> bool:
    self.status.set(result.message)
    if result.focus_key is not None:
        self.widgets[result.focus_key].focus_set()
    return result.ok
