"""Static configuration sanity checks; not equivalent to CLI bundle validation."""
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
config = yaml.safe_load((ROOT / "databricks.yml").read_text())
assert set(config["targets"]) == {"dev", "test", "prod"}
assert config["bundle"]["name"]
for path in sorted((ROOT / "resources").glob("*.yml")):
    content = yaml.safe_load(path.read_text())
    assert content.get("resources"), f"Missing resources: {path.name}"
    for key in ("../src/notebooks/01_ingest_orders.py", "../src/notebooks/02_transform_orders.py", "../src/notebooks/03_validate_orders.py", "../src/pipelines/retail_quality.py"):
        if key in path.read_text():
            assert (path.parent / key).exists(), key
print("Bundle YAML syntax, targets and source paths OK (static check only).")
