"""Run a command and keep a gzip receipt: python3 scripts/receipt.py <receipt.json.gz> -- <cmd...>"""
import os
import sys

sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

i = sys.argv.index("--")
r = integrity.run_with_receipt(sys.argv[i + 1:], sys.argv[1], cwd=os.getcwd(), timeout=1200)
sys.stdout.write(r["stdout"])
sys.stderr.write(r["stderr"])
sys.exit(r["returncode"] or 0)
