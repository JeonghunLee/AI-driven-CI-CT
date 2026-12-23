"""Physical checks selected explicitly by the tiered runner."""

import json
import os
from pathlib import Path

import pytest

from test_programs.pytest.test_equipments.bench import Bench, HardwareBench, limit_failures, load_bench


@pytest.mark.hardware
def test_bench_limits() -> None:
    profile_path = os.getenv("CICT_BENCH_PROFILE")
    output = os.getenv("CICT_BENCH_OUTPUT")
    if os.getenv("PYTEST_HIL_ALLOW", "").lower() != "true" or not profile_path or not output:
        pytest.fail("Run the bench through the tiered pipeline with --hil", pytrace=False)
    profile = load_bench(Path(profile_path))
    bench: Bench = HardwareBench(profile)
    directory = Path(output)
    measurements = bench.measure(directory)
    # Write the evidence after resource cleanup, even when the threshold assertion fails.
    evidence = directory / "measurements.json"
    temporary = evidence.with_suffix(".tmp")
    temporary.write_text(json.dumps(measurements, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(evidence)
    failures = limit_failures(measurements, profile.limits)
    assert not failures, "\n".join(failures)
