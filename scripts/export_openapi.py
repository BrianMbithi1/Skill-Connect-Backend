# ─────────────────────────────────────────────────────────────────────────────
# ISSUE B3 · Agree what the API sends and receives · OWNER Rodha
# Saves the API description to openapi.json. Share it with the frontend, or run
# a fake API from it without Python:
#   python scripts/export_openapi.py
#   npx @stoplight/prism-cli mock openapi.json
# ─────────────────────────────────────────────────────────────────────────────
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.main import app  # noqa: E402

out = Path(sys.argv[1] if len(sys.argv) > 1 else "openapi.json")
out.write_text(json.dumps(app.openapi(), indent=2))
print(f"Wrote {out}")
