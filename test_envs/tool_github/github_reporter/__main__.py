from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from test_envs.tools.configuration import build_check
from test_envs.tools.local_llm import Analysis
from test_envs.tools.result_normalizer import ResultStore

from . import (
    load_markdown_report,
    load_reported,
    post_comment,
    render_comment,
    render_environment_comment,
    render_group_comment,
    with_absolute_links,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Post a normalized result to a GitHub issue")
    parser.add_argument("--latest", action="store_true", help="Use the newest result under test_reports")
    parser.add_argument("--all", action="store_true", help="Summarize all results when there is more than one")
    parser.add_argument("--result-path", help="Use one explicit normalized result JSON")
    parser.add_argument("--reports-root", default="test_reports", help="Folder with the results and reports")
    parser.add_argument("--results-commit", default="", help="Commit on the ct-result_0000 branch with this report")
    parser.add_argument("--issue", required=True, type=int)
    parser.add_argument("--message", help="Post a workflow error when no normalized result exists")
    parser.add_argument("--environment-check", action="store_true", help="Detect this runner and post its environment")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if args.environment_check:
        comment = render_environment_comment(build_check())
        if args.dry_run:
            print(comment)
        else:
            post_comment(args.issue, comment)
        return
    if args.message:
        comment = f"## Test Result\n\n**Result: ERROR**\n\n{args.message}"
        if args.dry_run:
            print(comment)
        else:
            post_comment(args.issue, comment)
        return
    reported = load_reported(args.reports_root) if args.all else []
    if len(reported) > 1:
        latency = Path(args.reports_root) / "request_latency.md"
        comment = render_group_comment(
            reported,
            os.getenv("GITHUB_REPOSITORY", "owner/repository"),
            args.results_commit,
            latency.read_text(encoding="utf-8") if latency.is_file() else "",
        )
        if args.dry_run:
            print(comment)
        else:
            post_comment(args.issue, comment)
        return
    store = ResultStore(args.reports_root)
    result_path = Path(args.result_path) if args.result_path else store.latest()
    payload = json.loads(result_path.read_text(encoding="utf-8"))
    result = store.load(result_path)
    analysis_payload = payload.get("test_analysis", {}).get("analysis")
    if isinstance(analysis_payload, dict):
        analysis = Analysis(**analysis_payload)
    elif result.category.lower() == "unit":
        analysis = Analysis(
            summary="Local LLM analysis is not used for unittest results.",
            classification="unittest",
            confidence=1.0,
            source="not-used",
            recommendations="Review failed function details and the result log.",
        )
    else:
        analysis = Analysis(
            summary="Local LLM analysis was not generated. Review the workflow run and test log.",
            classification="report-error",
            confidence=0.0,
            source="not-available",
            recommendations="Review the report-generation failure and rerun the request.",
            needs_escalation=True,
        )
    try:
        comment = with_absolute_links(
            load_markdown_report(result, Path(args.reports_root) / "markdown"),
            result,
            os.getenv("GITHUB_REPOSITORY", "owner/repository"),
            args.results_commit,
        )
    except FileNotFoundError:
        comment = render_comment(result, analysis)
    if args.dry_run:
        print(comment)
    else:
        post_comment(args.issue, comment)


if __name__ == "__main__":
    main()
