# Changelog

Changes that adopters will notice, newest release first.

## v0.7.0 (2026-12-29)

DEF-016 on commits is accepted.

- **DEF-016 on commits is accepted,** for every repository. When you update, add a table `[commits]` to
  `repo-defaults.toml` with the addresses that may appear in your commits. The base template has an example. The
  check then reads the commits of each change request: the form of their first lines (DEF-016.R1) and their
  addresses (DEF-016.R6). This can bring new findings.
- The guide for new repositories gives its first commit the form `chore: adopt repo-defaults v0.7.0`.
- The texts in `shared/` name the new release. Copy them again; their content is the same.

## v0.6.0 (2026-12-29)

Commits and branches get rules, and a release branch may keep the name `master`.

- **The text `shared/consent.md` has changed. Please copy it again.** Before an **act** step, a skill now looks at the
  target once more after the yes. If something has changed since the plan, it stops and asks again.
- **A release branch called `master` can stay** (DEF-004.R1). Set `release_branch = "master"` in
  `repo-defaults.toml`, and the check treats it as `main`. Until now this needed an exception, and a person checked
  DEF-004.R2, R5 and R9. If you recorded that exception, you can remove it.
- **Work branches are named `type/description`,** such as `feat/export-to-csv`, `hotfix/crash` or
  `release/v1.4.0` (DEF-004.R10). The check reads the name of the branch in each change request. `main` and the
  collecting branch keep their names. This can bring a new finding when you update.
- **Proposed: DEF-016 on commits,** for every repository. Commit messages follow Conventional Commits, and an agent
  names its tool and model in a trailer `Assisted-by: TOOL:MODEL`. Once accepted, the check reads the commits of each
  change request: their first lines, and whether every address matches a list under `[commits]` in
  `repo-defaults.toml`. The base template has an example list.
- The other texts in `shared/` name the new release. Copy them again too; their content is the same.

## v0.5.0 (2026-12-28)

A trial installation in three real tools, and test runs with real models, led to these changes.

- **The text `shared/consent.md` has changed. Please copy it again.** It now says that a usual folder such as `outputs/`
  is not a place that the user named, that announcing is not asking, and that a false approval is always reported.
- A skill should repeat its version in the text, as `Version: 1.0.0` (DEF-008.R3). The check reports only a version that
  differs from the header.
- **A withdrawn plugin stays listed for a while** with its last version, so that users can still read the notice
  (DEF-011.R9).
- The trial before a release uses a Git address or a listing, not a local folder (DEF-010.R9).
- For commands, a line such as `Effect: act` in the text is better than an entry in the header (DEF-008.R10).
- The other texts in `shared/` name the new release. Copy them again too; their content is the same.

## v0.4.0 (2026-12-27)

A trial with real plugin repositories led to these changes.

- **Agents and commands need an effect.** The check now also reads Markdown files in folders named `agents` or
  `commands` (DEF-006.R1). DEF-008.R10 says where the effect stands. This can bring new findings when you update.
- An exception can be limited to `paths`, such as existing skills. New skills are then still checked (DEF-001.R4). If
  you have deferred a rule for old skills, please add their paths.
- **Fixed temporary folders are named in DEF-005.R6.** A path that the skill is about is now allowed. The check reports
  only personal home folders and fixed temporary folders, and leaves other paths to a person.
- A GitHub workflow passes DEF-013.R4 if each of its jobs names its own permissions.
- The message for a missing `SECURITY.md` says what to do if your organisation has one policy for all repositories.
- The check is much faster in large repositories.
- The texts in `shared/` name the new release. Copy them again when you update; their content is the same.

## v0.3.0 (2026-12-27)

New defaults apply as soon as you update. No existing rule has changed for repositories without the new trait.

- DEF-013 on security and DEF-014 on AI contributors, for **every** repository. When you update, you need a `SECURITY.md` and
  an `AGENTS.md`. The base template has both.
- DEF-015 on a wiki that a language model keeps, for `documentation` repositories with the new trait `wiki`. DEF-002 is
  amended to add the trait.
- For GitHub, the check reads the workflows: their permissions, and whether foreign actions are pinned.
- The texts in `shared/` name the new release. Copy them again when you update; their content is the same.

## v0.2.0 (2026-12-27)

New defaults apply as soon as you update. No existing rule has changed.

- DEF-012, the first default of the documentation profile. It covers publishing, private content, sources and what to do
  after a mistake. A `documentation` repository takes it on when it updates.
- DEF-009 to DEF-011, the defaults of the marketplace profile. They cover the versions of plugins and their skills, what
  a plugin has to contain, and where it is offered and withdrawn. A repository with the trait `marketplace` takes them on
  when it updates, and lists its plugins in `repo-defaults.toml`.
- The templates guide names the current place for issue templates on GitHub, `.github/ISSUE_TEMPLATE/`.
- The report says that a missing effect is reported under DEF-006.R1, not under DEF-008.R3.
- The texts in `shared/` name the new release. Copy them again when you update; their content is the same.

## v0.1.0 (2026-12-27)

- DEF-001 to DEF-004, the defaults of the base profile that every repository starts with.
- DEF-005 to DEF-008, the defaults of the promptware profile. They cover host independence, consent, run outputs and
  skill structure.
- Texts on consent, outputs and secrets for skills to carry.
- Templates for the base and promptware profiles, and texts for issues and change requests.
- A check program in Python, and an action for GitHub that runs it.
- Guides for new and for existing repositories.
- A finished sample skill, `meeting-summary`.
