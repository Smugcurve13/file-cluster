import tempfile
from pathlib import Path

import mover


def test_execute_moves_and_never_overwrites():
    with tempfile.TemporaryDirectory() as d:
        base = Path(d)
        mover.LOG_DIR = base / "logs"
        mover.LOG_DIR.mkdir()

        (base / "a.pdf").write_text("A")
        (base / "b.pdf").write_text("B")
        # pre-existing destination collision: Reports/a.pdf already there with different content
        (base / "Reports").mkdir()
        (base / "Reports" / "a.pdf").write_text("ORIGINAL")

        named = [("Reports", ["a.pdf", "b.pdf"])]
        plan = mover.build_plan(base, named)
        moved, skipped, errors = mover.execute(plan, base, "ts")

        assert (moved, skipped, errors) == (1, 1, 0), (moved, skipped, errors)
        assert (base / "Reports" / "a.pdf").read_text() == "ORIGINAL"  # NOT overwritten
        assert (base / "a.pdf").read_text() == "A"  # a.pdf skipped -> source remains
        # b.pdf moved -> source gone, dest present
        assert not (base / "b.pdf").exists()
        assert (base / "Reports" / "b.pdf").read_text() == "B"
        print("OK")


if __name__ == "__main__":
    test_execute_moves_and_never_overwrites()
