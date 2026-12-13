import json
from pathlib import Path
from PIL import Image
HERE = Path(__file__).parent
DST = HERE.resolve().parents[2] / "docs" / "test" / "anh-chup"
DST.mkdir(parents=True, exist_ok=True)
for p in (HERE / "shots").glob("*.png"):
    Image.open(p).convert("RGB").save(DST / (p.stem + ".jpg"), quality=80, optimize=True)
r = Path(__file__).parent / "results.json"
R = json.loads(r.read_text(encoding="utf-8"))
for v in R.values():
    v["shots"] = [s.replace(".png", ".jpg") for s in v["shots"]]
r.write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
