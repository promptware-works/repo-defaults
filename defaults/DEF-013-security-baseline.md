---
id: DEF-013
title: Security baseline
status: Accepted
profile: base
created: 2026-12-27
accepted: 2026-12-27
supersedes:
superseded_by:
---

# DEF-013: Security baseline

## In short

Every repository protects four things: its secrets, its automation, its accounts and the people who find a weakness.
Automation gets as little access as possible and runs only code that somebody has chosen.

## Problem

A small repository has no security team and seems too unimportant to attack. Yet its automation holds a key for
publishing, and it runs a tool from a stranger under the name `v3`. One day that name points to other code. The new
code reads the key, and nobody in the repository has changed a line.

The person who notices it looks for a way to report it, finds none, and opens a public issue.

## Rules

**R1. No secrets in the repository.** *Judgement.* Passwords, keys and tokens are kept where the hosting service or the
tool stores secrets. Where the service can search for secrets, and reject a push that contains one, this is switched
on.

**R2. An exposed secret is replaced at once.** *Judgement.* Deleting it is not enough, because it stays in the history
and in copies. The replacement comes first, the cleaning up afterwards.

**R3. A private way to report.** *Checked.* A file `SECURITY.md` says how to report a weakness without making it
public, and which releases are repaired. It is at the root, in `docs/` or in `.github/`.

**R4. Automation may only read.** *Checked.* An automated job starts with permission to read the content and nothing
else. A job that needs more asks for it by itself, and for that permission only.

**R5. Foreign code is pinned.** *Checked.* Code from others that runs in the automation is named by its full commit or
by the digest of its content, or is fixed in a lock file. A name such as `v3` or `main` can point to other code
tomorrow.

**R6. Changes from strangers get no secrets.** *Judgement.* A change request from a fork is tested without secrets and
without permission to write. A job that has either of them does not run code from such a change.

**R7. Known weaknesses are looked for.** *Judgement.* Someone regularly learns about weaknesses in the code and tools
the repository depends on, by an automatic notice where there is one. Updates are reviewed like any other change.

**R8. Accounts are protected.** *Judgement.* Everyone who may write uses a second factor to sign in. Access that is no
longer needed is removed, including that of programs and AI agents.

## Why

**A short list.** Longer catalogues exist and are worth reading. Most small repositories never finish them. These rules
cost little and stop the attacks that need no special interest in the repository.

**Pinning in spite of the effort.** A pinned version gets no corrections by itself. But a moving name lets others
change what runs with your permissions, and you would not see it. A program can propose the updates, and a person looks
at them.

**A file for reports.** People who find a weakness usually want to help. Without a private way, they have to choose
between silence and the public.

**Protected branches are not repeated here.** DEF-004.R4 covers them.

## Cost

- Pinned code needs regular updates, or it grows old with its weaknesses.
- Separate permissions for each job take a few more lines, and a missing one is found only when the job fails.
- Someone has to read the reports and the notices.

## When to differ

- **No automation.** No exception is needed: R4 to R6 then have nothing to apply to.
- **The organisation has its own way to report,** for example a common address. `SECURITY.md` can be one sentence that
  points there.
- **Actions from your own organisation** that you want to follow without pinning. Record `deviates` for R5, and say who
  can change them.
- **Stricter needs,** such as signed commits. Record `refined`, and add them.

There is no good reason to differ from R1 or R2.

## Related

- [DEF-004](DEF-004-branches-and-releases.md): protected branches
- [DEF-012](DEF-012-documents.md): private content in documents
- [Secure use of GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use): permissions,
  pinning and forks on one hosting service (read on 2026-12-27)
