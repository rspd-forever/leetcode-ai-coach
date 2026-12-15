---
name: leetcode-review
description: Test, critique, score, and archive a submitted LeetCode solution in this repository. Use when the learner says 写好了, 提交, 点评, 打分, or asks to test their solution.
---

# LeetCode review

Read [the coaching guide](../../../docs/coaching.md) for the submission workflow, five scoring dimensions, and feedback JSON schema. Use the repository's `.venv/bin/python -m coach` or Python 3.12+.

1. Identify the intended practice round from `practice/*/*/start.json` and its answer card. Use `--session YYYY-MM-DD` when targeting an older round. Ask for the problem or date only if the context leaves multiple plausible rounds.
2. For a fresh attempt, confirm the learner's cumulative active minutes and their own explanation. Save their explanation in `approach.md`, then run `coach submit ID --minutes N`. For a pending or explicitly named snapshot, use its existing code and metadata. Read `VERSION/solution.py` and that snapshot's `approach.md`; preserve `work.py` and original snapshots.
3. Write `test_*.py` for the snapshot's interface and constraints. Run `coach test ID VERSION` and read `test-results.json`. A failing run still provides review evidence. Give the smallest useful counterexample with expected and actual results. Distinguish tests the learner proposed from tests the coach added when scoring testing.
4. Apply the shared rubric and explain the time and extra space bounds from the submitted implementation. Save a new review with `coach review ID VERSION FEEDBACK_JSON` and verify the answer card. If the snapshot already has a saved review, report it; use a new snapshot for revised code.

Return the version, test counts, score breakdown, and one change the learner can make and verify. Keep feedback tied to the submission and follow the guide's rules for hints and reference solutions.
