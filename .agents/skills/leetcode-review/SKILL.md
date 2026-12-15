---
name: leetcode-review
description: Test, critique, score, and archive a submitted LeetCode solution in this repository. Use when the learner says 写好了, 提交, 点评, 打分, or asks to test their solution.
---

# LeetCode review

Read [the coaching guide](../../../docs/coaching.md) for the submission workflow, five scoring dimensions, and feedback JSON schema. Use the repository's `.venv/bin/python -m coach` or Python 3.12+.

1. Identify the intended round and its answer card under `practice/*/rNN/`. Use `--session r01` or the matching round ID when targeting an older round. Ask which round only if the context leaves multiple plausible choices.
2. When the learner asks to submit the current draft, confirm cumulative active minutes and their own explanation, then run `coach submit ID --minutes N` after saving their explanation in `approach.md`. The CLI freezes the current code and notes and records the submission date. A later edit may be submitted as another version even while a previous one awaits review. When the learner asks to review a named or saved version, use its existing files. Preserve `work.py` and the original snapshots.
3. Write `test_*.py` for the snapshot's interface and constraints. Run `coach test ID VERSION` and read `VERSION/test-results.json`. Report a successful submission only when at least one test ran and every test passed. Record failures, errors, and skips against that same version. Rerunning the unchanged snapshot appends a run to its record; it does not create a version. Give the smallest useful counterexample with expected and actual results. Distinguish tests the learner proposed from tests the coach added when scoring testing.
4. Apply the shared rubric and explain the time and extra space bounds from the submitted implementation. Review pending versions in order when there are several. Save each new review with `coach review ID VERSION FEEDBACK_JSON` and verify the answer card. If the snapshot already has a saved review, report it; use a new snapshot for revised code.

Return the version, test counts, score breakdown, and one change the learner can make and verify. Keep feedback tied to the submission and follow the guide's rules for hints and reference solutions.
