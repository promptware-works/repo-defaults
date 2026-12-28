# Add the defaults to an existing repository

You do not have to meet every rule on the first day. Adopt now, write down honestly what is still open, and close the
gaps one at a time. Most of the first round is deciding, not typing.

## 1. Look before you change anything

Choose your kind with the table in [adopt-new](adopt-new.md#1-choose-the-kind). Then answer these questions about how
the repository works today. Each "no" is something to fix, to postpone or to record.

| Question | Default |
| --- | --- |
| Is the default branch called `main`, and does it hold only released content? | DEF-004.R1 |
| Is there one branch where work collects, called `develop` or `draft`? | DEF-004.R3 |
| Does each release have an entry in `CHANGELOG.md` and a tag? | DEF-004.R5, R8 |
| Are lasting decisions written down in one folder? | DEF-003.R3, R4 |
| Can a newcomer see who accepts decisions? | DEF-003.R5 |
| Can someone report a weakness privately? | DEF-013.R3 |
| Does your automation start with permission to read only, and is foreign code pinned? | DEF-013.R4, R5 |
| Do AI agents find instructions, and does a person answer for their work? | DEF-014 |
| Do your skills ask before they write or act? | DEF-006 |

If most answers are "no", and you like it that way, these defaults may not suit the repository. You can still take
single ideas from them, without adopting anything.

## 2. Add the record

Work on a new branch. Get the release as described in [adopt-new](adopt-new.md#2-get-the-release), then copy one file:

```sh
cp ../repo-defaults/templates/base/repo-defaults.toml .
```

If you have no `SECURITY.md` or `AGENTS.md`, copy them from the same folder and fill them in.

Set `kind`. If your decision records are somewhere else, set `adr_dir` to that folder. Under `[commits]`, list the
addresses that may appear in new commits. Leave the exceptions empty for now.

For skills, also add the line `outputs/` to `.gitignore`.

Do not copy the whole base template. It would replace files you already have, such as `CONTRIBUTING.md`.

## 3. Run the check

```sh
python3 ../repo-defaults/checks/repo_defaults.py .
```

It needs Python 3.11 or newer; [adopt-new](adopt-new.md#if-python-is-too-old) says what to do if yours is older. The
check only reads. A long list under *Failed* is normal at this point.

## 4. Decide about each finding

Take the list from top to bottom, and ask in this order:

1. **Can it be fixed in a few minutes?** Fix it now.
2. **Is it right, but too much for today?** Record `deferred`, and say what ends the delay.
3. **Do you do it differently, for a good reason?** Record `deviates`, and write a short decision record.
4. **Does the situation not occur here?** Record `not-applicable`.

```toml
[exceptions.DEF-008]
state  = "deferred"
rules  = ["R4", "R6"]
paths  = ["skills/book-room", "skills/find-room"]
reason = "Older skills. Each one is rearranged when it is next edited."

[exceptions.DEF-004]
state    = "deviates"
rules    = ["R2", "R3", "R9"]
reason   = "Every change is released at once, so we work from main."
decision = "docs/adr/0009-work-from-main.md"
```

Name the rules whenever you can. Without `rules`, the exception sets aside the whole default, including the parts you
already follow.

For existing skills, also name `paths`. The exception then ends with them, and every new skill is checked from the
start. Name each skill, not the folder above them. This command prints the list:

```sh
git ls-files '*SKILL.md' | sed 's|\(.*\)/SKILL.md|  "\1",|'
```

For the decision record, use [the template](../templates/base/docs/adr/TEMPLATE.md) or your own format. Your older
records can stay as they are, if each shows one of the statuses `Proposed`, `Accepted` or `Superseded`.

Then read the list *For a person to judge*. No program can tell you whether you follow those rules. If you do not,
record that in the same way.

For each skill, choose its effect from what it can do at most: `answer` if it only reads and replies, `write` if it
creates or changes files in the workspace, `act` if it changes anything elsewhere, sends workspace content out, or does
something that cannot be undone. If you hesitate between two, take the higher one
([DEF-006](../defaults/DEF-006-consent-and-autonomy.md)).

### Common cases

| Situation | What usually works |
| --- | --- |
| The default branch is `master` | rename it, if few links depend on it; otherwise `deviates` for DEF-004.R1, and a person checks R2, R5 and R9 |
| Everyone works from `main` | `deviates` for DEF-004.R2, R3 and R9; add R5 if not every change gets a version of its own |
| No changelog yet | start one with the next release; the past does not have to be rebuilt |
| Decision records use other statuses | `deviates` for DEF-003.R4, with a table that maps your terms to the three |
| Many skills in different forms | fix consent first (DEF-006), and defer the structure (DEF-008) for the `paths` of these skills |
| Your organisation has one security policy for all repositories | write one sentence in `SECURITY.md` that points there; the check does not go online |
| Your own tools read `version` at the top of the skill header | keep it there, and add it under `metadata` as well |
| Results of skill runs are already in Git | ignore `outputs/` from now on, and decide separately about the old ones |

## 5. Propose it

Run the check again until nothing fails. Try the branch rules too, before anyone opens a change request:

```sh
python3 ../repo-defaults/checks/repo_defaults.py . --from <your branch> --into develop   # or draft
```

Then open one change request with the record, the quick fixes and the decision
records. Its description says which exceptions you chose and why. A maintainer accepts it.

If `CONTRIBUTING.md` exists, add two sentences: that the repository follows `repo-defaults`, and that the exceptions are
in `repo-defaults.toml`. Otherwise, copy the one from the base template.

Add the automatic check [as in adopt-new](adopt-new.md#7-check-every-change) once the check passes, not before. A check
that always fails is soon ignored.

## 6. Close the gaps

Go through the `deferred` entries from time to time, for example at each release. Remove an entry when the rule is met.
If one has been waiting for a year, it may be a `deviates` that nobody has admitted yet.

## If an AI agent helps

An agent can do most of the reading: answer the questions in step 1, run the check and draft the record. Three things
stay with you:

- The choice between `deferred` and `deviates`. The agent does not know your intentions.
- The reasons. A made-up reason is worse than none, so ask the agent to leave a gap where it does not know.
- The acceptance (DEF-003.R6).
