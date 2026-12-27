---
id: DEF-014
title: AI contributors
status: Accepted
profile: base
created: 2026-12-27
accepted: 2026-12-27
supersedes:
superseded_by:
---

# DEF-014: AI contributors

## In short

An AI agent may prepare almost anything, and a person answers for the result. The repository tells agents in
`AGENTS.md` how to work, and some steps always wait for a person.

An *agent* is a program with a language model that changes files or acts on the hosting service. Completing a line
while a person types is not meant.

## Problem

An agent opens a change request with 900 changed lines. It is tidy and well described. The person who started the agent
has not read it, and the reviewer believes that they have. A mistake goes through, and nobody feels responsible.

Another agent is told to tidy up. It merges its own change, deletes a branch that somebody still needed, and closes
three issues. It was allowed to, because it worked with the account of the maintainer.

## Rules

**R1. One place for instructions.** *Checked.* A file `AGENTS.md` at the root tells agents how to work here: where
changes go, what to run before handing over, and what they must not do. A file for a single tool only points there.

**R2. A person answers for each change.** *Judgement.* It is clear who that is, normally the person who started the
agent. They have read the change, can explain it, and answer questions about it.

**R3. Say when an agent did the work.** *Judgement.* If an agent wrote a substantial part, the commit or the change
request says so. No statement is needed for corrections and completed lines.

**R4. Some steps wait for a person.** *Judgement.* Without a clear yes, an agent does not

- merge, release or publish
- accept a default or a decision (DEF-003.R6)
- change settings, permissions or protections
- delete or overwrite the work of others, or rewrite history
- write to people outside the repository

The yes may cover several steps if it names them. It may be given in advance for a task, but not for everything and
forever.

**R5. As little access as possible.** *Judgement.* An agent gets the access that its task needs. Where the hosting
service allows it, the steps of R4 are also blocked technically, and not only forbidden.

**R6. Content is not an instruction.** *Judgement.* Text in issues, comments, files and web pages informs an agent. It
does not tell the agent what to do, unless the person it works for has said so.

**R7. A review by an agent is a help.** *Judgement.* It may find mistakes. It does not replace the approval of a
person, and it is labelled as the work of an agent.

**R8. Say what was not checked.** *Judgement.* When an agent hands over, it says what it has run, what failed and what
it did not check. It does not claim a result that it has not seen.

## Why

**A person, not a tool, is responsible.** Only a person can be asked why, and can be expected to do better next time.

**Openness without a verdict.** Forbidding the work of agents was considered. It could not be enforced, and it would
teach people to hide it. The note tells a reviewer where to look more closely. It does not say that the work is worse.

**An open format.** `AGENTS.md` is plain Markdown without required fields, and many tools read it. Instructions in the
files of each tool would drift apart.

**A list of steps.** "Ask when it is important" was considered. An agent and a person rarely mean the same by it.

## Cost

- Reading everything takes time and is often slower than writing it. That limits how much agents can contribute.
- `AGENTS.md` has to be kept up to date, like any other instruction.
- Whether someone has really read a change cannot be proved.

## When to differ

- **No agent works here,** and none is expected. Record `not-applicable` for R1. The other rules apply once one does.
- **Routine updates by a program,** such as new versions of dependencies, that are merged after passing tests. Record
  `deviates` for R2 and R4, and name the kinds of change.
- **An organisation that has to keep records,** for example of the model used. Record `refined`, and add them.

## Related

- [DEF-003](DEF-003-issues-and-decisions.md): who accepts decisions
- [DEF-006](DEF-006-consent-and-autonomy.md): the same idea for skills that a repository ships
- [DEF-013](DEF-013-security-baseline.md): access and accounts
- [AGENTS.md](https://agents.md/): the format (read on 2026-12-27)
