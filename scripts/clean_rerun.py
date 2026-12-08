"""Clean rerun of the sealed runner into results/rerun/ (run with python -B and PYTHONDONTWRITEBYTECODE=1).

Reuses scripts/run_eval.py unchanged; only its output directory is pointed at a new folder.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import run_eval  # noqa: E402

run_eval.OUT = os.path.join(os.path.dirname(HERE), "results", "rerun")
os.makedirs(run_eval.OUT, exist_ok=False)
run_eval.main()
