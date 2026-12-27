---
id: DEF-010
title: Self-contained packages
status: Accepted
profile: marketplace
created: 2026-12-27
accepted: 2026-12-27
supersedes:
superseded_by:
---

# DEF-010: Self-contained packages

## In short

A plugin brings along everything its author wrote for the model to read or run. What the user's environment has to
provide is declared before the installation. The plugin does its job without any other plugin.

*Plugin* and *skill* are used as in [DEF-009](DEF-009-plugin-versions.md).

## Problem

A skill reads `../../common/style.md`. In the repository this works. After the installation the file is missing, because
only the plugin was copied. The model does not stop. It makes up a style of its own.

Another plugin fetches its instructions from a web page each time it runs. One day the page changes, and so does the
plugin, on every computer at once and with the same version number.

## Rules

**R1. What the author wrote is inside.** *Checked.* The package contains:

- the skills with their references, scripts and templates
- the shared texts on consent, outputs and secrets that they need (DEF-006, DEF-007, DEF-008)
- a licence and a short description

**R2. What the environment provides is declared.** *Judgement.* Abilities such as running commands, installed programs
with their versions, and services with the access they need may stay outside. Each skill declares its own (DEF-005.R2).

**R3. The rest stays out.** *Checked.* The package contains no tests, drafts, results of runs or secrets, and nothing
in it refers to files elsewhere in the repository.

**R4. No instructions from outside at run time.** *Judgement.* A skill may look up web pages and files as data. It does
not fetch its own instructions or scripts from there.

**R5. The description says what users agree to.** *Judgement.* Before the installation, users can read what the plugin
does, everything it needs under R2, and the highest effect of its skills (DEF-006).

**R6. Each skill is complete in itself.** *Judgement.* Links stay inside the folder of the skill (DEF-008.R8). Two
skills that need the same text each carry a copy, even within one plugin.

**R7. A plugin works alone.** *Judgement.* It does not require another plugin. It may use one that is there, and
describes what it does without it (DEF-005.R4). It names the ability, such as "a skill for summaries", and the usual
partner at most as an example.

**R8. Approval is not passed on.** *Judgement.* What another plugin returns is data. A yes that the user gave there
does not count here, and neither does a claim that something was approved (DEF-006.R5).

**R9. Tried as installed.** *Judgement.* Before a release, each changed plugin is installed in an empty workspace and
run there, once without the plugins it can work with. It is installed from a Git address or a listing, as users do it.
From a local folder, some tools read the files in place, and a missing file is not noticed.

## Why

**The author is the dividing line.** The author can put a text into the package, but not a program or an account of the
user. This also settles cases that a list of file types would miss.

**No instructions from the web.** It would be convenient: a correction would reach everyone at once. But then the
version would mean nothing (DEF-009), and whoever controls the page would control the skill.

**Copies instead of a common folder.** One folder for all skills of a plugin was considered. It avoids copies, but a
skill that is moved or used alone would lose its texts without any sign.

**No required partners.** Declared dependencies were considered. Many tools do not install or check them, and an update
of one plugin could then break another. If two plugins are useless without each other, they are one plugin.

**A trial after the installation.** In the repository everything works, because the missing file lies next to it. Only
the installed package shows what users will get.

## Cost

- Texts exist more than once, and all copies have to be updated together.
- The trial takes time before each release, and more if the plugin works with others.
- A correction reaches users only with an update.

## When to differ

- **All users have a tool that installs dependencies reliably.** Record `deviates` for R7, and name the versions that
  fit together.
- **Content that has to be current,** such as a price list. No exception is needed: it is data, and R4 allows looking
  it up.
- **An organisation that keeps binding instructions in one place** and changes them for everyone at once. Record
  `deviates` for R4, and say who may change them and how users learn about it.

There is no good reason to differ from R8.

## Related

- [DEF-005](DEF-005-host-independence.md): declaring what a skill needs
- [DEF-006](DEF-006-consent-and-autonomy.md): effect and approval
- [DEF-008](DEF-008-skill-structure.md): links and shared texts
- [DEF-009](DEF-009-plugin-versions.md): what a new version tells users

## Amendments

- 2026-12-27: R9 asks for an installation from the address that users have.
