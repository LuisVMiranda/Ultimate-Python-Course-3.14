from __future__ import annotations

import importlib.util
import pathlib
import sys
import unittest

script = pathlib.Path(r".verification-temp/month01-game-fences-20260506-001/fence-06-06-number-game-suite-capstone.py").resolve()
spec = importlib.util.spec_from_file_location("number_game_capstone", script)
if spec is None or spec.loader is None:
    raise RuntimeError("Could not load capstone script")
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
suite = unittest.defaultTestLoader.loadTestsFromModule(module)
result = unittest.TextTestRunner(verbosity=2).run(suite)
raise SystemExit(0 if result.wasSuccessful() else 1)
