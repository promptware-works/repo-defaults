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
| [DEF-013](DEF-013-security-baseline.md) | Which protections does every repository need? | Accepted |
| [DEF-014](DEF-014-ai-contributors.md) | What may an AI agent do, and who answers for it? | Accepted |
| [DEF-016](DEF-016-commits.md) | How is a commit message written, and which addresses may a commit show? | Accepted |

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
| [DEF-012](DEF-012-documents.md) | How are documents drafted, published and kept safe? | Accepted |

## Wiki: pages kept by a language model

| Default | Question | Status |
| --- | --- | --- |
| [DEF-015](DEF-015-llm-maintained-wiki.md) | How can a model keep a wiki without losing the sources? | Accepted |

## Marketplace: plugins that others install

| Default | Question | Status |
| --- | --- | --- |
| [DEF-009](DEF-009-plugin-versions.md) | What do major, minor and patch mean for prompts? | Accepted |
| [DEF-010](DEF-010-self-contained-packages.md) | What must travel with a plugin? | Accepted |
| [DEF-011](DEF-011-source-and-channels.md) | Which copy is right, and how is a plugin withdrawn? | Accepted |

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
