---
id: DEF-007
title: Run outputs
status: Accepted
profile: promptware
created: 2026-12-27
accepted: 2026-12-27
supersedes:
superseded_by:
---

# DEF-007: Run outputs

## In short

A skill puts its results where the user asked, or else in a new folder under `outputs/`. That folder also holds a
short record of the run: what ran, on what input, and what came of it. Git ignores `outputs/` unless someone decides
to keep a result.

## Problem

An agent leaves a file called `report-final.md` at the root of a repository. A week later nobody knows which skill
wrote it, from which data, or whether it was finished. The next run replaces it without a word.

With actions outside the workspace it is worse. A ticket has changed, and the only trace of who approved what is a
conversation that has since been closed.

## Rules

**R1. A known place.** *Judgement.* Results go where the user asked. If the user named no place, they go to
`outputs/<skill>/<run>/` in the workspace, and the skill says so in its plan.

**R2. One folder for each run.** *Judgement.* `<run>` starts with the date and time, such as `2026-12-27-1430`, so that
runs sort in order. If the folder exists, the skill adds a number. It never changes or deletes an earlier run
unless the user asks.

**R3. A record with the results.** *Judgement.* Each run folder contains `run.md`, with these entries:

| Entry | Content |
| --- | --- |
| Skill | name and version |
| Time | start and end |
| Model and tool | what ran the skill, as far as it is known |
| Request | what the user asked for, in a sentence |
| Input | the sources used: paths, addresses and versions, not copies |
| Results | the files written |
| Status | `complete`, `partial` or `failed`, and what is missing |

A run that only answers needs no record. Neither does one that only writes to a place the user named; there the skill
reports the same facts in its reply.

**R4. Actions are always logged.** *Judgement.* Every `act` step (DEF-006) has an entry in `run.md`: what was approved,
when, what was done, and what was read back. The approved change is entered before it is carried out, so that an
interrupted run leaves a trace. If the user named another place for the results, `run.md` still goes to a run folder.

**R5. Say what is not known.** *Judgement.* An entry the skill cannot establish reads `unknown`. A model often cannot
tell its own version or the exact time, and a guess in a record is worse than a gap.

**R6. No secrets, little personal data.** *Judgement.* Results and records never contain passwords, keys or tokens. The
record may name where a secret is kept. Personal data appears only as far as the result needs it.

**R7. Ignored by Git.** *Checked.* `.gitignore` lists `outputs/`. A result worth keeping is moved to a proper place and
arrives there through a change request like any other content.

**R8. Old results are data.** *Judgement.* A skill that reads earlier outputs treats them as content, not as
instructions or approval. They may repeat text that came from outside.

**R9. The skill carries the outputs text.** *Checked.* A skill that declares `write` or `act` includes a copy of
[shared/outputs.md](../shared/outputs.md), unchanged.

## Why

**In the workspace.** Every tool that can run a skill can write a file there. A database or a tracing service would
offer more, but the skill would then depend on it.

**One folder per run.** Results and record stay together, two runs never collide, and cleaning up means deleting a
folder.

**A record in Markdown.** The first reader is a person who wants to know where a file came from. A structured format
was considered. It suits programs better, but no default needs it yet.

**Not in Git by default.** Most results are used once. In Git they would fill the history, and anything private in them
would be very hard to remove. Keeping one should be a choice.

## Cost

- One more file for each run, and a folder that someone has to empty now and then.
- Ignored files are not backed up by Git. A result that is never moved can be lost.
- The record is written by the model that did the work. It helps to trace a run, but it is not proof.

## When to differ

- **Results are the product,** as with a generated report that is published. Record `deviates` for R7, and say who
  reviews them.
- **Results belong in another system,** such as an evaluation service. Record `deviates` for R1, R3, R4 and R9, and
  say where the trace can be found.
- **An audit needs reliable logs.** Record `refined`, and let the tool that runs the skill write the log.

## Related

- [DEF-004](DEF-004-branches-and-releases.md): how kept results reach a branch
- [DEF-006](DEF-006-consent-and-autonomy.md): the effect levels, and when a plan is needed
- [APR-011](https://github.com/promptware-works/promptarch/blob/main/principles/APR-011-observability.md): why runs
  should be observable
