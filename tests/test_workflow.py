import logging

from propstark_core.imaging_inventory import InventoryError
from propstark_core.workflow import (
    fingerprint,
    record_step,
    run_source_line_jobs,
    step_is_valid,
)


def test_step_fingerprint_controls_restartability() -> None:
    manifest = record_step({}, "dirty", {"ms": "a.ms", "config": 1}, status="done")
    assert step_is_valid(manifest, "dirty", {"ms": "a.ms", "config": 1})
    assert not step_is_valid(manifest, "dirty", {"ms": "a.ms", "config": 2})
    assert len(fingerprint({"a": 1})) == 64


def test_batch_continues_after_missing_ms() -> None:
    jobs = [{"source": "A", "line": "NH3"}, {"source": "B", "line": "CCS"}]

    def runner(job):
        if job["source"] == "A":
            raise InventoryError("missing MS")
        return "ok"

    results = run_source_line_jobs(jobs, runner, logger=logging.getLogger("test"))
    assert [result["status"] for result in results] == ["warning", "done"]
