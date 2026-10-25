"""Record one successor transaction after independently checked reader repair."""
import importlib.util
from pathlib import Path

source = Path(__file__).with_name("m5-new16-m2-standard-install-20261024.py")
spec = importlib.util.spec_from_file_location("next_locals_m2_recorder_attempt2", source)
recorder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(recorder)
recorder.REPORT = Path(__file__).with_suffix(".json")
recorder.CANDIDATE = recorder.ROOT / (
    "build/native-construction/m3-final-combination-astra-20261013/"
    "cultural-transfer-correction/m5-next-locals-m2-final-bound-20261025/candidate-root"
)

if __name__ == "__main__":
    raise SystemExit(recorder.main())
