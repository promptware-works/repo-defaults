---
id: DEF-008
title: Skill structure
status: Accepted
profile: promptware
created: 2026-12-27
accepted: 2026-12-27
supersedes:
superseded_by:
---

# DEF-008: Skill structure

## In short

A skill is a folder with a `SKILL.md` in the open Agent Skills format. Its header also gives a version and an effect
level. Its text has five sections, always in the same order: goal, input, steps, result and limits.

## Problem

Skills grow from notes. One begins with background, another with a command, and a third never says when it is finished.
A reviewer has to read each one from top to bottom to learn whether it can send an email.

The model has the same difficulty. What the text leaves out, it fills in, and it fills it in differently each time.

## Rules

**R1. The open format.** *Checked.* A skill is a folder with a file `SKILL.md` that follows the
[Agent Skills specification](https://agentskills.io/specification). Its header has at least `name`, equal to the folder
name, and `description`.

**R2. A description that helps to choose.** *Judgement.* It says what the skill does and when to use it, in words a user
would use. If the skill is easily confused with another, it also says when not to use it.

**R3. Version and effect in the header.** *Checked.* `metadata` holds `version` and `effect`, each on an
indented line of its own. The text should repeat the version, as `Version: 1.0.0`, because some tools hide the header
from the model. The effect is `answer`,
`write` or `act`, as defined in DEF-006.

**R4. Five sections.** *Checked.* The text has these headings, in this order. Others may follow.

| Heading | What it says |
| --- | --- |
| `Goal` | what is true when the skill has finished |
| `Input` | what it needs, what to do if something is missing, and what comes from outside and is only data |
| `Steps` | what to do, in order |
| `Result` | what the user gets, in what form, and where |
| `Limits` | what the skill does not do, and when it stops |

**R5. Marked steps.** *Judgement.* A step that writes or acts begins with **Write** or **Act**. A reader can find each
one without reading the rest.

**R6. Shared texts are read in time.** *Checked.* The copies required by DEF-006, DEF-007 and R11 are in
`references/`. `SKILL.md` links to each of them and tells the model to read them before the first step that writes,
acts or uses a secret.

**R7. A short main file.** *Checked.* `SKILL.md` has fewer than 500 lines. Detail that is needed only sometimes goes to
`references/`, with a note that says when to read it.

**R8. Nothing outside the folder.** *Checked.* Links to files stay inside the skill's folder, so that a copied skill
still works.

**R9. No approval through the header.** *Judgement.* The format has a field, `allowed-tools`, that lets tools run
without a prompt. It names no tool that can carry out an `act` step.

**R10. Agents and single prompts follow along.** *Judgement.* Their file formats depend on the tool. They still state
a version, an effect and the five sections, wherever their format has room for them. The effect stands in the header, or
in the text as a line such as `Effect: act`. For commands, the line is better: some tools turn a command into a skill
and drop what they do not know in the header.

**R11. Skills with access carry the secrets text.** *Judgement.* A skill that uses a service with a login, or handles
secrets in any other way, includes a copy of [shared/secrets.md](../shared/secrets.md), unchanged.

### Example

```markdown
---
name: meeting-summary
description: Summarises meeting notes into decisions and open tasks. Use when the user has notes or a transcript.
metadata:
  version: "1.0.0"
  effect: write
---

# Meeting summary

Version: 1.0.0

Before the first step that writes, read [consent](references/consent.md) and [outputs](references/outputs.md).

## Goal
## Input
## Steps
## Result
## Limits
```

## Why

**An existing format.** Agent Skills is a published specification that tools from several vendors read.
A format of our own would need a converter for each of them. `version` and `effect` sit under `metadata`, the place
the specification provides for additions.

**Fixed sections.** People find what they need, and a gap is easy to see. *Limits* is the one most often forgotten,
and the one that tells a model when to stop.

**Few sections.** Headings for roles, tone or examples were considered. Many skills do not need them, and an empty
heading teaches authors to fill space.

**The effect in the header.** A reviewer, a program or a catalogue can see what a skill may do without reading it.

## Cost

- Existing skills have to be rearranged.
- A very small skill gets five headings for a few lines of text.
- Each skill carries its own copy of the shared texts, and all copies change when a new release is adopted.
- A program can see that a section exists, but not whether it says anything useful.

## When to differ

- **Your tool does not read this format.** Record `deviates` for R1 and R3 and for DEF-006.R1,
  and say where the same facts are kept.
- **Skills taken over from someone else** and kept unchanged. Record `deviates` for this default,
  for DEF-006.R1 and R10, and for DEF-007.R9. Name these skills in `paths`, so that your own are still checked.
- **A large collection** that cannot change at once. Record `deferred`, name the skills in `paths`, and rearrange each
  one when it is next edited.

## Related

- [DEF-006](DEF-006-consent-and-autonomy.md): effect levels and the consent text
- [DEF-007](DEF-007-run-outputs.md): where results go, and the outputs text
- [APR-001](https://github.com/promptware-works/promptarch/blob/main/principles/APR-001-aspect.md): a fuller framework
  for specifying skills and agents

## Amendments

- 2026-12-27: R10 says where agents and commands state their effect.
- 2026-12-28: R3 recommends the version in the text.
