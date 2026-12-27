# Defaults

Each file here is a default: a rule, or a small set of rules, that other repositories can adopt. How adoption works
is itself the first one.

## Base: every repository

| Default | Question | Status |
| --- | --- | --- |
| [DEF-001](DEF-001-adoption-and-exceptions.md) | How does a repository adopt a default, or differ from it? | Accepted |
| [DEF-002](DEF-002-kinds-and-profiles.md) | Which defaults apply to me? | Accepted |
| [DEF-003](DEF-003-issues-and-decisions.md) | What must exist before work starts, and who may accept a decision? | Accepted |
| [DEF-004](DEF-004-branches-and-releases.md) | Where do changes start, and how do they reach `main`? | Accepted |

## Promptware: skills, agents and prompts

| Default | Question | Status |
| --- | --- | --- |
| [DEF-005](DEF-005-host-independence.md) | What may a skill assume about the tool that runs it? | Accepted |
| [DEF-006](DEF-006-consent-and-autonomy.md) | When must a skill stop and ask? | Accepted |
| [DEF-007](DEF-007-run-outputs.md) | Where do results go, and how can they be traced? | Accepted |
| [DEF-008](DEF-008-skill-structure.md) | What does every skill file contain? | Accepted |

## Documentation: text and media for people

| Default | Question | Status |
| --- | --- | --- |
| [DEF-012](DEF-012-documents.md) | How are documents drafted, published and kept safe? | Proposed |

The marketplace profile has no defaults yet. The numbers DEF-009 to DEF-011 are kept free for it.

## Reading a default

- **Status.** `Proposed` is open for discussion and binds no one. `Accepted` is in force. `Superseded` has been
  replaced or withdrawn.
- **Rules** are numbered. Cite one as `DEF-001.R3`.
- ***Checked*** marks a rule that a program can verify. ***Judgement*** marks one that needs a person.
- **Default or ADR?** The defaults are kept here, numbered `DEF-NNN`. An ADR is a decision that an adopting
  repository records for itself, in its own folder.
- **Change request** means a proposed change that is reviewed before it is merged. GitHub calls it a pull request,
  GitLab a merge request.

To propose a default, fill in [the template](TEMPLATE.md).
