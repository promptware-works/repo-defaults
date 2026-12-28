# SPDX-License-Identifier: Apache-2.0
"""Every rule marked Checked has at least one example that passes and one that fails.

    python3 -m unittest discover tests

Each example starts from a small repository that follows every rule, and changes one thing.
"""

import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HOME / "checks"))
import repo_defaults as program  # noqa: E402

RECORD = f"""source  = "https://example.org/repo-defaults"
version = "{program.VERSION}"
kind    = "promptware"
commits = {{ addresses = ["*@example.org"] }}
"""
DECISION = "---\ntitle: Use blue\nstatus: Accepted\n---\n\n# Use blue\n"
SKILL = "skills/meeting-summary"
MAIN_FILE = f"{SKILL}/SKILL.md"
FLOW = ".github/workflows/check.yml"
COMMIT = "0123456789abcdef0123456789abcdef01234567"
WORKFLOW = f"""name: check
on: [push]
permissions:
  contents: read
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: example/checkout@{COMMIT}   # v1.0.0
      - uses: ./
"""
LOCK = """version: 'v0.0.3'
workflows:
  '.github/workflows/check.yml':
    - 'example/checkout@v1'
dependencies:
  'example/checkout@v1':
    ref: 'v1'
"""

# Keep the tests independent of the settings of whoever runs them.
GIT = {
    **os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull,
    "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.org",
    "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "test@example.org",
}


class Example:
    """A repository in a temporary folder that follows every default."""

    def __init__(self, root):
        self.root = Path(root).resolve()
        self.write("repo-defaults.toml", RECORD)
        self.write(".gitignore", "outputs/\n")
        self.write("CHANGELOG.md", "# Changelog\n\n## v1.0.0 (2026-01-05)\n\n- First release.\n")
        self.write("docs/adr/0001-blue.md", DECISION)
        self.write("SECURITY.md", "# Security\n\nWrite to the maintainer.\n")
        self.write("AGENTS.md", "# Instructions for AI agents\n\nRead CONTRIBUTING.md.\n")
        self.write(FLOW, WORKFLOW)
        shutil.copytree(HOME / "examples/meeting-summary", self.root / SKILL)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def change(self, name, old, new):
        text = (self.root / name).read_text(encoding="utf-8")
        assert old in text, f"{old!r} is not in {name}"
        self.write(name, text.replace(old, new, 1))

    def add(self, name, text):
        self.write(name, (self.root / name).read_text(encoding="utf-8") + text)

    def git(self, *arguments, **settings):
        env = {**GIT, **settings}
        subprocess.run(["git", "-C", str(self.root), *arguments], check=True, capture_output=True, env=env)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", "chore: example")

    def branches(self, collecting="develop", release="main"):
        """Release what is there on the release branch, then continue on the collecting branch."""
        self.git("init", "-q", "-b", release)
        self.commit()
        self.git("switch", "-q", "-c", collecting)

    def release(self, version="v1.1.0"):
        self.change("CHANGELOG.md", "# Changelog\n", f"# Changelog\n\n## {version}\n\n- News.\n")
        self.commit()


def nothing(example):
    return None


def edit(name, old, new):
    return lambda example: example.change(name, old, new)


def more(name, text):
    return lambda example: example.add(name, text)


def new(name, text):
    return lambda example: example.write(name, text)


def exception(text, name="DEF-004"):
    return more("repo-defaults.toml", f"\n[exceptions.{name}]\n{text}\n")


def request(source, target, fork=False, release=True, then=None):
    def prepare(example):
        example.branches()
        if source not in ("develop", "main"):
            example.git("switch", "-q", "-c", source)
        if release:
            example.release()
        if then:
            then(example)
        return program.Request(source, target, fork)

    return prepare


def on_master(*changes):
    """A repository that releases from master, and names it in the record."""
    def prepare(example):
        example.add("repo-defaults.toml", 'release_branch = "master"\n')
        example.branches(release="master")
        for change in changes:
            change(example)
        example.release()
        return program.Request("develop", "master")

    return prepare


def main_moves_on(example):
    example.git("switch", "-q", "main")
    example.commit()
    example.git("switch", "-q", "develop")


def main_flows_back(example):
    main_moves_on(example)
    example.git("merge", "-q", "--no-edit", "main")


def documents(collecting):
    def prepare(example):
        example.change("repo-defaults.toml", '"promptware"', '"documentation"')
        example.branches(collecting)

    return prepare


NOTES, LISTS = "plugins/note-tools", "plugins/list-tools"
TIDY = f"{NOTES}/skills/tidy-notes/SKILL.md"


def skill(name, version="1.0.0", effect="answer"):
    sections = "".join(f"\n## {title}\n\nText.\n" for title in program.SECTIONS)
    header = f'name: {name}\ndescription: An example.\nmetadata:\n  version: "{version}"\n  effect: {effect}'
    return f"---\n{header}\n---\n\n# Example\n{sections}"


def shop(example):
    """Turn the example into a repository with two plugins."""
    example.add("repo-defaults.toml", 'traits = ["marketplace"]\n')
    for folder in (NOTES, LISTS):
        name = folder.split("/")[1]
        example.add("repo-defaults.toml", f'\n[plugins.{name}]\nfolder = "{folder}"\nversion = "plugin.json"\n')
        example.write(f"{folder}/plugin.json", f'{{"name": "{name}", "version": "1.0.0"}}\n')
        example.write(f"{folder}/LICENSE", "Do what you like.\n")
    example.write(TIDY, skill("tidy-notes"))
    example.write(f"{NOTES}/skills/find-notes/SKILL.md", skill("find-notes"))
    example.write(f"{LISTS}/skills/sort-list/SKILL.md", skill("sort-list"))


def with_plugins(*changes):
    """Two plugins, changed before anything is released."""
    def prepare(example):
        for change in (shop, *changes):
            change(example)

    return prepare


def update(*changes, before=()):
    """Two released plugins, changed on the way to the next release."""
    def prepare(example):
        with_plugins(*before)(example)
        example.branches()
        for change in changes:
            change(example)
        example.release()
        return program.Request("develop", "main")

    return prepare


def plugin_version(new_version, old="1.0.0"):
    return edit(f"{NOTES}/plugin.json", f'"version": "{old}"', f'"version": "{new_version}"')


def tidy(version, effect="answer"):
    return new(TIDY, skill("tidy-notes", version, effect) + "\nNew.\n")


def without(name):
    return lambda example: shutil.rmtree(example.root / name)


def wiki(*changes):
    """A small documentation repository with a wiki."""
    def prepare(example):
        shutil.rmtree(example.root / "skills")
        example.change("repo-defaults.toml", '"promptware"', '"documentation"')
        example.add("repo-defaults.toml", 'traits = ["wiki"]\n\n[wiki]\nsources = "sources"\npages = "wiki"\n')
        example.write("sources/2027 report.md", "# Report\n")
        example.write("wiki/index.md", "# Index\n\n- [Garden](topics/garden.md)\n")
        example.write("wiki/topics/garden.md", "# Garden\n\nIt has two gates ([report](../../sources/2027%20report.md)).\n")
        for change in changes:
            change(example)

    return prepare


def jobs_with_permissions(second):
    """No permissions at the top level: the first job names its own, and the second one gets this text."""
    def prepare(example):
        example.change(FLOW, "permissions:\n  contents: read\n", "")
        example.change(FLOW, "    runs-on", "    permissions:\n      contents: read\n    runs-on")
        example.add(FLOW, f"  report:\n{second}    runs-on: ubuntu-latest\n")

    return prepare


def commit_as(author="", trailers="", subject="docs: add notes", **settings):
    """A commit on a work branch into develop, by another author, with trailers or with another first line."""
    def change(example):
        example.write("notes.md", "More notes.\n")
        example.git("add", "-A")
        message = subject + (f"\n\nBecause.\n\n{trailers}" if trailers else "")
        example.git("commit", "-q", "-m", message, *([f"--author={author}"] if author else []), **settings)

    return request("feat/add-notes", "develop", release=False, then=change)


def own_defaults(*rules):
    text = "---\nid: DEF-001\n---\n" + "".join(f"\n**{rule}. Name.** *Checked.* Text.\n" for rule in rules)
    return new("defaults/DEF-001-first.md", text)


# rule: (examples that pass, examples that fail)
EXAMPLES = {
    "DEF-001.R1": ([nothing], [
        lambda e: (e.root / "repo-defaults.toml").unlink(),
        new("repo-defaults.toml", ""),
        new("repo-defaults.toml", "kind = promptware"),
    ]),
    "DEF-001.R2": ([nothing, edit("repo-defaults.toml", "https://example.org/", "git@example.org:team/")], [
        edit("repo-defaults.toml", program.VERSION, "main"),
        edit("repo-defaults.toml", "source", "origin"),
        edit("repo-defaults.toml", "https://example.org/repo-defaults", "our copy"),
    ]),
    "DEF-001.R4": ([
        nothing,
        exception('state = "deferred"\nrules = ["R2"]\nreason = "Until May."'),
        exception(f'state = "deferred"\nreason = "Until May."\npaths = ["{SKILL}/"]', name="DEF-008"),
    ], [
        exception('state = "deferred"\nreason = "Later."\npaths = "skills"'),
        exception('state = "deferred"\nreason = "Later."\npaths = []'),
        exception('state = "deferred"\nreason = "Later."\npaths = ["skills/gone"]'),
        exception('state = "deferred"\nreason = "Later."\npaths = ["."]'),
        exception('state = "deferred"\nreason = "Later."\npaths = ["../elsewhere"]'),
        exception('state = "ignored"\nreason = "Because."'),
        exception('state = "deferred"'),
        exception('state = "deferred"\nreason = "Later."\nrules = ["R99"]'),
        exception('state = "deferred"\nreason = "Later."', name="DEF-999"),
        exception('state = "deferred"\nreason = "Later."\nrules = [["R1"]]'),
        lambda e: (exception('state = "deferred"\nreason = "Later."', name="DEF-001")(e),
                   exception('state = "deferred"', name="DEF-006")(e)) and None,
    ]),
    "DEF-001.R5": ([exception('state = "deviates"\nreason = "Own tool."\ndecision = "docs/adr/0001-blue.md"')], [
        exception('state = "deviates"\nreason = "Own tool."'),
        exception('state = "refined"\nreason = "More."\ndecision = "docs/adr/0002-none.md"'),
        exception('state = "refined"\nreason = "More."\ndecision = "../elsewhere.md"'),
    ]),
    "DEF-001.R8": ([nothing], [edit("repo-defaults.toml", program.VERSION, "v0.0.9")]),
    "DEF-001.R10": ([own_defaults("R1", "R2")], [
        own_defaults("R1", "R3"),
        own_defaults("R1", "R1"),
        new("defaults/DEF-002-other.md", "---\nid: DEF-001\n---\n"),
    ]),
    "DEF-002.R1": ([nothing, edit("repo-defaults.toml", '"promptware"', '"hybrid"')], [
        edit("repo-defaults.toml", '"promptware"', '"library"'),
        edit("repo-defaults.toml", '"promptware"', '["promptware", "codeware"]'),
    ]),
    "DEF-002.R4": ([more("repo-defaults.toml", 'traits = ["marketplace"]\n')], [
        more("repo-defaults.toml", 'traits = ["shop"]\n'),
        more("repo-defaults.toml", 'traits = "marketplace"\n'),
        lambda e: (e.change("repo-defaults.toml", '"promptware"', '"codeware"'),
                   e.add("repo-defaults.toml", 'traits = ["marketplace"]\n')) and None,
    ]),
    "DEF-002.R5": ([exception('state = "deferred"\nreason = "Later."', name="DEF-007")], [
        lambda e: (e.change("repo-defaults.toml", '"promptware"', '"codeware"'),
                   exception('state = "deferred"\nreason = "Later."', name="DEF-007")(e)) and None,
    ]),
    "DEF-003.R4": ([
        nothing,
        new("docs/adr/README.md", "# Index\n"),
        new("docs/adr/0002-red.md", "# Use red\n\n**Status**: Proposed\n"),
        new("docs/adr/0002-red.md", "# 2. Use red\n\nDate: 2026-01-05\n\n## Status\n\nAccepted\n\n## Context\n"),
        new("docs/adr/0002-red.md", "# 2. Use red\n\n## Status\n\nSuperseded by 0003\n"),
        new("docs/adr/0002-red.md", "---\nstatus: Superseded by 0003\n---\n"),
    ], [
        new("docs/adr/0002-red.md", "# Use red\n"),
        new("docs/adr/0002-red.md", "---\nstatus: Agreed\n---\n"),
        new("docs/adr/0002-red.md", "# Use red\n\n## Status\n\nProposed, Accepted or Superseded\n"),
        new("docs/adr/0002-red.md", "# Use red\n\n## Status\n\n## Context\n\nAccepted by all.\n"),
    ]),
    "DEF-003.R9": ([
        new("docs/adr/0002-red.md", "---\nstatus: Superseded\nsuperseded_by: 0003-green.md\n---\n"),
        new("docs/adr/0002-red.md", "---\nstatus: Superseded\n---\n\nWithdrawn in May.\n"),
        new("docs/adr/0002-red.md", "---\nstatus: Superseded by 0003\n---\n"),
    ], [new("docs/adr/0002-red.md", "---\nstatus: Superseded\nsuperseded_by:\n---\n\n# Use red\n")]),
    "DEF-004.R2": ([request("develop", "main"), request("hotfix/crash", "main"), on_master()], [
        request("new-export", "main"),
        request("develop", "main", fork=True),
        lambda e: (on_master()(e), program.Request("new-export", "master"))[1],
    ]),
    "DEF-004.R3": ([
        lambda e: e.branches(), documents("draft"), request("new-export", "develop", fork=True),
    ], [
        lambda e: e.branches("next"),
        documents("develop"),
        request("new-export", "draft"),
        request("new-export", "other", fork=True),
    ]),
    "DEF-004.R5": ([
        request("develop", "main"),
        request("develop", "main", release=False, then=lambda e: e.release("2026-12-27")),
    ], [
        request("develop", "main", release=False),
        request("develop", "main", release=False, then=more("CHANGELOG.md", "\n<!--\n## v2.0.0\n-->\n")),
        lambda e: (e.add("repo-defaults.toml", 'release_branch = "master"\n'), e.branches(release="master"),
                   program.Request("develop", "master"))[2],
    ]),
    "DEF-004.R9": ([request("develop", "main"), request("develop", "main", then=main_flows_back)], [
        request("develop", "main", then=main_moves_on),
    ]),
    "DEF-013.R3": ([
        nothing,
        lambda e: ((e.root / "SECURITY.md").unlink(), e.write(".github/SECURITY.md", "Write to us.\n")) and None,
    ], [lambda e: (e.root / "SECURITY.md").unlink(), new("SECURITY.md", "\n")]),
    "DEF-013.R4": ([
        nothing,
        edit(FLOW, "permissions:\n  contents: read\n", "permissions: {}  # a job may write\n"),
        edit(FLOW, "    runs-on", "    permissions:\n      contents: write\n    runs-on"),
        jobs_with_permissions("    permissions:\n      contents: read\n"),
    ], [
        jobs_with_permissions(""),
        jobs_with_permissions("    env:\n      permissions: none\n"),
        edit(FLOW, "permissions:\n  contents: read\n", ""),
        edit(FLOW, "contents: read", "contents: write"),
        edit(FLOW, "permissions:\n  contents: read\n", "permissions: write-all\n"),
        edit(FLOW, "    runs-on", "    permissions: write-all\n    runs-on"),
    ]),
    "DEF-013.R5": ([
        nothing,
        edit(FLOW, f"example/checkout@{COMMIT}", f"docker://example/tool@sha256:{COMMIT}{COMMIT[:24]}"),
        lambda e: (e.change(FLOW, COMMIT, "v1"), e.write(".github/workflows/actions.lock", LOCK)) and None,
    ], [
        edit(FLOW, COMMIT, "v1"),
        edit(FLOW, COMMIT, COMMIT[:12]),
        new("tools/setup/action.yml", "runs:\n  using: composite\n  steps:\n    - uses: 'example/setup@main'\n"),
        lambda e: (e.change(FLOW, COMMIT, "v2"), e.write(".github/workflows/actions.lock", LOCK)) and None,
        more(FLOW, "  other:\n    uses: example/tools/.github/workflows/build.yml@v1\n"),
    ]),
    "DEF-004.R10": ([
        request("feat/export-to-csv", "develop", release=False),
        request("release/v1.4.0", "develop", release=False),
        request("hotfix/crash", "main"),
        request("develop", "main"),
    ], [
        request("new-export", "develop", release=False),
        request("feature/export", "develop", release=False),
        request("feat/Export_CSV", "develop", release=False),
        request("docs/readme/intro", "develop", release=False),
    ]),
    "DEF-016.R1": ([
        commit_as(),
        commit_as(subject="feat(checks)!: read commit addresses"),
        commit_as(subject='Revert "docs: add notes"'),
        request("develop", "main", then=lambda e: (e.git("switch", "-q", "-c", "feat/side"), e.commit(),
                                                   e.git("switch", "-q", "develop"),
                                                   e.git("merge", "-q", "--no-ff", "--no-edit", "feat/side"))),
    ], [
        commit_as(subject="Add notes"),
        commit_as(subject="feature: add notes"),
        commit_as(subject="docs:add notes"),
        commit_as(subject="docs: add notes."),
        commit_as(subject="docs: " + "add more notes " * 5),
    ]),
    "DEF-016.R6": ([
        commit_as(),
        commit_as("Ada <Ada@Example.ORG>"),
        commit_as(trailers="Co-authored-by: Bo <bo@example.org>\nAssisted-by: Tool:model-1"),
        request("develop", "main"),
    ], [
        commit_as("Ada <ada@home.example>"),
        commit_as(trailers="Co-authored-by: Bo <bo@home.example>"),
        commit_as(GIT_COMMITTER_EMAIL="ada@home.example"),
        edit("repo-defaults.toml", '["*@example.org"]', "[]"),
        edit("repo-defaults.toml", '["*@example.org"]', '"*@example.org"'),
        edit("repo-defaults.toml", 'commits = { addresses = ["*@example.org"] }\n', ""),
    ]),
    "DEF-014.R1": ([nothing], [lambda e: (e.root / "AGENTS.md").unlink(), new("AGENTS.md", "")]),
    "DEF-015.R1": ([wiki()], [
        wiki(edit("repo-defaults.toml", '[wiki]\nsources = "sources"\npages = "wiki"\n', "")),
        wiki(edit("repo-defaults.toml", '"sources"', '"originals"')),
        wiki(edit("repo-defaults.toml", '"sources"', '"wiki/topics"')),
        wiki(edit("repo-defaults.toml", '"sources"', '".."')),
    ]),
    "DEF-015.R3": ([wiki()], [
        wiki(edit("wiki/topics/garden.md", " ([report](../../sources/2027%20report.md))", "")),
        wiki(edit("wiki/topics/garden.md", "2027%20report", "2026")),
    ]),
    "DEF-015.R6": ([wiki()], [
        wiki(new("wiki/house.md", "# House\n\n[Report](../sources/2027%20report.md)\n")),
        wiki(lambda e: (e.root / "wiki/index.md").unlink()),
    ]),
    "DEF-009.R2": ([
        update(plugin_version("1.1.0"), tidy("1.1.0")),
        update(plugin_version("2.0.0"), tidy("2.0.0", "act")),
        update(plugin_version("2.0.0"), tidy("0.5.0", "act"), before=[tidy("0.4.0")]),
    ], [
        update(plugin_version("2.0.0"), tidy("1.1.0", "write")),
        update(plugin_version("2.0.0"), tidy("0.4.1", "act"), before=[tidy("0.4.0")]),
    ]),
    "DEF-009.R4": ([
        update(),
        update(plugin_version("1.0.1"), tidy("1.0.1")),
        update(plugin_version("1.0.1"), new(f"{NOTES}/README.md", "# Notes\n")),
        lambda e: update(lambda x: (x.root / NOTES).rename(x.root / "plugins/notes") and None,
                         edit("repo-defaults.toml", NOTES, "plugins/notes"))(e),
    ], [
        update(new(f"{NOTES}/README.md", "# Notes\n")),
        update(plugin_version("0.9.0")),
        update(plugin_version("1.0.0-beta.1")),
        update(plugin_version("1.0.1"), tidy("1.0.0")),
        update(plugin_version("1.1.0"), tidy("new")),
    ]),
    "DEF-009.R5": ([
        update(plugin_version("1.1.0"), tidy("1.0.1")),
        update(plugin_version("2.0.0"), without(f"{NOTES}/skills/find-notes")),
        update(plugin_version("1.1.0"), new(f"{NOTES}/skills/join-notes/SKILL.md", skill("join-notes", "0.1.0"))),
        update(plugin_version("0.5.0", "0.4.0"), tidy("2.0.0"), before=[plugin_version("0.4.0")]),
        update(plugin_version("1.0.1"), tidy("1.0.0"), before=[tidy("0.9.0")]),
    ], [
        update(plugin_version("1.0.1"), tidy("1.1.0")),
        update(plugin_version("1.1.0"), tidy("2.0.0")),
        update(plugin_version("1.1.0"), tidy("0.5.0", "act"), before=[tidy("0.4.0")]),
        update(plugin_version("1.1.0"), without(f"{NOTES}/skills/find-notes")),
        update(plugin_version("1.0.1"), new(f"{NOTES}/skills/join-notes/SKILL.md", skill("join-notes"))),
    ]),
    "DEF-009.R8": ([
        with_plugins(),
        with_plugins(edit("repo-defaults.toml", "plugin.json", "plugin.toml"),
                     new(f"{NOTES}/plugin.toml", 'version = "1.0.0"\n')),
    ], [
        more("repo-defaults.toml", 'traits = ["marketplace"]\n'),
        with_plugins(edit("repo-defaults.toml", f'folder = "{NOTES}"\n', "")),
        with_plugins(edit("repo-defaults.toml", NOTES, "plugins/none")),
        with_plugins(edit("repo-defaults.toml", NOTES, "..")),
        with_plugins(edit("repo-defaults.toml", "plugin.json", "../list-tools/plugin.json")),
        with_plugins(plugin_version("first")),
        with_plugins(new(f"{NOTES}/plugin.json", "version 1.0.0\n")),
    ]),
    "DEF-010.R1": ([with_plugins()], [with_plugins(lambda e: (e.root / NOTES / "LICENSE").unlink())]),
    "DEF-010.R3": ([with_plugins(), with_plugins(new("tests/note-tools/README.md", "# Tests\n"))], [
        with_plugins(new(f"{NOTES}/tests/README.md", "# Tests\n")),
        with_plugins(new(f"{NOTES}/outputs/run.md", "# Run\n")),
        with_plugins(new(f"{NOTES}/README.md", "See [style](../../common/style.md).\n")),
    ]),
    "DEF-011.R3": ([with_plugins()], [with_plugins(plugin_version("1.1.0-beta.1"))]),
    "DEF-005.R6": ([
        nothing,
        more(MAIN_FILE, "\nSee https://example.org/home/page and /summary, or `docs/usr/guide.md`.\n"),
        new(f"{SKILL}/scripts/run.sh", "#!/usr/bin/env bash\necho hello\n"),
        more(MAIN_FILE, "\nThe settings are in `/etc/hosts`, `~/.profile` or C:\\Windows, and in /home/vscode/app.\n"),
        new(f"{SKILL}/scripts/show.py", "print('the command\'s:\\n  ')\n"),
    ], [
        more(MAIN_FILE, "\nRead /home/ada/notes.md first.\n"),
        more(MAIN_FILE, "\nWrite the result to `/tmp/notes.md`.\n"),
        new(f"{SKILL}/scripts/run.py", 'open("C:\\\\Users\\\\ada\\\\notes.txt")\n'),
    ]),
    "DEF-006.R1": ([
        nothing,
        edit(MAIN_FILE, "effect: write", 'effect: "act"  # sends mail'),
        new("agents/helper.md", "---\nname: helper\nmetadata:\n  effect: answer\n---\n"),
        new("commands/tidy.md", "# Tidy\n\n**Effect:** act\n\nDelete old notes.\n"),
        new("commands/README.md", "# Commands\n"),
        new(f"{SKILL}/agents/note.md", "Part of the skill.\n"),
        with_plugins(new(f"{NOTES}/commands/tidy.md", "---\neffect: act\n---\n"), new("agents/own.md", "Not shipped.\n")),
    ], [
        new("agents/helper.md", "---\nname: helper\n---\n"),
        new("commands/tidy.md", "# Tidy\n\n```\nEffect: act\n```\n"),
        new("commands/tidy.md", "---\neffect: careful\n---\n"),
        with_plugins(new(f"{NOTES}/commands/tidy.md", "Delete old notes.\n")),
        lambda e: (shutil.rmtree(e.root / "skills"), e.write("agents/helper.md", "Help.\n")) and None,
        edit(MAIN_FILE, "effect: write", "effect: careful"),
        edit(MAIN_FILE, "  effect: write\n", ""),
    ]),
    "DEF-006.R10": ([
        nothing,
        lambda e: (e.change(MAIN_FILE, "effect: write", "effect: answer"),
                   (e.root / SKILL / "references/consent.md").unlink()) and None,
    ], [
        lambda e: (e.root / SKILL / "references/consent.md").unlink(),
        edit(f"{SKILL}/references/consent.md", "Wait for a clear yes.", "Continue."),
    ]),
    "DEF-007.R7": ([nothing], [new(".gitignore", "build/\n# outputs/\n"), lambda e: (e.root / ".gitignore").unlink()]),
    "DEF-007.R9": ([nothing], [
        lambda e: (e.root / SKILL / "references/outputs.md").unlink(),
        more(f"{SKILL}/references/outputs.md", "\nOr anywhere else.\n"),
    ]),
    "DEF-008.R1": ([nothing, edit(MAIN_FILE, "description: Summarises", "description: >\n  Summarises")], [
        edit(MAIN_FILE, "name: meeting-summary", "name: summary"),
        edit(MAIN_FILE, "name: meeting-summary", "name: Meeting_Summary"),
        edit(MAIN_FILE, "description: ", "about: "),
        edit(MAIN_FILE, "description: ", "description: " + "long " * 250),
    ]),
    "DEF-008.R3": ([
        nothing,
        edit(MAIN_FILE, "metadata:\n", "version: 0.1.2\nmetadata:\n"),
        edit(MAIN_FILE, "Version: 0.1.2\n\n", ""),
        more(MAIN_FILE, "\n```\nVersion: 9.0.0\n```\n"),
    ], [
        edit(MAIN_FILE, '  version: "0.1.2"\n', ""),
        edit(MAIN_FILE, "metadata:\n  version: \"0.1.2\"\n  effect: write\n", "version: 0.1.2\neffect: write\n"),
        edit(MAIN_FILE, "Version: 0.1.2\n", "Version: 0.1.0\n"),
    ]),
    "DEF-008.R4": ([nothing, more(MAIN_FILE, "\n## Notes\n\nMore.\n")], [
        edit(MAIN_FILE, "## Limits", "## Boundaries"),
        edit(MAIN_FILE, "## Goal", "## Background\n\nLong ago.\n\n## Goal"),
        edit(MAIN_FILE, "## Limits", "```\n## Limits\n```"),
    ]),
    "DEF-008.R6": ([nothing], [
        edit(MAIN_FILE, "[consent](references/consent.md)", "the consent text"),
        lambda e: (e.root / SKILL / "references/consent.md").rename(e.root / SKILL / "consent.md") and None,
        new(f"{SKILL}/references/secrets.md", "# Secrets\n"),
    ]),
    "DEF-008.R7": ([more(MAIN_FILE, "More.\n" * 400)], [more(MAIN_FILE, "More.\n" * 500)]),
    "DEF-008.R8": ([
        more(MAIN_FILE, "\n[Site](https://example.org), [above](#goal), [text](references/outputs.md#outputs)\n"),
    ], [
        more(MAIN_FILE, "\n[Shared](../shared/style.md)\n"),
        more(MAIN_FILE, "\n[Style]: /shared/style.md\n"),
        more(f"{SKILL}/references/outputs.md", "\n[Up](../../other/SKILL.md)\n"),
    ]),
}


class Checks(unittest.TestCase):
    def report(self, prepare):
        with tempfile.TemporaryDirectory() as folder:
            example = Example(folder)
            prepared = prepare(example)
            return program.run(example.root, prepared if isinstance(prepared, program.Request) else None, self.defaults())

    @staticmethod
    def defaults():
        """The defaults as if all proposals were accepted, so that their checks are tested before that."""
        found = program.load_defaults(HOME / "defaults")
        for default in found:
            if default.header["status"] == "Proposed":
                default.header["status"] = "Accepted"
        return found

    def test_every_checked_rule_has_both_examples(self):
        checked = {r.id for d in program.load_defaults(HOME / "defaults") for r in d.rules if r.checked}
        self.assertEqual(checked, set(program.CHECKS))
        self.assertEqual(checked, set(EXAMPLES))
        for rule, (good, bad) in EXAMPLES.items():
            self.assertTrue(good and bad, rule)

    def test_examples(self):
        for rule, (good, bad) in EXAMPLES.items():
            for number, prepare in enumerate(good, 1):
                with self.subTest(rule=rule, passes=number):
                    report = self.report(prepare)
                    self.assertEqual([], [f for f in report.failed if f[0] == rule])
                    self.assertIn(rule, [r.id for r in report.passed])
            for number, prepare in enumerate(bad, 1):
                with self.subTest(rule=rule, fails=number):
                    self.assertIn(rule, [f[0] for f in self.report(prepare).failed])

    def test_a_good_repository_has_no_failures(self):
        self.assertEqual([], self.report(lambda e: e.branches()).failed)
        self.assertEqual([], self.report(request("develop", "main")).failed)

    def test_every_rule_appears_once_in_the_report(self):
        report = self.report(nothing)
        listed = [r.id for r in report.passed + report.judgement]
        listed += [r.id for r, _ in report.excepted + report.unchecked] + list({f[0] for f in report.failed})
        profiles = [d for d in program.load_defaults(HOME / "defaults") if d.header["profile"] in ("base", "promptware")]
        self.assertEqual(sorted(r.id for d in profiles for r in d.rules), sorted(listed))

    def test_an_exception_sets_a_rule_aside_and_is_reported(self):
        def prepare(example):
            example.write(".gitignore", "")
            exception('state = "deferred"\nrules = ["R7"]\nreason = "Until May."', name="DEF-007")(example)

        report = self.report(prepare)
        self.assertEqual(["DEF-007.R7"], [r.id for r, _ in report.excepted])
        self.assertNotIn("DEF-007.R7", [f[0] for f in report.failed])

    def test_an_exception_for_paths_leaves_everything_else_checked(self):
        bare = "---\nname: {0}\ndescription: Old.\n---\n"
        limited = 'state = "deferred"\nreason = "Later."\npaths = ["skills/old"]\n'

        def old_skill(example):
            example.write("skills/old/SKILL.md", bare.format("old"))
            exception(limited, "DEF-008")(example)
            exception(limited + 'rules = ["R1", "R2"]', "DEF-006")(example)

        def new_skill(example):
            old_skill(example)
            example.write("skills/old-two/SKILL.md", bare.format("old-two"))

        report = self.report(old_skill)
        self.assertEqual([], report.failed)
        self.assertLessEqual({"DEF-006.R1", "DEF-008.R3", "DEF-008.R4"}, {r.id for r, _ in report.excepted})
        self.assertIn("DEF-008.R1", [r.id for r in report.passed])
        self.assertIn("DEF-006.R2", [r.id for r in report.judgement])  # a person still judges the other skills
        failed = self.report(new_skill).failed
        self.assertEqual({"DEF-006.R1", "DEF-008.R3", "DEF-008.R4"}, {f[0] for f in failed})
        self.assertEqual({"skills/old-two/SKILL.md"}, {f[1] for f in failed})

    def test_an_exception_with_invalid_paths_sets_nothing_aside(self):
        for paths in ('"skills"', "[]", '["."]'):
            def prepare(example):
                example.change(MAIN_FILE, "  effect: write\n", "")
                exception(f'state = "deferred"\nreason = "Later."\npaths = {paths}', "DEF-006")(example)

            with self.subTest(paths=paths):
                self.assertIn("DEF-006.R1", [f[0] for f in self.report(prepare).failed])

    def test_refined_and_invalid_exceptions_do_not_set_rules_aside(self):
        for state in ("refined", "whatever"):
            def prepare(example):
                example.write(".gitignore", "")
                exception(f'state = "{state}"\nreason = "Why."\ndecision = "docs/adr/0001-blue.md"', "DEF-007")(example)

            with self.subTest(state=state):
                self.assertIn("DEF-007.R7", [f[0] for f in self.report(prepare).failed])

    def test_each_kind_gets_only_the_rules_of_its_profiles(self):
        def applied(prepare):
            report = self.report(prepare)
            return {r.id.split(".")[0] for r in report.passed + report.judgement}

        promptware = {"DEF-005", "DEF-006", "DEF-007", "DEF-008"}
        documentation, marketplace = {"DEF-012"}, {"DEF-009", "DEF-010", "DEF-011"}
        for_documents, for_skills, for_plugins = applied(documents("draft")), applied(nothing), applied(with_plugins())
        self.assertFalse(marketplace & (for_documents | for_skills))
        self.assertFalse({"DEF-015"} & (for_documents | for_skills | for_plugins))
        self.assertLessEqual({"DEF-013", "DEF-014", "DEF-015"} | documentation, applied(wiki()))
        self.assertLessEqual(promptware | marketplace, for_plugins)
        self.assertFalse(promptware & for_documents)
        self.assertLessEqual(documentation, for_documents)
        self.assertFalse(documentation & for_skills)
        self.assertLessEqual(promptware, for_skills)

    def test_a_good_repository_with_plugins_has_no_failures(self):
        good = update(plugin_version("1.1.0"), tidy("1.1.0"))
        for prepare in (with_plugins(), good):
            self.assertEqual([], self.report(prepare).failed)
        self.assertLessEqual({"DEF-009.R2", "DEF-009.R4", "DEF-009.R5"}, {r.id for r in self.report(good).passed})

    def test_the_first_list_of_plugins_has_nothing_to_compare_with(self):
        def prepare(example):
            example.branches()
            shop(example)
            example.release()
            return program.Request("develop", "main")

        report = self.report(prepare)
        self.assertEqual([], report.failed)
        self.assertLessEqual({"DEF-009.R2", "DEF-009.R4", "DEF-009.R5"}, {r.id for r, _ in report.unchecked})

    def test_before_the_first_release_main_is_free(self):
        def prepare(example):
            example.write("CHANGELOG.md", "# Changelog\n")
            example.branches()
            return program.Request("feat/first-draft", "main")

        report = self.report(prepare)
        self.assertEqual([], report.failed)
        self.assertIn("DEF-004.R2", [r.id for r, _ in report.unchecked])

    def test_an_incomplete_history_is_reported_and_not_passed(self):
        with tempfile.TemporaryDirectory() as folder:
            example = Example(Path(folder) / "full")
            example.branches()
            example.release()
            copy = Path(folder) / "shallow"
            subprocess.run(["git", "clone", "-q", "--depth", "1", f"file://{example.root}", str(copy)], check=True, env=GIT)
            report = program.run(copy, program.Request("develop", "main"))
        self.assertIn("DEF-004.R9", [r.id for r, _ in report.unchecked])

    def test_sample_skills_in_test_folders_are_skipped_and_listed(self):
        samples = [f"{SKILL}/tests/fixtures/greet/SKILL.md", "fixtures/greet/SKILL.md"]

        def prepare(example):
            for sample in samples:
                example.write(sample, "Read /home/ada/notes.md.\n")
            example.write(f"{SKILL}/tests/fixtures/greet/consent.md", "Anything goes.\n")

        report = self.report(prepare)
        self.assertEqual([], report.failed)
        self.assertEqual(sorted(samples), sorted(report.skipped))
        self.assertIn(samples[0], program.text_of(report))

    def test_a_skill_with_a_similar_folder_name_is_still_checked(self):
        report = self.report(new("skills/load-tests/SKILL.md", "Nothing.\n"))
        self.assertIn("DEF-008.R1", [f[0] for f in report.failed])
        self.assertEqual([], report.skipped)

    def test_nothing_to_check_is_not_a_pass(self):
        def prepare(example):
            for folder in ("skills", "docs", ".github"):
                shutil.rmtree(example.root / folder)

        report = self.report(prepare)
        self.assertEqual([], report.failed)
        unchecked = {r.id for r, _ in report.unchecked}
        self.assertLessEqual({"DEF-003.R4", "DEF-005.R6", "DEF-006.R1", "DEF-008.R4", "DEF-013.R4", "DEF-013.R5"}, unchecked)

    def test_an_undeclared_effect_leaves_the_shared_texts_unchecked(self):
        report = self.report(edit(MAIN_FILE, "  effect: write\n", ""))
        self.assertEqual(["DEF-006.R1"], [f[0] for f in report.failed])
        self.assertLessEqual({"DEF-006.R10", "DEF-007.R9"}, {r.id for r, _ in report.unchecked})

    def test_the_advice_in_when_to_differ_leaves_nothing_failing(self):
        differs = 'state = "deviates"\nreason = "Why."\ndecision = "docs/adr/0001-blue.md"\n'

        def foreign_skill(example):
            example.write("skills/other/SKILL.md", "---\nname: other\ndescription: Other.\n---\n")
            exception(differs, "DEF-008")(example)
            exception(differs + 'rules = ["R1", "R10"]', "DEF-006")(example)
            exception(differs + 'rules = ["R9"]', "DEF-007")(example)

        def sandbox(example):
            (example.root / SKILL / "references/consent.md").unlink()
            example.change(MAIN_FILE, "[consent](references/consent.md) and ", "")
            exception(differs + 'rules = ["R2", "R10"]', "DEF-006")(example)

        def results_elsewhere(example):
            (example.root / SKILL / "references/outputs.md").unlink()
            example.change(MAIN_FILE, " and [outputs](references/outputs.md)", "")
            exception(differs + 'rules = ["R1", "R3", "R4", "R9"]', "DEF-007")(example)

        for prepare in (foreign_skill, sandbox, results_elsewhere):
            with self.subTest(case=prepare.__name__):
                self.assertEqual([], self.report(prepare).failed)

    def test_master_without_a_name_in_the_record_is_not_checked_and_explained(self):
        def prepare(example):
            example.git("init", "-q", "-b", "master")
            example.commit()
            return program.Request("develop", "master")

        reasons = {r.id: reason for r, reason in self.report(prepare).unchecked}
        self.assertIn('release_branch = "master"', reasons["DEF-004.R5"])

    def test_a_named_release_branch_is_checked_like_main(self):
        report = self.report(on_master())
        self.assertEqual([], report.failed)
        self.assertLessEqual({"DEF-004.R2", "DEF-004.R5", "DEF-004.R9"}, {r.id for r in report.passed})
        broken = self.report(lambda e: (e.add("repo-defaults.toml", "release_branch = 1\n"), e.branches(),
                                        program.Request("develop", "main"))[2])
        reasons = {r.id: reason for r, reason in broken.unchecked}
        self.assertIn("must be the name of a branch", reasons["DEF-004.R5"])

    def test_settings_of_the_checked_repository_start_no_program(self):
        with tempfile.TemporaryDirectory() as folder:
            example = Example(Path(folder) / "repo")
            example.branches()
            trace = Path(folder) / "trace"
            example.write("hook.sh", f'#!/bin/sh\ntouch "{trace}"\n')
            (example.root / "hook.sh").chmod(0o755)
            example.write(".gitattributes", "*.md diff=hook\n")
            example.commit()
            example.git("update-ref", "refs/heads/main", "HEAD")
            example.git("config", "core.fsmonitor", str(example.root / "hook.sh"))
            example.git("config", "diff.hook.textconv", str(example.root / "hook.sh"))
            program.run(example.root, program.Request("develop", "main"))
            self.assertFalse(trace.exists())

    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            example = Example(folder)
            self.assertEqual(0, program.main([str(example.root)]))
            example.write(".gitignore", "")
            self.assertEqual(1, program.main([str(example.root)]))
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as stopped:
                program.main([str(example.root), "--from", "develop"])
            self.assertEqual(2, stopped.exception.code)

    def test_the_base_template_and_this_repository_follow_the_rules(self):
        with tempfile.TemporaryDirectory() as folder:
            shutil.copytree(HOME / "templates/base", folder, dirs_exist_ok=True)
            self.assertEqual([], program.run(folder, defaults=self.defaults()).failed)
        failed = program.run(HOME, defaults=self.defaults()).failed
        self.assertEqual([], [f for f in failed if f[0] != "DEF-004.R3"])


if __name__ == "__main__":
    unittest.main()
