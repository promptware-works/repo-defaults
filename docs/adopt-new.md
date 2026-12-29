# Start a new repository with the defaults

At the end, your repository names the rules it follows, has a place for decisions, and can be checked.

For a repository that already has content and habits, read [adopt-existing](adopt-existing.md) instead.

## 1. Choose the kind

Ask what would be missing if the repository disappeared.

| What would be missing | Kind | Collecting branch |
| --- | --- | --- |
| a program | `codeware` | `develop` |
| what a model does: skills, agents, prompts | `promptware` | `develop` |
| both, equally | `hybrid` | `develop` |
| something for people to read | `documentation` | `draft` |

If you hesitate, [DEF-002](../defaults/DEF-002-kinds-and-profiles.md) has the details. You can change the kind later.

## 2. Get the release

Put a copy next to your repository, not inside it:

```sh
git clone --depth 1 --branch v0.7.0 https://github.com/promptware-works/repo-defaults ../repo-defaults
```

If your organisation keeps its own copy, use that address here and in step 3.

## 3. Copy the base files

From the root of your new repository:

```sh
cp -R ../repo-defaults/templates/base/. .
```

Then edit them:

- **`repo-defaults.toml`**: set `kind`. Change `source` if you use your own copy. List the addresses that may appear
  in commits under `[commits]`.
- **`CONTRIBUTING.md`**: replace everything in `<angle brackets>`. Name at least one maintainer.
- **`CHANGELOG.md`**: leave it as it is until the first release.
- **`SECURITY.md`**: say how a problem is reported privately, and which releases are repaired.
- **`AGENTS.md`**: fill in the collecting branch and what an AI agent has to run before it hands over.

Add a `README.md` and a licence. The templates do not include them, because they depend on your project. In a
`documentation` repository, the README also says that a page without a mark is in force (DEF-012.R3).

Texts for issues and change requests are in `templates/host/`. The [templates guide](../templates/README.md) says where
your hosting service expects them.

## 4. For skills, agents and prompts

Skip this step for `codeware` and `documentation`.

```sh
cat ../repo-defaults/templates/promptware/gitignore >> .gitignore
cp -R ../repo-defaults/templates/promptware/skills .
```

Rename `skills/skill-name` to the name of your first skill, and fill in its `SKILL.md`. Then copy the texts it needs.
A skill that writes files needs these two:

```sh
mkdir -p skills/<your-skill>/references
cp ../repo-defaults/shared/consent.md ../repo-defaults/shared/outputs.md skills/<your-skill>/references/
```

A skill that uses a login also needs `secrets.md`. A skill that only answers needs neither consent nor outputs. In
`SKILL.md`, keep only the links to texts you copied. [meeting-summary](../examples/meeting-summary/SKILL.md) shows a
finished skill.

In a `hybrid` repository, say in the README which folders are the prompt part.

### If others install plugins from the repository

Set `traits = ["marketplace"]` in `repo-defaults.toml`, and list each plugin with its folder and the file that holds its
version:

```toml
[plugins.note-tools]
folder  = "plugins/note-tools"
version = "plugin.json"
```

Put everything a plugin needs into its folder, including a licence. Keep its tests outside.
[DEF-009](../defaults/DEF-009-plugin-versions.md), [DEF-010](../defaults/DEF-010-self-contained-packages.md) and
[DEF-011](../defaults/DEF-011-source-and-channels.md) say how versions rise, what belongs inside, and how a plugin is
offered and withdrawn.

## 5. Create the branches

```sh
git init -b main        # skip this if the repository exists
git add -A
git commit -m "chore: adopt repo-defaults v0.7.0"
git switch -c develop   # or draft, see step 1
```

After pushing both branches, open the settings of your hosting service:

- Keep `main` as the default branch, and allow changes to both branches only through change requests.
- Switch on the search for secrets and private reports of weaknesses, if the service offers them (DEF-013).

## 6. Run the check

```sh
python3 ../repo-defaults/checks/repo_defaults.py .
```

The report has up to six parts:

| Part | What to do |
| --- | --- |
| Failed | fix it, or record an exception |
| Passed | nothing; a note in brackets says which part of the rule was checked |
| Set aside by an exception | nothing, as long as the reason still holds |
| Not checked this time | read why; some rules need a change request |
| Skipped as test material | make sure it lists no real skill: a `SKILL.md` below a folder named `tests` or `fixtures` is not checked |
| For a person to judge | read through the list once, and again when you review changes |

### If Python is too old

The check needs Python 3.11 or newer. `python3 --version` shows what you have. The version that comes with an
operating system is often older. You do not have to replace it:

- **With [uv](https://docs.astral.sh/uv/)**, which fetches a suitable Python for this one command:

  ```sh
  uv run --no-project --python '>=3.11' python ../repo-defaults/checks/repo_defaults.py .
  ```

- **With a second Python** from [python.org](https://www.python.org/downloads/) or your package manager. Call it by its
  full name, such as `python3.13`.

## 7. Check every change

On GitHub, add `.github/workflows/repo-defaults.yml`:

```yaml
name: repo-defaults

on:
  pull_request:
  push:
    branches: [main, develop]   # or draft

permissions:
  contents: read

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@<commit>
        with:
          fetch-depth: 0        # the branch rules need the full history
      - uses: promptware-works/repo-defaults@<commit>   # v0.7.0
```

Replace each `<commit>` with the full commit number of the release you use. A tag can be moved to other code; a commit
cannot.

On other services, fetch the full history of your repository, clone the release as in step 2 and run the program from
step 6. For a change request, add its branches, and `--fork` if it comes from a fork:

```sh
python3 ../repo-defaults/checks/repo_defaults.py . --from <its branch> --into <target branch>
```

The check only reads. It never changes your files, and it cannot replace a review.

## 8. Make the first release

1. On the collecting branch, add a heading such as `## v0.1.0 (2026-01-31)` to `CHANGELOG.md`, with what users get.
2. Open a change request into `main`, and let a maintainer approve it.
3. Tag the result on `main` with `v0.1.0`.
4. Merge `main` back into the collecting branch.

From now on, every change to `main` is a release ([DEF-004](../defaults/DEF-004-branches-and-releases.md)).

## Moving to a later release

Nothing changes until you decide it. When you do:

1. Read the [changelog](../CHANGELOG.md) from your release to the new one. New defaults apply as soon as you update.
2. In one change request, update `version` in `repo-defaults.toml`, the commit of the action, and the texts copied from
   `shared/`.
3. Run the check with the new release, and fix or record what it finds.
