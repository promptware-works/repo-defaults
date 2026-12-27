# Changelog

Changes that adopters will notice, newest release first.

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
