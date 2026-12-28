# Contributing

This repository follows its own [defaults](defaults/README.md). Any exceptions are in
[repo-defaults.toml](repo-defaults.toml). These instructions apply to people and AI agents alike.

## Making a change

1. **Start from an issue** if the change needs explaining. Small fixes do not need one.
2. **Start your work branch at `draft`**; `main` is only for releases. Name it `type/description`, such as
   `fix/broken-link` ([DEF-004.R10](defaults/DEF-004-branches-and-releases.md)). Without write access, work in a fork.
3. **Look for private content before you push or post.** This repository is public, so everyone can see every branch,
   issue and comment at once. Leave out passwords, personal data and internal details
   ([DEF-012.R4](defaults/DEF-012-documents.md)).
4. **Open a change request into `draft`.** Link the issue, or say in a sentence why the change is needed.

`main` holds released content only, starting with the first release. The maintainer moves work there when releasing it.

## Proposing a default

1. Open an issue with the question the default should settle, and what goes wrong without it.
2. Copy [the template](defaults/TEMPLATE.md), and leave the status as `Proposed`.
3. Add it to the [index](defaults/README.md).

A good default is useful to repositories the author has never seen. It requires no particular organisation, hosting
service, AI tool or framework, and all of its examples are invented.

A decision that concerns only this repository is not a default. It goes into `docs/adr/`, in the format of the
[decision template](templates/base/docs/adr/TEMPLATE.md).

## Changing a check

Each rule marked *Checked* has one check in [checks/repo_defaults.py](checks/repo_defaults.py), and at least one passing
and one failing example in [tests/test_checks.py](tests/test_checks.py). Run the tests with Python 3.11 or newer:

```sh
python3 -m unittest discover tests
```

## Who decides

The [maintainer](README.md#maintainer) accepts defaults and decisions, and approves releases. An AI agent may draft and
recommend, but it does not accept.

Whoever opens a change request answers for it, also when an AI agent wrote it. Please read it before you ask others to,
and say that an agent did the work ([DEF-014](defaults/DEF-014-ai-contributors.md)).

## Licences

Contributions come under the licence of the files they change. [NOTICE](NOTICE) lists which licence covers what.
