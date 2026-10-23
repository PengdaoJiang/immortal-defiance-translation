"""Third actual attempt, reserved for the fully adjudicated index successor."""
import importlib.util
from pathlib import Path

source = Path(__file__).with_name("m5-new16-m2-standard-install-20261024.py")
spec = importlib.util.spec_from_file_location("new16_m2_recorder", source)
recorder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(recorder)
recorder.REPORT = Path(__file__).with_suffix(".json")
recorder.CANDIDATE = recorder.ROOT / (
    "build/native-construction/m3-final-combination-astra-20261013/"
    "cultural-transfer-correction/m5-new16-m2-index-successor-20261024/candidate-root"
)

if __name__ == "__main__":
    raise SystemExit(recorder.main())
