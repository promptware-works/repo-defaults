---
id: DEF-002
title: Kinds and profiles
status: Accepted
profile: base
created: 2026-12-27
accepted: 2026-12-27
supersedes:
superseded_by:
---

# DEF-002: Kinds and profiles

## In short

A repository states one kind: `codeware`, `promptware`, `hybrid` or `documentation`. The kind is chosen by what
the repository mainly produces, and it decides which groups of defaults, called profiles, apply.

## Problem

A rule about how a skill asks for consent means nothing in a repository of meeting notes. A rule about publishing
documents does not help a library. If every default applied everywhere, most adopters would spend their first hour
writing exceptions.

File types do not settle the question. A collection of agent skills is mostly Markdown, and so is a handbook. Yet
one is software that a model carries out, and the other is text for people.

## Rules

**R1. One kind.** *Checked.* `kind` in `repo-defaults.toml` has exactly one of the four values below.

| Kind | Mainly produces | Example |
| --- | --- | --- |
| `codeware` | software that a compiler or interpreter runs | a web service, a library |
| `promptware` | content that a model reads and acts on at run time | a set of skills, an agent |
| `hybrid` | both, and neither is clearly the main part | an app built equally on code and agents |
| `documentation` | text and media for people | a handbook, project records |

**R2. The main product decides.** *Judgement.* Ask what would be missing if the repository disappeared. A program,
an agent's behaviour, or something to read? The answer is the kind. The number of files does not matter.

**R3. Supporting content does not change the kind.** *Judgement.* A library with a manual is still `codeware`. A
handbook with a skill that helps its own authors is still `documentation`. Once people elsewhere install that
skill, it has become a product and belongs in a repository of its own.

**R4. Traits add to a kind.** *Checked.* `traits` lists special properties that bring in further defaults:

- `marketplace`, for a `promptware` or `hybrid` repository from which others install plugins
- `wiki`, for a `documentation` repository whose pages are kept by a language model

**R5. Kind and traits select the profiles.** *Checked.*

| Profile | Applies to |
| --- | --- |
| base | every kind |
| promptware | `promptware`; `hybrid`, for its prompt part |
| marketplace | the trait `marketplace` |
| documentation | `documentation` |
| wiki | the trait `wiki` |

Each default names its profile in its header. Supporting content (R3) does not bring in a profile, although its
authors are free to follow one.

**R6. A hybrid names its parts.** *Judgement.* The README of a `hybrid` repository says which folders are the
prompt part, so that readers know where the promptware profile applies.

**R7. A change of kind is a decision.** *Judgement.* It is made in a change request of its own, which also
reviews the listed exceptions, because a different set of defaults now applies.

## Why

**Main product, not file type.** The rules differ because the products fail in different ways. Code breaks a
build. A changed prompt shifts behaviour without any error. A published document misleads its reader. The kind
follows the product, so it also follows the risk.

**Known terms.** *Promptware*, *codeware* and *hybrid* are used as in
[APR-000](https://github.com/promptware-works/promptarch/blob/main/principles/APR-000-promptware.md). That
principle speaks about software. This default adds `documentation` for repositories whose product is not software.

**Declared, not detected.** A program could guess the kind from the files, but it would be wrong in the cases that
matter most. One line written by a person is more reliable.

**Few kinds.** Separate kinds for libraries, services or websites were considered. No planned default would treat
them differently, so the distinction would add a choice without any effect. A new trait can be added when a
default needs one.

**No separate profile for codeware.** Practices for code are well covered elsewhere. A codeware repository follows
the base profile only.

## Cost

- Some repositories sit on a border, and the maintainers have to choose.
- A repository with several unrelated products gets one kind, which may fit some of its content poorly.
- `hybrid` needs extra explanation in the README.

## When to differ

- **Several products in one repository.** Choose the kind of the most important one, and record `not-applicable`
  or `deferred` for defaults that do not fit. If the list grows long, consider splitting the repository.
- **An experiment that may become anything.** Choose the closest kind today. Changing it later is cheap (R7).

There is no reason to deviate from R1. Without a kind, no one can tell which defaults apply.

## Related

- [DEF-001](DEF-001-adoption-and-exceptions.md): the file that holds `kind` and `traits`
- [APR-000](https://github.com/promptware-works/promptarch/blob/main/principles/APR-000-promptware.md): promptware
  and codeware

## Amendments

- 2026-12-27: R4 and R5 add the trait `wiki` and its profile. Nothing changes for repositories without it.
