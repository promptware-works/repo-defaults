---
id: DEF-003
title: Issues and decisions
status: Accepted
profile: base
created: 2026-12-27
accepted: 2026-12-27
supersedes:
superseded_by:
---

# DEF-003: Issues and decisions

## In short

Larger work starts from an issue that says what is wrong and what should be true afterwards. Choices that will
bind others are written down as decision records. Anyone, including an AI agent, may draft one; only a maintainer
accepts it.

## Problem

A finished change shows what was done, but rarely why. Months later someone finds an odd design, cannot tell
whether it was intended, and either leaves it alone out of caution or removes something that mattered.

AI agents make the gap wider. An agent can produce a large, tidy change in minutes, for a problem nobody agreed to
solve. It can also write "we decided" in a document when no person decided anything.

## Rules

**R1. An issue before larger work.** *Judgement.* Work starts from an issue that describes the problem and the
result wanted. No issue is needed when a reviewer can judge the change by looking at it alone, as with a spelling
fix, a broken link or a routine update.

**R2. A change says where it comes from.** *Judgement.* The description of a change request links its issue. If
there is none, it gives the reason for the change in a sentence.

**R3. Lasting choices get a decision record.** *Judgement.* Write one when a choice is hard to reverse, when others
will have to follow it, or when DEF-001.R5 asks for it. The record gives the problem, the decision, the
options turned down and the cost.

**R4. Every record shows its status.** *Checked.* Records live in the folder named by `adr_dir` and have a number in
their file name. Each gives one status, in its header or in a section called `Status`: `Proposed`, `Accepted` or
`Superseded`. Files without a number, such as an index or a template, are not records.

**R5. Maintainers are named.** *Judgement.* The README or the contribution guide says who may accept decisions, by
name or by role.

**R6. A maintainer accepts.** *Judgement.* A record becomes `Accepted` only when a maintainer has clearly said so.
An AI agent may draft, compare and recommend. It may also enter the new status once the maintainer has spoken, but
it never accepts on its own.

**R7. Accept before release.** *Judgement.* Trying out an idea needs no permission. Work that depends on a decision
is released only after the record is accepted.

**R8. Accepted means settled.** *Judgement.* The meaning of an accepted record changes only through a new decision
under R6. That is either a new record that replaces it, or a dated amendment inside it. Corrections that leave the
meaning alone are free.

**R9. Superseded records stay.** *Checked.* A record with the status `Superseded` remains in the folder and names
its replacement, or says that it was withdrawn.

## Why

**Two tools for two questions.** An issue asks what should happen next, and it is closed when the work is done. A
record explains why things are as they are, and it stays useful for years. Using one for both buries decisions in
old discussions.

**Records in the repository.** They travel with every clone, survive a move to another hosting service, and can be
read by an agent that has no access to the issue tracker.

**A person accepts.** Acceptance means that someone will answer for the result. A tool cannot do that. Drafting is
different: a good draft is useful whoever wrote it.

**Three statuses.** A longer list was considered, with states for drafts, rejections and reviews. Those stages are
already visible in the change request. A rejected proposal is not merged, and its reasons stay in the discussion.

**No fixed threshold for R1.** A limit such as "more than 50 lines" would be easy to check and often wrong. One line
can change a policy, and a thousand can rename a folder.

## Cost

- Writing an issue takes a few minutes, and a record can take an hour or more.
- Work may wait until a maintainer has time to decide.
- Most of these rules need a reviewer's attention. A program can confirm only that records are in order.

## When to differ

- **A single maintainer.** An issue can be two sentences. If even that adds nothing, record `deviates` for R1.
- **Decisions are made elsewhere,** for example by a board or in another system. Record `deviates` for R4, and say
  in the local decision where the records are and who can read them.
- **A repository with an older status list.** Record `deviates` for R4, and list how its terms match the three here.

## Related

- [DEF-001](DEF-001-adoption-and-exceptions.md): exceptions that need a local decision
- [DEF-004](DEF-004-branches-and-releases.md): how accepted work is released
- [Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions):
  Michael Nygard's description of the format
