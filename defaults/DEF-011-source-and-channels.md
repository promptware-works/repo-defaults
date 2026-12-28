---
id: DEF-011
title: Source and channels
status: Accepted
profile: marketplace
created: 2026-12-27
accepted: 2026-12-27
supersedes:
superseded_by:
---

# DEF-011: Source and channels

## In short

The repository in which a plugin is developed and released is its source. Every listing follows it and offers released
versions only. A plugin that is withdrawn says so in a last version, because an update is often all that reaches its
users.

*Plugin* is used as in [DEF-009](DEF-009-plugin-versions.md). A *listing* is any place that offers a plugin for
installation.

## Problem

A plugin is listed in three places. One has version 1.2.0, one has 1.4.1, and the third has 1.4.1 with a paragraph that
somebody added. A user reports a mistake, and nobody can say in which text it is.

Later the plugin turns out to be unsafe, and its author deletes it. Nobody can install it any more. Those who already
have it keep using it, and never hear why it disappeared.

## Rules

**R1. The repository is the source.** *Judgement.* A plugin is developed, corrected and released in one repository.
Corrections go there first and reach the listings with the next release.

**R2. Listings follow releases.** *Judgement.* A listing points to a release or, if it has to, holds an unchanged copy
of one. It may lag behind, as long as it shows the version it really holds.

**R3. Released versions only.** *Checked.* No plugin is offered from the collecting branch or a work branch, and its
version has no addition such as `-beta.1`. Whoever wants to try something earlier installs it from the repository, at a
named commit, and is told that it is not released.

**R4. Every copy names its origin.** *Judgement.* It gives the address of the source and the version of the plugin.

**R5. Packaging may change, content may not.** *Judgement.*

| A listing may change | It leaves alone |
| --- | --- |
| the display text, the category, the picture | the skills with their references and scripts |
| files that one tool needs, such as its description file | the version, the effect and the declared needs |
| | the licence and the names of the authors |

Whoever needs other content gives the plugin another name, and says what it is based on.

**R6. The user decides about major versions.** *Judgement.* The description of a plugin recommends not to install them
automatically, as far as the tool offers that choice.

**R7. A faulty version is replaced.** *Judgement.* A corrected version follows. The changelog names the faulty one, and
says what it can cause.

**R8. A dangerous plugin is taken down first.** *Judgement.* The maintainer removes it at once from every listing under
their control, even before the cause is clear. A corrected version or a last one (R9) follows.

**R9. A withdrawn plugin says so.** *Judgement.* Its last version is a major one. Its skills no longer do their work.
They only say that the plugin is withdrawn, why, and what can be used instead. This version stays listed long enough for
users to update, for example three months, because some tools no longer load a plugin that is not listed. Then it is
taken off. After R8, only this version is listed again.

**R10. The notice stands where people look.** *Judgement.* A withdrawal is announced in the README, the changelog and,
if possible, the listing. If security is concerned, the notice says what users should do now. It also says whom it
cannot reach, such as those who never update.

**R11. Names are not used again.** *Judgement.* No other plugin gets the name of a withdrawn one. The tags stay
(DEF-004.R8).

## Why

**One source.** Equal copies in several places were considered. They work until two people correct the same mistake in
different ways.

**One channel.** A separate channel for early versions brings feedback. It also needs its own listing and versions, and
some users end up in it without knowing. A version below `1.0.0` already says that a plugin is young.

**A last version instead of silence.** Deleting a plugin stops new installations and nothing else. An update is the one
message that most users receive.

**No old names.** A new plugin under an old name could reach people who never chose it.

## Cost

- An urgent correction takes the way through the source and a release.
- Each listing has to be looked after at each release. Listings by others are beyond the maintainer's control.
- Mistakes that show only among many users are found after the release.
- The last version is work for something that its author wants to be rid of, and it stays visible for a while.

## When to differ

- **A plugin with many users needs a real preview.** Record `deviates` for R3. Use a second listing that is clearly
  named as a preview, with versions such as `1.4.0-beta.1`.
- **An organisation checks plugins before it lists them.** No exception is needed: its listing lags behind (R2).

There is no good reason to differ from R8.

## Related

- [DEF-004](DEF-004-branches-and-releases.md): releases and tags
- [DEF-009](DEF-009-plugin-versions.md): versions and the changelog
- [DEF-010](DEF-010-self-contained-packages.md): what a package contains

## Amendments

- 2026-12-27: R9 keeps the last version listed for a while.
