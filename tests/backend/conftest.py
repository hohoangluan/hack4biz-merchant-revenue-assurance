"""Root conftest for backend tests.

Keep ``src/`` free of generated files: no bytecode cache is written for the
backend package while tests run (pytest imports this file before any test
module imports ``backend``).
"""
import sys

sys.dont_write_bytecode = True
