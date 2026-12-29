---
id: DEF-016
title: Commits
status: Accepted
profile: base
created: 2026-12-28
accepted: 2026-12-29
supersedes:
superseded_by:
---

# DEF-016: Commits

## In short

Commit messages follow Conventional Commits: a type, then what changes, then why. Facts about the commit, such as
which AI model helped, go in trailers at the end. Every address in a commit is one the repository has agreed to
publish.

## Problem

A year from now, someone finds a fault and runs `git log`. The messages say "fix", "wip" and "changes". Nothing says
which change was meant for users, why a line was changed, or that an agent wrote it with a certain model.

Another contributor makes their first commit with the address that their computer suggests: a private one. The change
is merged into a public repository. Removing the address now means rewriting history, and copies already exist.

## Rules

**R1. The first line follows Conventional Commits.** *Checked.* It has the form `type(scope)!: description`. The
scope and the `!` are optional. The type is one of `feat`, `fix`, `docs`, `refactor`, `perf`, `test`, `build`, `ci`,
`style`, `chore` and `revert`. The description says in the imperative what changes, such as "add a check for commit
addresses", with no full stop. The whole line has at most 72 characters. Merge commits, and those that Git writes for
a revert or a fixup, are left as Git writes them.

**R2. The type tells users what to expect.** *Judgement.* `feat` adds something that users of the repository will
notice, and `fix` corrects it. In a documentation repository the content is the product: a new page is a `feat`, and
`docs` is for text about the repository itself. A change that may force users to change is marked with `!`, or with
a trailer `BREAKING CHANGE: what to do`.

**R3. The body says why.** *Judgement.* After a blank line, the body explains the reason and what a reviewer should
know, unless the first line already makes it clear. It names the issue if there is one. Lines are wrapped at 72
characters.

**R4. Facts go in trailers.** *Judgement.* Lines in the form `Key: value` at the end of the message, after a blank
line, are Git trailers. Conventional Commits calls them footers. A person who helped is named in
`Co-authored-by: Name <address>`.

**R5. Agent work names the tool and the model.** *Judgement.* If an agent wrote a substantial part of a commit
(DEF-014.R3), the commit has the trailer `Assisted-by: TOOL:MODEL`. `MODEL` is the identifier that the tool reports,
not a marketing name. A tool that adds its own line, such as `Co-authored-by`, may keep it. An agent never adds a line
that only a person may give, such as `Signed-off-by`.

**R6. Known addresses only.** *Checked.* Every address in the commits of a change request matches a pattern in the
record: those of the author and the committer, and those in `Co-authored-by` lines. In a public repository, the
patterns describe addresses meant to be published. One example is the private address that GitHub gives each
account, `ID+name@users.noreply.github.com`. An internal repository can list the domain of the organisation.

### Example

```text
feat(checks): add a check for commit addresses

A private address in a public commit can only be removed by rewriting
history. The check compares each commit in a change request with the
list in repo-defaults.toml.

Refs: #31
Assisted-by: Claude Code:claude-opus-5-5
```

```toml
[commits]
addresses = ["*@users.noreply.github.com", "noreply@github.com"]
```

## Why

**A widely known format.** Many contributors and tools already know Conventional Commits. The type shows a reviewer
at a glance what a change claims to be. It also suggests the next version: `fix` a patch, `feat` a minor, `!` a major
release (DEF-004.R6).

**Types, but no generated changelog.** Tools can write a changelog from the types. DEF-004.R5 still asks for one
written for the people who use the release, so the messages help that person and do not replace them.

**A plain Git style was considered.** A short first line and a body are what Git expects, and R3 keeps them. Without
a type, a reader has to open every change to see whether it matters to them.

**One trailer for agents, with a fixed form.** The name `Assisted-by` comes from the Linux kernel, where the form has
changed between releases. A free line such as "IDE: editor | LLM: model" cannot be read by a program. A trailer can:
`git log --format='%(trailers:key=Assisted-by)'` finds every commit a model helped with.

**A list, not one service's address.** A rule that said "use the noreply address" would depend on one hosting
service. A list of patterns works with any service, and inside an organisation too. The check reads only commits that
are not merged yet, while fixing them is still cheap (DEF-012).

## Cost

- Contributors have to learn the types, and choosing between `feat` and `fix` takes judgement.
- A rejected commit has to be rewritten on its branch, for example with `git commit --amend --reset-author`.
- The list of addresses has to be kept up to date. A new contributor sets an allowed address before the first commit.
- Older history is not checked.

## When to differ

- **The repository has its own established style.** Record `deviates` for R1 and R2, and describe it.
- **Change requests are squashed** into one commit when merged. Record `refined`, and apply R1 to R5 to the title and
  description of the change request.
- **The hosting service merges or edits commits** under its own address, such as GitHub's `noreply@github.com`. No
  exception is needed: add the address to the list.
- **An organisation has to keep more records,** such as the version of the tool. Record `refined`, and add trailers.

## Related

- [DEF-004](DEF-004-branches-and-releases.md): branch names use the same types (R10), and the changelog
- [DEF-012](DEF-012-documents.md): private content, and rewriting history
- [DEF-014](DEF-014-ai-contributors.md): saying when an agent did the work
- [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)
- [git-interpret-trailers](https://git-scm.com/docs/git-interpret-trailers)
- [AI Coding Assistants, kernel 7.2](https://kernel.org/doc/html/v7.2/process/coding-assistants.html): where
  `Assisted-by: AGENT_NAME:MODEL_VERSION` comes from (read on 2026-12-28)
- [Email addresses reference](https://docs.github.com/en/account-and-profile/reference/email-addresses-reference): the
  private address on one hosting service (read on 2026-12-28)
