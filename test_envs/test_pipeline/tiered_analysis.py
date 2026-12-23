"""Write an optional Ollama sidecar for a finished CT run."""

import json
from pathlib import Path
import sys

from test_envs.tools.local_llm import LocalLLMAnalyzer
from test_envs.tools.log_parser import parse_files
from test_envs.tools.result_normalizer import ResultRecord


def main(directory: Path) -> None:
    payload = json.loads((directory / "result.json").read_text(encoding="utf-8"))
    record = ResultRecord("CT-TIERED", payload["status"], "integration", 0,
                          description="Tiered continuous testing", statistics={
                              stage["name"]: stage["detail"] for stage in payload["stages"]
                          })
    logs = parse_files([directory / stage["log"] for stage in payload["stages"] if stage["log"]])
    analyzer = LocalLLMAnalyzer(log_root=directory)
    analysis = analyzer.analyze(record, logs)
    (directory / "analysis.json").write_text(json.dumps(analysis.to_dict(), indent=2, ensure_ascii=False),
                                             encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
