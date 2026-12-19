---
name: capture-learnings
description: Use at the end of a project, milestone or long session to turn what happened into improvements to the dev-essential-skills library - find repeated manual steps, corrections, failures and stale versions, map each to an existing skill or a new draft, log skill usage, and propose the edits as a pull request.
metadata:
  status: draft
  last-verified: "2026-12-19"
---

# Capture learnings

Skills only get better if real projects feed back into them. Run this at the end of a project or milestone to find what the skills missed or got wrong, and propose the fixes.

## 1. Gather evidence

Look at what actually happened, not what was planned:

- **This conversation**: corrections the user made ("no, use X"), steps you repeated by hand, errors you hit and how they were fixed, questions you had to ask that a skill could have answered.
- **The project repository**: `git log --oneline -50`, recent CI failures (`gh run list --status failure` if available), config files that differ from the skill templates, and TODO or FIXME notes added recently.
- **Which dev-essential-skills skills were used**: from the conversation, or by asking the user.

## 2. Classify each finding

| Finding | Action |
| --- | --- |
| A skill gave wrong or outdated advice (version, API, flag) | Fix that skill; update `metadata.last-verified` |
| A skill missed a step you had to do anyway | Add the step to that skill |
| You did the same multi-step thing twice and no skill covers it | Propose a new skill with `status: draft` |
| The user corrected a default or convention | Change the default, or add it as an option with the reason |
| A template needed the same edit every time | Change the template |
| Project-specific and unlikely to recur | Leave it out |

Prefer small edits to existing skills over new skills. A finding needs evidence (what happened, where) to be worth a change.

## 3. Log usage

For each library skill used, add a row to `docs/USAGE.md` in the claude-skills repository: date, project (a short name the user is happy to publish, since the repository may be public), skill, outcome (worked / needed fixes / not useful), and one line of notes. This log is the evidence for moving a skill along the lifecycle in `docs/STANDARDS.md`:

- `draft` to `experimental`: used end to end once.
- `experimental` to `proven`: used in a second project and its evals pass.

## 4. Propose the changes

1. Show the user a short table: finding, evidence, proposed change, skill. Ask which to apply.
2. For the accepted ones, edit the skills in a branch of the claude-skills repository: skill text, templates, `evals/evals.json` (add a test prompt that would have caught the problem), status, `last-verified`, and the plugin `version` in its `plugin.json`.
3. Run `python scripts/validate_skills.py` and `claude plugin validate .`.
4. Open a pull request that lists each finding with its evidence.

If the claude-skills repository isn't available in this session, write the proposals to `skill-learnings.md` in the current project and tell the user.

## Checklist

- [ ] Evidence gathered from the conversation, git history and CI
- [ ] Each finding classified, with project-specific ones dropped
- [ ] Usage logged in `docs/USAGE.md`
- [ ] User chose which changes to apply
- [ ] Edits include an eval prompt for each fixed problem
- [ ] Validators pass; pull request lists findings with evidence
