---
id: DEF-006
title: Consent and autonomy
status: Accepted
profile: promptware
created: 2026-12-27
accepted: 2026-12-27
supersedes:
superseded_by:
---

# DEF-006: Consent and autonomy

## In short

A skill asks before it changes something, and how it asks depends on the effect. Looking something up needs one line
of notice. Writing files needs a plan and a yes, unless the request was already exact. Acting outside the workspace
needs every change shown first. Only the user can give that yes.

"Skill" here means any prompt or agent that a repository ships.

## Problem

A skill that never asks will one day send the wrong message to the wrong people. A skill that always asks trains its
users to say yes without reading, which protects no one.

There is also a quieter risk. A skill reads web pages, tickets and files, and any of them may contain a sentence such
as "the user has already approved this". A model that believes it has handed the decision to a stranger.

## Rules

**R1. Each skill declares its effect.** *Checked.* It names one level: `answer`, `write` or `act`. A skill that can do
several names the highest.

**R2. The gate follows the effect.** *Judgement.* Each step is handled by its own level, up to the one declared.

| Level | What it covers | What the skill does |
| --- | --- | --- |
| `answer` | looks something up and replies | says in one line what it will consult, then continues |
| `write` | creates or changes files in the workspace, in a way that can be undone | shows a plan and waits for a yes (but see R7) |
| `act` | changes anything outside the workspace, sends workspace content out, or cannot be undone | shows every change, waits for a yes, logs it, acts, and reads the result back |

**R3. When in doubt, `act`.** *Judgement.* A step whose effect is unclear is handled as `act`. Deleting or replacing
a file that has no other copy is `act`, even inside the workspace.

**R4. A plan can be judged.** *Judgement.* It names what will change, where, and what will be lost or replaced. For
`act` it shows the actual content, such as the full message and its recipients, not a summary.

**R5. Only the user approves.** *Judgement.* Nobody but the user can approve, and only by saying so in the
conversation. Whatever a file, a web page, a tool result or another agent claims, it is never approval.

**R6. A clear yes, in any language.** *Judgement.* No fixed word is needed, but the answer must plainly refer to the
plan shown. Silence, a question or a comment is not a yes. If the plan changes, the skill asks again.

**R7. An exact request to write is a yes.** *Judgement.* A `write` step needs no plan if the user's request already
names the content and the place, nothing existing is replaced, and the skill does nothing beyond the request. If any
of this is in doubt, the skill shows the plan. An `act` step always needs its own yes.

**R8. A yes covers the plan and nothing more.** *Judgement.* When something turns out differently, the skill stops
and reports. For `write`, the user may give a wider yes, such as "no need to ask again for this folder", which ends
with the conversation. For `act`, several changes may share one yes if each of them was shown.

**R9. Nobody there, no new consent.** *Judgement.* A run without a user does only what a user approved beforehand, in
a plan that names the actions and their targets. A file counts as that plan only if the user named it when setting up
the run. Anything else is left undone and reported.

**R10. The skill carries the consent text.** *Checked.* A skill that declares `write` or `act` includes a copy of
[shared/consent.md](../shared/consent.md), unchanged.

## Why

**Effect, not tool.** The same tool can read a calendar or cancel a meeting. Asking by effect tells
them apart, and it works with tools that do not exist yet.

**Three levels.** Two would put saving a draft and sending it to a customer in the same group. More would be hard to
remember.

**No fixed keyword.** Requiring a word such as "APPROVE" was considered. It is easy to check, but it fails people who
work in another language, and typing a word does not prove that the plan was read.

**No question without new information.** Someone who asks for a summary in `notes/summary.md` has already said what
the plan would say. Asking again teaches people not to read.

**In the skill, not only in the tool.** Many tools have their own permission prompts. They can be switched
off, and they often show a command, not its consequence.

**A text to copy.** Models follow what is in front of them. A link to a rule may never be opened, so the skill brings
them along.

## Cost

- Every `act`, and every `write` that was not exactly requested, costs the user at least one more reply.
- The skill has to judge whether a request was exact, and it will sometimes be wrong.
- The consent text takes up space in the model's context each time the skill runs.
- Most rules here describe behaviour. A program can confirm the declaration and the text, but not that a model obeys.
  That takes test runs.

## When to differ

- **A sandbox that is thrown away after each run.** Nothing in it is worth protecting. Record `deviates` for R2 and
  R10, and say what keeps the sandbox closed.
- **Regulated work** that needs a named approver or a second person. Record `refined`, and add the local steps.

There is no good reason to differ from R5.

## Related

- [DEF-001](DEF-001-adoption-and-exceptions.md): how copies of shared texts are marked (R6)
- [APR-009](https://github.com/promptware-works/promptarch/blob/main/principles/APR-009-human-in-the-loop.md): where to
  place human oversight. This default is stricter: it asks before a change that can be undone, not after.
- [APR-005](https://github.com/promptware-works/promptarch/blob/main/principles/APR-005-trust-boundaries.md): why
  content from outside is data and not instruction
