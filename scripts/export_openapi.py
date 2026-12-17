# Saves the API description to openapi.json, so the frontend can run a fake API from it:
#   python scripts/export_openapi.py
#   npx @stoplight/prism-cli mock openapi.json
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.main import app  # noqa: E402

out = Path(sys.argv[1] if len(sys.argv) > 1 else "openapi.json")
out.write_text(json.dumps(app.openapi(), indent=2))
print(f"Wrote {out}")
