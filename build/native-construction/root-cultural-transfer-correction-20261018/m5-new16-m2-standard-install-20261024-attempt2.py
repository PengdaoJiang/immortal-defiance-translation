"""Second actual attempt, reusing the original strict transaction recorder."""
import importlib.util
from pathlib import Path

source = Path(__file__).with_name("m5-new16-m2-standard-install-20261024.py")
spec = importlib.util.spec_from_file_location("new16_m2_recorder", source)
recorder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(recorder)
recorder.REPORT = Path(__file__).with_suffix(".json")

if __name__ == "__main__":
    raise SystemExit(recorder.main())
