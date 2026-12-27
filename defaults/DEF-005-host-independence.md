---
id: DEF-005
title: Host independence
status: Accepted
profile: promptware
created: 2026-12-27
accepted: 2026-12-27
supersedes:
superseded_by:
---

# DEF-005: Host independence

## In short

A skill counts on very little: it can talk with the user, and read and write files in the workspace. Anything more is
declared. The text names what is needed, such as "search the web", and not the product that provides it.

The *host* is the program that runs a skill, for example a coding assistant, a chat application or a script.

## Problem

A skill says "use the WebFetch tool". In another host the tool has a different name, or is missing. Some models stop
there. Others carry on and write down what the page would probably have said, which is far worse.

The author rarely notices, because on the author's machine everything works.

## Rules

**R1. A small base.** *Judgement.* Without saying so, a skill may count on three things: it can talk with the user, read
the files in its own folder, and read and write files in the workspace.

**R2. More is declared.** *Judgement.* Everything else a skill needs is listed in the `compatibility` field of its
header: running commands, network access, installed programs with their versions, access to a service, reading images.
The skill does not install anything on its own. An installation is an `act` step (DEF-006).

**R3. Name the ability, not the product.** *Judgement.* The text says "search the web" or "run the script". It uses no
tool names, commands or menu items that exist in one host only. A product may appear as an example, or when the
skill is about that product.

**R4. Say so when something is missing.** *Judgement.* If a declared ability is absent, the skill tells the user
before it begins. It then uses a fallback that its text describes, or it stops. It never invents the result of a step
it could not carry out.

**R5. Extras stay outside.** *Judgement.* Files for one host, such as a plugin manifest or a shortcut, are kept apart
from `SKILL.md` and do not repeat its content. The skill works without them.

**R6. No fixed locations.** *Checked.* A skill does not depend on an absolute path, a home folder or a fixed temporary
folder. Its own files are given relative to the skill's folder, all others relative to the workspace. Such a path may
appear if the skill is about it, for example about a system file or a container.

**R7. No fixed model.** *Judgement.* A skill does not require a certain model. If it needs an unusual ability, such as a
very long input, it declares that ability under R2.

**R8. Claim only what was tried.** *Judgement.* The README lists the hosts in which the skills have been run, with the
date. It does not say that they work everywhere.

## Why

**A small base.** The three abilities are what a skill cannot do without. Running commands was considered as a fourth.
Many hosts allow it, but chat applications often do not, and some organisations switch it off. One line in the header
is a small price for knowing.

**Abilities, not names.** Tool names change with new versions of the same host. A model can match "search the web" to
whatever is available, and it does so better than it can translate the name of a tool it does not have.

**A visible stop.** A skill that stops costs a minute. A skill that quietly makes up a step costs trust in every result
before and after it.

**One text for all hosts.** Separate versions for each host were considered. Each would fit better, and they would
drift apart within a few releases.

## Cost

- The text is sometimes less precise. Naming the exact tool can give steadier results in that one host.
- Useful features of a single host stay unused, or go into an extra file that needs its own care.
- Trying skills in several hosts takes time, and it has to be repeated.

## When to differ

- **A skill for one host,** for example one that helps to configure it. R3 allows this. State the host in
  `compatibility`; no exception is needed.
- **An organisation with a single host** that values precision over portability. Record `deviates` for R3 and R5.
- **A measured gain from one model.** Record `deviates` for R7, and keep the measurement with the local decision.

## Related

- [DEF-006](DEF-006-consent-and-autonomy.md): consent does not rely on the host's own prompts
- [DEF-008](DEF-008-skill-structure.md): the header, and links that stay inside the folder
- [APR-004](https://github.com/promptware-works/promptarch/blob/main/principles/APR-004-canonical-source.md): one
  source for promptware that runs in several places
- [APR-017](https://github.com/promptware-works/promptarch/blob/main/principles/APR-017-graceful-degradation.md): what
  to do when something fails

## Amendments

- 2026-12-27: R6 allows a path that the skill is about, and names temporary folders.
