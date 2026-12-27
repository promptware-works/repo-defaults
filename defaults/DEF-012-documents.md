---
id: DEF-012
title: Documents
status: Proposed
profile: documentation
created: 2026-12-27
accepted:
supersedes:
superseded_by:
---

# DEF-012: Documents

## In short

A document is published when it is on `main`, and it is in force unless it says otherwise. Private content is looked for
before new readers can see a text, not only before a release. Facts name their source, and guesses are marked as such.

## Problem

A reader finds a page about opening hours. Nothing says whether it is a draft, still valid or long replaced. A
colleague has a PDF of the same page with other times.

Private details are harder to repair. A name is deleted from a page, but the old text stays in the history, where every
new reader can find it.

An AI agent adds to both. It writes a convincing page in seconds, and a guess in it looks like a fact.

## Rules

**R1. Published means on `main`.** *Judgement.* A document is published when a release brings it to `main` (DEF-004).

**R2. Copies come from `main`.** *Judgement.* A PDF, a website or an attachment is made from released content and shows
its version or date. A draft may be shared for comments if the copy shows the word "Draft" and its date.

**R3. Only exceptions are marked.** *Judgement.* A document on `main` without a mark is in force, and the README says
so. One that is unfinished, only proposed, out of date or kept for the record says this at the top, and links to its
replacement if there is one. Documents with a status of their own, such as decision records, need no second mark.

**R4. Check before new readers can see it.** *Judgement.* Whoever shares content first makes sure that it holds no
passwords or keys, no personal data or internal details that these readers should not have, and nothing that may not be
shared. This is due:

- in a public repository, before each push, to any branch
- in a private one, before a copy leaves it

Comments, tracked changes, file properties and details stored in images count as content. Before more people get access
to a repository, the check also covers its history, issues, change requests and logs.

**R5. Check before `main`.** *Judgement.* A person who has read the change confirms that its facts are supported, that
it does not contradict other pages, and that its links work.

**R6. A person answers for both checks.** *Judgement.* A program or an AI agent may search and report. A person decides,
and has read every text that an agent wrote before it reaches `main`. One person may do both checks.

**R7. Sources where a reader needs them.** *Judgement.* Figures, quotations, legal or technical requirements, and
statements that may be disputed or go out of date name their source. It stands next to the statement and leads to the
passage, with a version or date if the source can change. Nobody names a source they have not opened.

**R8. Unconfirmed is marked in place.** *Judgement.* A statement that is not confirmed says so where it stands, for
example "Not confirmed: the hall may hold 200 people". A general note at the top is not enough.

**R9. One place for each fact.** *Judgement.* Other pages link to it and do not repeat it. If two pages disagree, one is
named as the page that counts, and the other is corrected.

**R10. After a mistake, limit the damage first.** *Judgement.* If private content has become visible, the order is:

1. Replace an exposed password or key at once. If it helps, take the page down or close the repository for a while.
2. Tell a maintainer privately, not in a public issue. The maintainer finds out whether people or authorities have to be
   informed.
3. Remove the content from every branch, and from every copy you control.
4. A maintainer decides whether the history is rewritten (R11).
5. Keep a short note of what happened, without the private content.

**R11. Rewriting history is an exception.** *Judgement.* It is justified when the content can still do harm and cannot
be made worthless, as with personal data. For this step alone, a maintainer may set DEF-004.R4 aside. DEF-004.R8 stays
in force: tags that contain the content are deleted and never used again, and a new version is released.

## Why

**`main`, not the moment of sending.** Counting a document as published when it is sent was considered. It is closer to
everyday use, but the moment is often unclear, and `main` would mean something else.

**Two checks at two moments.** In a public repository, everyone can read a draft. A privacy check just before the
release would come too late.

**Marks for exceptions only.** A status line on every page was considered. It would say the same almost everywhere, and
a wrong one would not stand out.

**A decision about history, not a reflex.** Rewriting breaks clones and links, and it cannot recall what others have
copied. A replaced password in an old commit is harmless; a home address is not.

## Cost

- A correction to a copy goes through `main` first. In urgent cases, a `hotfix/...` branch shortens the way.
- Before every push to a public repository, someone reads the change once more.
- Finding and naming sources takes time, and links to them break.
- No program can confirm these rules.

## When to differ

- **A second person has to check,** or pages need a date of their last review, as with safety instructions. Record
  `refined`, and add the local steps.
- **Another system publishes the documents** and keeps their versions. Record `deviates` for R1 and R2, and say where
  the valid text is.
- **Notes or minutes that are never in force.** Record `deviates` for R3, and say in the README how to read them.

There is no good reason to differ from R4 or R10.

## Related

- [DEF-001](DEF-001-adoption-and-exceptions.md): exceptions that need a local decision
- [DEF-003](DEF-003-issues-and-decisions.md): decision records and their status
- [DEF-004](DEF-004-branches-and-releases.md): releases, tags and urgent repairs
