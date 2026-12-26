---
name: leetcode-practice
description: Select and start a LeetCode problem in this repository using the learner's history, review schedule, and requested topic. Use for 出题, 今天练什么, 开始练习, or 再来一题. The skill covers presenting a problem and recording the start of a practice round.
---

# LeetCode practice

Work from the root of this repository. Use `python -m coach` with Python 3.12+ or the project's `.venv/bin/python`. The CLI owns recommendations and persistent sessions; [the coaching guide](../../../docs/coaching.md) governs the interview conversation.

1. Switch to the local `practice` branch following [AGENTS.md](../../../AGENTS.md), then run `python -m coach today --all-branches`. A pending round or due review has priority. If the learner asks for another problem, select the next recommendation. If they specify an ID, honor it. If they specify a topic, use `coach/data/catalog.json` to select a due or unseen problem in that topic.
2. Stay on `practice` for all problems. Run `python -m coach start ID --scaffold` to open a first or existing round. Use `start ID --redo --scaffold` for a due review or a fresh independent round. Read the problem directory’s `README.md` for the official link and the round’s `start.json` for the start date. Preserve existing `work.py` and `approach.md`.
3. Read `python -m coach brief ID` and choose one evidence-based practice goal. Respect a personal plan, including a pinned task or an open optimization after a successful attempt. Only close that follow-up with `finish ID` when the learner explicitly moves on. On request, give one hint tied to the learner’s current blocker, then wait for their prediction.
4. Present `LeetCode #ID · title`, difficulty, topic, essential constraints, the official clickable problem link, and the local `work.py` path. Explain the task briefly in your own words. Ask the learner for an example and their initial approach, then wait for their response. Save their own explanation in `approach.md` when they provide it.

For each submitted solution, name its series from the learner's recorded approach and the actual core method in the code. A series folder must include a meaningful method slug, such as `s01-filter-and-reverse`; never leave a generic `s01` folder. The first `submit` may create a temporary default series, so rename it immediately after the approach and code are available with `python -m coach series ID "中文方法 / English Method" --from a01` (add `--session r01` for a specific round). Use a new series only when the core algorithm changes. Do not guess a method name before a submission.

Keep the first presentation free of solution code, algorithm names, reference solutions, and previous answers. Give a progressive hint only when asked, recording its actual text with `python -m coach hint ID '...'`. The learner can request a LeetCode-style function signature without receiving an algorithm. Use English for comments and docstrings in Python files.

When the learner says their code is ready, follow the submission and review procedure in the coaching guide. Do not publish practice data as part of selecting a question.
