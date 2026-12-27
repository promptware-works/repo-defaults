# repo-defaults

**Working rules for repositories shared by people and AI agents. Adopt them by reference, and say where you
differ.**

> **Early release.** The base, promptware and documentation profiles are ready to adopt. The marketplace profile is
> still to come. Before `v1.0.0`, a minor release may change existing rules.

Every new repository raises the same questions: where changes start, how they are released, what an AI agent
may do without asking. This repository offers one considered answer to each. We call these answers *defaults*: each
one is a decision record with its reasons and its cost, and it applies unless you say otherwise.

## How it works

1. **Choose your kind.** Codeware, promptware, hybrid or documentation. The kind selects a short list of
   defaults ([DEF-002](defaults/DEF-002-kinds-and-profiles.md)).
2. **Add one file.** `repo-defaults.toml` names the source and release you follow:

   ```toml
   source  = "https://github.com/promptware-works/repo-defaults"
   version = "v0.1.0"
   kind    = "promptware"
   ```

3. **List your exceptions.** Any default can be set aside or changed, with a reason
   ([DEF-001](defaults/DEF-001-adoption-and-exceptions.md)).

4. **Check it, if you like.** One Python program checks every rule that a machine can check, and lists the ones that
   need a person. It needs Python 3.11 or newer and Git, and no extra packages:

   ```sh
   python3 <copy of repo-defaults>/checks/repo_defaults.py <your repository>
   ```

   In a change request, add `--from <branch> --into <branch>`. On GitHub, [action.yml](action.yml) does this for you.
   Check out the full history first (`fetch-depth: 0`), or the branch rules cannot be checked.

The guides go through this step by step: [start a new repository](docs/adopt-new.md) or
[add the defaults to an existing one](docs/adopt-existing.md).

The defaults depend on no organisation, hosting service, AI tool or framework. They need Git and a way to review
changes.

You can also just read the defaults and take the ideas. Nothing here binds a repository that has not added the file.

## Defaults

The [index](defaults/README.md) lists every default by profile, with its status. The [templates](templates/README.md)
are files to copy when you adopt them.

A page in this repository is in force unless it says otherwise at the top
([DEF-012](defaults/DEF-012-documents.md)).

## Related project

- [promptarch](https://github.com/promptware-works/promptarch): principles for building promptware. It explains
  the *why*; `repo-defaults` covers the daily running of a repository. You can use either without the
  other.

## Maintainer

D. Maxios ([@dmaxios](https://github.com/dmaxios)) accepts defaults and publishes releases.

## Licences

| Content | Licence |
| --- | --- |
| Defaults and other text | [CC BY 4.0](LICENSE-docs) |
| Code | [Apache-2.0](LICENSE) |
| Templates and shared texts, made to be copied | [CC0 1.0](LICENSE-templates) |

[NOTICE](NOTICE) says which file falls under which licence.
