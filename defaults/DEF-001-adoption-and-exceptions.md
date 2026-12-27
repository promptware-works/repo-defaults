---
id: DEF-001
title: Adoption and exceptions
status: Accepted
profile: base
created: 2026-12-27
accepted: 2026-12-27
supersedes:
superseded_by:
---

# DEF-001: Adoption and exceptions

## In short

To adopt the defaults, a repository adds one file, `repo-defaults.toml`, that names a source and a
release. Every accepted default for its kind then applies, unless the file lists an exception with a reason.

## Problem

Good working rules usually spread by copying. The copy is edited, the original moves on, and after a year
nobody can say which version is right or whether a difference was intended.

Strict central rules fail in another way. A project that cannot follow one of them ignores it quietly, and the
rule still looks as if it were in force.

## Rules

**R1. One record.** *Checked.* An adopting repository has a file `repo-defaults.toml` at its root. A repository
without it has adopted nothing.

**R2. A named source and release.** *Checked.* `source` gives the address of the `repo-defaults` repository that is
followed: the public one, or a copy that an organisation keeps for itself. `version` names a release published
there, such as `v0.1.0`. It never names a branch.

**R3. Adopted unless listed.** *Judgement.* Every default that is `Accepted` in that release and belongs to the
repository's profiles (DEF-002) applies in full, except where the record lists an exception.

**R4. Four kinds of exception.** *Checked.* An exception names the default, one of these states, and a reason:

| State | Meaning | Also needed |
| --- | --- | --- |
| `not-applicable` | The situation the default covers does not occur here | |
| `deferred` | It will apply later | the reason says what ends the delay |
| `refined` | Every rule holds, and local rules add to it | a local decision |
| `deviates` | At least one rule does not hold | a local decision |

`rules` may limit an exception to certain rules. Without it, the exception covers the whole default. `paths` may limit
it to certain files or folders, such as existing skills. Whatever is added elsewhere has to follow the rule.

**R5. Local decisions are written down.** *Checked.* For `refined` and `deviates`, `decision` gives the path of a
decision record in the same repository. The record says what is done instead and why.

**R6. Link to rules, do not copy them.** *Judgement.* An adopter links to a default and does not keep its own version
of the text. Files from `templates/` and `shared/` are different: they are made to be copied. A copy from
`shared/` names its source file and release in its first line.

**R7. Updates are deliberate.** *Judgement.* Moving to another release is a change of its own. The person updating
reads the release notes and adds any exception that is now needed.

**R8. Record and check program match.** *Checked.* Where the check program is used, its version is the one named in
the record.

**R9. Versions tell adopters what to expect.** *Judgement.* `repo-defaults` uses Semantic Versioning:

- **Major**: an existing rule or the record format changes, and a repository that complied may have to change.
- **Minor**: new defaults or new rules. The release notes list each one, because an adopter takes them on when it
  updates.
- **Patch**: no rule changes its meaning.

Before `v1.0.0`, a minor release may also contain changes of the major kind. The release notes mark them.

**R10. Identifiers are permanent.** *Checked.* Default and rule numbers are never reused. A withdrawn rule keeps its
number and is marked as withdrawn.

### Example

```toml
source  = "https://github.com/promptware-works/repo-defaults"
version = "v0.1.0"
kind    = "promptware"
adr_dir = "docs/adr"        # where local decisions live; this is the default

[exceptions.DEF-004]
state    = "deviates"
rules    = ["R2"]
reason   = "Our release tool needs its own branch."
decision = "docs/adr/0007-release-branch.md"
```

## Why

**A file, not a table in a document.** People and programs read the same record. A check can report on exactly
the rules that apply, and an AI agent can find out what holds without interpreting prose.

**Only exceptions.** A list of everything adopted is long, and mostly says "yes". A short list shows the
interesting part: where this repository is different. The price is that the reader needs the index to see the
whole picture.

**Exceptions without asking.** No one has to approve an adopter's exception. The aim is an honest record, not
control. If many public adopters differ from the same rule, that is a sign to review the rule.

**A release, not the latest state.** Following a branch would change a repository's rules overnight. A named
release changes only when someone decides to change it.

**The source is always written out.** A version number means nothing without the place it belongs to. Assuming the
public address when none is given would save a line, but it would tie every record to one host and one owner.

**TOML.** It allows comments, it is easy to write by hand, and current Python versions read it without extra
packages. JSON allows no comments. YAML needs an additional library.

## Cost

- One more file at the root, and a decision record for each real deviation.
- Updates do not arrive by themselves. A repository that never updates stays on old rules.
- A minor release can bring work, because new defaults apply once the adopter updates.

## When to differ

A repository that cannot accept R1 to R4 cannot be said to adopt the defaults. It can still use them as a source
of ideas, with no record at all. The check program therefore checks R1 and R4 even if an exception names them.

An existing repository rarely meets every rule on the first day. `deferred` exists for this: adopt now, list what
is still open, and remove the entries one by one.

## Related

- [DEF-002](DEF-002-kinds-and-profiles.md): which defaults belong to which repository
- [Semantic Versioning 2.0.0](https://semver.org/)
- [TOML](https://toml.io/)

## Amendments

- 2026-12-27: R4 adds `paths`.
