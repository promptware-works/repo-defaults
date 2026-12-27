---
id: DEF-009
title: Plugin versions
status: Accepted
profile: marketplace
created: 2026-12-27
accepted: 2026-12-27
supersedes:
superseded_by:
---

# DEF-009: Plugin versions

## In short

Each plugin has a version of its own, and so does each skill in it. How far a version rises depends on what users
notice, not on how much text has changed. The repository is still released as a whole, and its changelog names every
plugin that changed.

A *plugin* is a package of skills that people install as one unit. "Skill" here means any prompt or agent in it.

## Problem

A plugin is updated. One of its skills used to save a summary, and now it also sends it to the team. Nothing fails, and
the version went from 1.4.2 to 1.4.3. Nobody looked, because small updates are harmless.

In code, a change that matters often breaks something. A changed prompt just behaves differently. The size of the change
says little: one word can turn a skill around, and a complete rewrite can leave it as it was.

## Rules

**R1. Each plugin has its own version.** *Judgement.* It follows Semantic Versioning, and it is the version that users
go by. The repository is released as a whole, with one changelog entry and one tag (DEF-004). That release may be named
by a version or by a date.

**R2. The level follows what users notice.** *Checked.*

| Level | When | Examples |
| --- | --- | --- |
| major | users have to adapt, or it does something they have not agreed to | a skill is removed or renamed; it needs new input; the result has another form or place; its effect rises (DEF-006); it needs new access or a new ability |
| minor | it can do more or behaves noticeably differently, but nobody has to adapt | a new skill; an optional input; one more section in the result |
| patch | it is meant to do the same, more reliably or more clearly | a correction; clearer wording |

Before `1.0.0`, a major change raises the middle number, as Semantic Versioning allows.

**R3. When in doubt, the higher level.** *Judgement.* This also holds when the author cannot tell whether a new wording
changes the behaviour.

**R4. A change means a new version.** *Checked.* A plugin or a skill whose files differ from the last release has a
higher version. One that has not changed keeps its version.

**R5. The plugin follows its skills.** *Checked.* Each skill has its own version (DEF-008.R3), with the levels of R2.
The plugin rises by the highest level among its skills. Removing a skill is major for the plugin, and adding one is
minor. The numbers themselves need not match: a skill may be at 0.4.0 in a plugin at 2.1.0.

**R6. The changelog connects the versions.** *Judgement.* The entry for a release names each changed plugin with its new
version. It describes what users will notice, not which lines were edited.

**R7. More power is highlighted.** *Judgement.* If a skill has a higher effect or needs new access, the entry says so
first, even before `1.0.0`.

**R8. The record lists the plugins.** *Checked.* For each plugin, `repo-defaults.toml` gives its folder, and the file
in that folder that holds its version. This is a JSON or TOML file with an entry `version` at the top level.

### Example

```toml
[plugins.note-tools]
folder  = "plugins/note-tools"
version = "plugin.json"        # a file in that folder
```

```markdown
## 2027-01-15

- `note-tools` 2.0.0: **The summary skill can now send the summary by email.** It asks before each message.
- `list-tools` 1.3.0: sorts by date if you ask for it.
```

## Why

**Not one version for all plugins.** It would need only one number. But a plugin would get a new version although
nothing in it changed, and one major change would look like a major change everywhere.

**Not a tag for each plugin.** Separate tags would show the exact files of each version. They would also multiply with
every release, and DEF-004 would need other rules. The changelog leads from a plugin version to the tag of its release.

**Separate versions for skills.** Giving every skill the number of its plugin was considered. A run record (DEF-007)
would then lead straight to the plugin. But the number would rise for skills that stayed the same, and say nothing
about them.

**A list in the record.** Each tool keeps the description of a plugin in a place of its own. A program that guesses
would miss some plugins without saying so.

**What users notice.** Authors know what they edited, and users know what they rely on. Only the second tells them
whether an update needs their attention.

## Cost

- Authors raise two numbers for each changed skill, and maintainers keep plugin and repository versions apart.
- The level is a judgement and will sometimes be wrong. A harmless new wording can shift the behaviour.
- Major versions are more frequent than with code.
- A new AI model can change how a plugin behaves. Its version does not show that, because the plugin is the same.

## When to differ

- **A repository with a single plugin.** The repository release may carry the version of the plugin. No exception is
  needed.
- **Plugins that are only used together.** Record `deviates` for R1 and R4, and give them one version. Consider making
  them one plugin.
- **A tool that needs a tag for each plugin.** Record `refined`, and add the tags to those of DEF-004.R8.

## Related

- [DEF-004](DEF-004-branches-and-releases.md): releases, changelog and tags
- [DEF-006](DEF-006-consent-and-autonomy.md): the effect of a skill
- [DEF-008](DEF-008-skill-structure.md): where the version of a skill stands
- [Semantic Versioning 2.0.0](https://semver.org/)
