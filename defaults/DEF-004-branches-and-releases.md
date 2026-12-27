---
id: DEF-004
title: Branches and releases
status: Accepted
profile: base
created: 2026-12-27
accepted: 2026-12-27
supersedes:
superseded_by:
---

# DEF-004: Branches and releases

## In short

`main` holds what has been released, and nothing else. Work collects on `develop`, or on `draft` in a documentation
repository. A person decides when it becomes a release.

## Problem

Most visitors see the default branch first. They read it, clone it, and some tools install directly from it. If
unfinished work is there, they get unfinished work, and nothing tells them so.

Contributors have the opposite question: where do I start, and where do I send my change? People can ask. An AI
agent usually guesses, and it tends to guess the default branch.

## Rules

**R1. `main` is the released state.** *Judgement.* `main` is the default branch and holds only released content.
Until the first release there is nothing to protect, so R2, R5 and R9 start to apply with that release.

**R2. Two ways into `main`.** *Checked.* A change request into `main` comes from the collecting branch, or from a
branch named `hotfix/...` for an urgent repair. Both must be in the same repository, not in a fork.

**R3. One collecting branch.** *Checked.* It is called `draft` in a `documentation` repository and `develop` in every
other. Work branches start from it and return to it. Outside contributors send their changes there from a fork.

**R4. No direct pushes.** *Judgement.* Changes reach `main` and the collecting branch through a change request whose
checks have passed. Where the hosting service can enforce this, the setting is switched on.

**R5. Each change to `main` is a release.** *Checked.* A change request into `main` adds a new version to
`CHANGELOG.md`, with the changes a user would notice.

**R6. Versions carry meaning.** *Judgement.* Where others depend on the content, versions follow Semantic
Versioning. Elsewhere a date is enough, such as `2026-12-27`.

**R7. A person decides to release.** *Judgement.* A maintainer approves the change request into `main`. Automation may
prepare a release before that decision and publish it afterwards. It does not make the decision.

**R8. A release has a permanent tag.** *Judgement.* The released commit on `main` is tagged with its version, with a
`v` before a version number. A published tag is never moved or used again. A faulty release is followed by a new one.

**R9. `main` flows back.** *Checked.* After each release or hotfix, `main` is merged into the collecting branch. The
next change request into `main` starts from a branch that contains everything already there.

### Example

```text
fix/typo ──┐
new-export ┴─> develop ──(release)──> main, tag v1.4.0
                  ^                     │
                  └────(flows back)─────┘

hotfix/crash ────────────────────────> main, tag v1.4.1 ──(flows back)──> develop
```

## Why

**The default branch is a promise.** It is what people see and what tools fetch when nobody names a version. Keeping
it released makes the careless choice the safe one.

**One main line only was considered.** Working directly from `main` with short branches is simpler and suits teams
that release every change. It needs strong automated tests, and prompts and documents seldom have those. It also
leaves unreleased work on the default branch.

**A separate branch for each release was considered.** It helps when several versions are maintained at once. Most
repositories maintain one.

**A different name for documents.** `draft` tells a writer what the branch contains without any knowledge of
software development.

**Not tied to a hosting service.** The rules need only Git and some form of reviewed change. The check program is
told which branches a change request connects, so any service, or a person at a terminal, can supply them.

## Cost

- Every change is merged twice before users see it, and each release needs a merge back.
- New contributors have to learn that the default branch is not where work starts.
- Without protection settings on the hosting service, R4 depends on discipline.

## When to differ

- **Every change is released at once,** as with many websites and internal services. Record `deviates` for R2, R3 and
  R9, and work from `main`. Add R5 if not every change gets a version of its own.
- **Older versions still get repairs.** Record `refined`, and describe the extra branches. They do not lead into
  `main`, so every rule still holds.
- **The default branch has another name** and many links depend on it. Record `deviates` for R1, and name the
  branch. The check program knows only `main`, so a person has to check R2, R5 and R9.
- **A release tool needs its own branch.** Record `deviates` for R2.

## Related

- [DEF-002](DEF-002-kinds-and-profiles.md): the kind decides the name of the collecting branch
- [DEF-003](DEF-003-issues-and-decisions.md): what has to exist before work starts
- [Semantic Versioning 2.0.0](https://semver.org/)
