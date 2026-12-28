#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Check a repository against the defaults it has adopted.

    python3 checks/repo_defaults.py [FOLDER]
    python3 checks/repo_defaults.py [FOLDER] --from BRANCH --into BRANCH [--fork] [--head COMMIT]

The program only reads. It uses the Python standard library, and the git command to list files and read branches.
The rules come from the files in defaults/, so this program holds no list of its own.

Exit code: 0 if no check failed, 1 if one did, 2 if the program could not run.
"""

import sys

if sys.version_info < (3, 11):
    print("repo-defaults needs Python 3.11 or newer. This is Python %d.%d." % sys.version_info[:2], file=sys.stderr)
    sys.exit(2)

import argparse
import fnmatch
import json
import re
import subprocess
import tomllib
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path
from urllib.parse import unquote

VERSION = "v0.5.0"
HOME = Path(__file__).resolve().parent.parent
RECORD = "repo-defaults.toml"

KINDS = {
    "codeware": ["base"],
    "promptware": ["base", "promptware"],
    "hybrid": ["base", "promptware"],
    "documentation": ["base", "documentation"],
}
TRAITS = {"marketplace": {"promptware", "hybrid"}, "wiki": {"documentation"}}
STATES = ("not-applicable", "deferred", "refined", "deviates")
STATUSES = ("Proposed", "Accepted", "Superseded")
EFFECTS = ("answer", "write", "act")
# A checked folder may bring its own git settings. This one could start a program, so it is switched off.
GIT_SAFE = ("-c", "core.fsmonitor=false", "--no-optional-locks")
TEST_FOLDERS = {"tests", "fixtures"}
PROMPT_FOLDERS = ("agents", "commands")
SEMVER = re.compile(r"(\d+)\.(\d+)\.(\d+)(-[0-9A-Za-z.-]+)?(\+[0-9A-Za-z.-]+)?")
LEVELS = ("no", "patch", "minor", "major")
SECTIONS = ["Goal", "Input", "Steps", "Result", "Limits"]
# The types of Conventional Commits, for commit messages (DEF-016.R1) and branch names (DEF-004.R10).
TYPES = ("feat", "fix", "docs", "refactor", "perf", "test", "build", "ci", "style", "chore", "revert")
SUBJECT = re.compile(rf"(?:{'|'.join(TYPES)})(?:\([\w./-]+\))?!?: \S.*")
BRANCH = re.compile(rf"(?:{'|'.join(TYPES + ('hotfix', 'release'))})/[a-z0-9]+(?:[.-][a-z0-9]+)*")
# Messages that Git writes itself, and that are left as they are.
WRITTEN_BY_GIT = re.compile(r'Merge |Revert "|(?:fixup|squash|amend)! ')


class NotChecked(Exception):
    """The check could not be made this time. The message says why."""


# ---------------------------------------------------------------- reading files


def read(path):
    return path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")


def split_header(text):
    """Return the lines between the two --- markers, and the text after them."""
    lines = text.split("\n")
    if lines[0].strip() != "---":
        return [], text
    for number, line in enumerate(lines[1:], 1):
        if line.strip() == "---":
            return lines[1:number], "\n".join(lines[number + 1 :])
    return [], text


def plain(value):
    value = value.strip()
    if value[:1] in ("'", '"'):
        end = value.find(value[0], 1)
        return value[1:end] if end > 0 else value
    return re.split(r"\s+#", value)[0].strip() if not value.startswith("#") else ""


def parse_header(lines):
    """Read the small part of YAML that these headers use: text, and one level of nesting."""
    result, key, nested = {}, None, False
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indented = line[0] in " \t"
        match = re.match(r"\s*([\w.-]+):(?:\s+(.*))?$", line)
        if not indented and match:
            key, value = match.group(1), (match.group(2) or "").strip()
            nested = value == ""
            result[key] = "" if value in ("|", ">", "|-", ">-", "|+", ">+") else plain(value)
        elif indented and nested and match:
            if not isinstance(result[key], dict):
                result[key] = {}
            result[key][match.group(1)] = plain(match.group(2) or "")
        elif indented and key and isinstance(result[key], str):
            result[key] = (result[key] + " " + line.strip()).strip()
    return result


def one_status(text):
    """Reduce "Superseded by 0003" or "Accepted (2026-01-05)" to the status, but not a list of choices."""
    found = [status for status in STATUSES if re.search(rf"\b{status}\b", text)]
    return found[0] if len(found) == 1 and text.lstrip("* _`").startswith(found[0]) else text.strip()


def without_code(text):
    """Blank out fenced code, and keep the line numbers."""
    kept, fence = [], None
    for line in text.split("\n"):
        mark = re.match(r"\s*(`{3,}|~{3,})", line)
        if fence:
            if mark and mark.group(1).startswith(fence):
                fence = None
            kept.append("")
        elif mark:
            fence = mark.group(1)
            kept.append("")
        else:
            kept.append(line)
    return "\n".join(kept)


def links(text):
    """Yield (line number, target) for each Markdown link to a file."""
    for number, line in enumerate(without_code(text).split("\n"), 1):
        line = re.sub(r"`[^`]*`", "", line)
        targets = re.findall(r"\]\(\s*<?([^)\s>]+)", line) + re.findall(r"^\s*\[[^\]]+\]:\s*<?([^\s>]+)", line)
        for target in targets:
            if not re.match(r"[A-Za-z][\w+.-]+:|//|#", target):
                yield number, target.split("#")[0].split("?")[0]


# ---------------------------------------------------------------- versions


def version_in(name, text):
    """Return the version in a JSON or TOML file, or None if there is none of the form 1.2.3."""
    try:
        data = tomllib.loads(text) if name.endswith(".toml") else json.loads(text)
    except ValueError:
        return None
    value = data.get("version") if isinstance(data, dict) else None
    return value if isinstance(value, str) and SEMVER.fullmatch(value) else None


def order(version):
    """A key for comparing versions. An addition such as -beta comes before the version without it."""
    major, minor, patch, addition, _ = SEMVER.fullmatch(version).groups()
    return int(major), int(minor), int(patch), addition is None


def steps(old, new):
    """Return the lowest and the highest level that this rise can stand for, as numbers for LEVELS.

    They differ before 1.0.0, where the middle number rises for minor and for major changes.
    """
    before, after = order(old), order(new)
    young = before[0] == 0
    if after <= before:
        return 0, 0
    if after[0] > before[0]:
        return (1 if young else 3), 3
    if after[1] > before[1]:
        return 2, (3 if young else 2)
    return 1, 1


# ---------------------------------------------------------------- the defaults


@dataclass
class Rule:
    id: str
    name: str
    checked: bool
    withdrawn: bool


@dataclass
class Default:
    id: str
    file: Path
    header: dict
    rules: list


def load_defaults(folder):
    found = []
    for path in sorted(folder.glob("DEF-[0-9]*.md")):
        header, body = split_header(read(path))
        header = parse_header(header)
        rules = [
            Rule(f"{header.get('id')}.R{number}", name.strip(), mark == "Checked", "withdrawn" in name.lower() + rest.lower())
            for number, name, mark, rest in re.findall(
                r"^\*\*R(\d+)\. (.+?)\.?\*\* \*(Checked|Judgement)\.\*(.{0,20})", without_code(body), re.M
            )
        ]
        found.append(Default(header.get("id", ""), path, header, rules))
    return found


# ---------------------------------------------------------------- the repository


@dataclass
class Request:
    """A change request: which branch goes into which."""

    source: str
    target: str
    fork: bool = False
    head: str = "HEAD"


@dataclass
class Skill:
    folder: Path
    header: dict
    body: str
    text: str

    @property
    def metadata(self):
        value = self.header.get("metadata")
        return value if isinstance(value, dict) else {}

    @property
    def effect(self):
        return self.metadata.get("effect", "")


@dataclass
class Plugin:
    name: str
    folder: str  # both paths are relative to the repository
    file: str
    version: str


@dataclass
class Repo:
    root: Path
    request: Request = None
    record: dict = field(default_factory=dict)
    defaults: list = field(default_factory=list)

    def git(self, *arguments):
        """Run a reading git command. Return its output, or None if it failed."""
        try:
            done = subprocess.run(["git", *GIT_SAFE, "-C", str(self.root), *arguments], capture_output=True, text=True)
        except FileNotFoundError:
            return None
        return done.stdout.strip() if done.returncode == 0 else None

    def show(self, path):
        try:
            return path.relative_to(self.root).as_posix()
        except ValueError:
            return str(path)

    @cached_property
    def files(self):
        top = self.git("rev-parse", "--show-toplevel")
        listed = None
        if top and Path(top).resolve() == self.root:
            listed = self.git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
        if listed is not None:
            paths = [self.root / name for name in listed.split("\0") if name]
        else:
            paths = [p for p in self.root.rglob("*") if ".git" not in p.relative_to(self.root).parts]
        return sorted({p for p in paths if p.is_file()})

    @cached_property
    def samples(self):
        """SKILL.md files that are test material. The report lists them; no check reads them."""
        named = [p for p in self.files if p.name == "SKILL.md"]
        return [p for p in named if TEST_FOLDERS & set(p.relative_to(self.root).parts[:-1])]

    @cached_property
    def skills(self):
        found = []
        for path in self.files:
            if path.name == "SKILL.md" and path not in self.samples:
                text = read(path)
                header, body = split_header(text)
                found.append(Skill(path.parent, parse_header(header), body, text))
        if not found:
            raise NotChecked("found no SKILL.md to check")
        return found

    @cached_property
    def below(self):
        """The files below each folder. Looking them up is much faster than comparing every file with every folder."""
        found = {}
        for path in self.files:
            for folder in path.relative_to(self.root).parents:
                found.setdefault(self.root / folder, []).append(path)
        return found

    def files_of(self, skill):
        samples = {p.parent for p in self.samples}
        return [p for p in self.below.get(skill.folder, []) if not samples & set(p.parents)]

    @cached_property
    def prompts(self):
        """Agents and commands: Markdown files below folders of that name, in each plugin or at the root."""
        places = [self.root]
        if "marketplace" in self.profiles:
            places = [(self.root / plugin.folder).resolve() for plugin in self.plugins]
        skills = {p.parent for p in self.files if p.name == "SKILL.md"}
        found = set()
        for place in places:
            for name in PROMPT_FOLDERS:
                for path in self.below.get(place / name, []):
                    inner = path.relative_to(place).parts[:-1]
                    if path.suffix == ".md" and path.name != "README.md" and not TEST_FOLDERS & set(inner):
                        if not skills & set(path.parents):
                            found.add(path)
        return sorted(found)

    @cached_property
    def plugins(self):
        if list(plugins_listed(self)):
            raise NotChecked("the record does not list the plugins correctly (DEF-009.R8)")
        found = []
        for name, entry in self.record["plugins"].items():
            file = self.root / entry["folder"] / entry["version"]
            found.append(Plugin(name, entry["folder"], self.show(file), version_in(file.name, read(file))))
        return found

    @cached_property
    def wiki(self):
        """The folder of the sources, and the pages in the folder of the pages."""
        if list(wiki_folders(self)):
            raise NotChecked("the record does not name the two folders correctly (DEF-015.R1)")
        sources, folder = ((self.root / self.record["wiki"][key]).resolve() for key in ("sources", "pages"))
        pages = [p for p in self.files if p.is_relative_to(folder) and p.suffix == ".md" and p != folder / "index.md"]
        if not pages:
            raise NotChecked("found no pages yet")
        return sources, folder, pages

    @cached_property
    def workflows(self):
        folder = self.root / ".github" / "workflows"
        found = [p for p in self.files if p.parent == folder and p.suffix in (".yml", ".yaml")]
        if not found:
            raise NotChecked("found no GitHub workflows; a person must check automation on other services")
        return found

    @property
    def kind(self):
        return self.record.get("kind")

    @property
    def release(self):
        """The release branch: main, unless the record names another one, such as master (DEF-004.R1)."""
        value = self.record.get("release_branch", "main")
        return value.strip() if isinstance(value, str) and value.strip() else None

    @property
    def collecting(self):
        return "draft" if self.kind == "documentation" else "develop"

    @property
    def profiles(self):
        kind = self.kind if isinstance(self.kind, str) else ""
        traits = self.record.get("traits", [])
        return KINDS.get(kind, ["base"]) + [t for t in TRAITS if isinstance(traits, list) and t in traits]

    @cached_property
    def decisions(self):
        """Numbered records in adr_dir, each with its header fields and its text."""
        folder = self.root / str(self.record.get("adr_dir", "docs/adr"))
        found = []
        for path in self.files:
            if path.parent == folder and path.suffix == ".md" and re.search(r"\d", path.stem):
                text = read(path)
                header, body = split_header(text)
                fields = parse_header(header)
                if isinstance(fields.get("status"), str):
                    if fields["status"].startswith("Superseded by "):
                        fields.setdefault("superseded_by", "")
                        fields["superseded_by"] = fields["superseded_by"] or fields["status"].removeprefix("Superseded by ")
                    fields["status"] = one_status(fields["status"])
                if "status" not in fields:
                    top = re.split(r"^## ", body, maxsplit=1, flags=re.M)[0]
                    line = re.search(r"^[-*\s]*status\**\s*:\**\s*(.+)$", top, re.M | re.I)
                    line = line or re.search(r"^## (?:\d+\. )?Status\s*\n+([^#\n].*)$", without_code(body), re.M | re.I)
                    fields["status"] = one_status(line.group(1)) if line else ""
                found.append((path, fields, body))
        if not found:
            raise NotChecked(f"found no numbered records in {self.show(folder)}; check adr_dir if you have some")
        return found

    # Branches and releases

    def blob(self, commit, path):
        """Return a file as it is in a commit."""
        return self.git("cat-file", "blob", f"{commit}:./{path}")

    def branch(self, name):
        for ref in (f"refs/remotes/origin/{name}", f"refs/heads/{name}"):
            if self.git("rev-parse", "--verify", "--quiet", ref + "^{commit}"):
                return ref
        return None

    @cached_property
    def shallow(self):
        return self.git("rev-parse", "--is-shallow-repository") != "false"

    @staticmethod
    def versions(text):
        pattern = r"^## \[?(v?\d+\.\d+\.\d+[\w.+-]*|\d{4}-\d{2}-\d{2}[\w.-]*)"
        text = re.sub(r"<!--.*?-->", "", text or "", flags=re.S)
        return set(re.findall(pattern, without_code(text), re.M))

    def release_request(self):
        """Return the versions before and after a request into the release branch, or explain why there is nothing
        to check."""
        if not self.request:
            raise NotChecked("needs a change request (--from and --into)")
        release = self.release
        if release is None:
            raise NotChecked(f"release_branch in {RECORD} must be the name of a branch, such as master")
        if self.request.target != release and not self.branch(release):
            if "release_branch" not in self.record and self.branch("master"):
                hint = f'If master holds the releases, set release_branch = "master" in {RECORD}'
                raise NotChecked(f"there is master but no main. {hint}")
            raise NotChecked(f"there is no branch {release}. Name your release branch as release_branch in {RECORD}")
        if self.request.target != release:
            raise NotChecked(f"applies only to a change request into {release}")
        path = self.root / "CHANGELOG.md"
        after = self.versions(read(path)) if path.is_file() else set()
        base = self.branch(release)
        if not base:
            raise NotChecked(f"{release} is not available here; fetch the full history")
        before = self.versions(self.blob(base, "CHANGELOG.md"))
        if not before and not after and not self.git("tag", "--list"):
            raise NotChecked("starts to apply with the first release (DEF-004.R1)")
        return base, before, after

    def tree(self, commit, folder):
        """Return the identifier of a folder in a commit. It is the same as long as no file in the folder differs."""
        return self.git("rev-parse", "--verify", "--quiet", f"{commit}:./" + ("" if folder == "." else folder))

    def skills_in(self, commit, folder):
        """Return the version and the effect of each skill below a folder in a commit."""
        listed = self.git("--literal-pathspecs", "ls-tree", "-r", "-z", "--name-only", commit, "--", folder) or ""
        found = {}
        for name in filter(None, listed.split("\0")):
            path = Path(name)
            if path.name == "SKILL.md" and not TEST_FOLDERS & set(path.parts):
                skill = Skill(path.parent, parse_header(split_header(self.blob(commit, name) or "")[0]), "", "")
                found[path.parent.relative_to(folder).as_posix()] = (
                    path.parent.as_posix(), skill.metadata.get("version", ""), skill.effect,
                )
        return found

    @cached_property
    def updates(self):
        """The plugins that a change request into the release branch changes: the plugin, its old version, its old and new skills."""
        base, _, _ = self.release_request()
        head = self.request.head
        if self.git("rev-parse", "--verify", "--quiet", head + "^{commit}") is None:
            raise NotChecked("the history is not complete here; fetch all of it")
        try:
            before = tomllib.loads(self.blob(base, RECORD) or "").get("plugins")
        except tomllib.TOMLDecodeError:
            before = None
        if not isinstance(before, dict) or not before:
            raise NotChecked(f"{self.release} lists no plugins yet; starts to apply with the next release")
        found = []
        for plugin in self.plugins:
            entry = before.get(plugin.name)
            if not isinstance(entry, dict) or not all(isinstance(entry.get(key), str) for key in ("folder", "version")):
                continue  # a new plugin has nothing to compare with
            old = (Path(entry["folder"]) / entry["version"]).as_posix()
            version = version_in(old, self.blob(base, old) or "")
            if version and self.tree(base, entry["folder"]) != self.tree(head, plugin.folder):
                old_skills, new_skills = self.skills_in(base, entry["folder"]), self.skills_in(head, plugin.folder)
                same = {
                    name for name in old_skills.keys() & new_skills.keys()
                    if self.tree(base, old_skills[name][0]) == self.tree(head, new_skills[name][0])
                }
                found.append((plugin, version, old_skills, new_skills, same))
        return found


# ---------------------------------------------------------------- the checks
#
# Each check yields (file, problem and fix). A check that yields nothing has passed.

CHECKS = {}
LIMITS = {}


def check(rule, limit=None):
    def register(function):
        CHECKS[rule] = function
        if limit:
            LIMITS[rule] = limit
        return function

    return register


def exceptions(repo):
    value = repo.record.get("exceptions", {})
    return value if isinstance(value, dict) else {}


@check("DEF-001.R1")
def one_record(repo):
    if not repo.record:
        yield RECORD, "is missing or empty. Copy it from templates/base/"


@check("DEF-001.R2", "the form, not whether the release exists")
def named_release(repo):
    source, version = repo.record.get("source"), repo.record.get("version")
    if not isinstance(source, str) or not re.match(r"(https?|ssh|git|file)://\S+$|[\w.-]+@[\w.-]+:\S+$", source):
        yield RECORD, "source must be the address of the repo-defaults repository you follow"
    if not isinstance(version, str) or not re.fullmatch(r"v\d+\.\d+\.\d+(-[\w.]+)?", version):
        yield RECORD, f"version must name a release such as {VERSION}, not a branch"


@check("DEF-001.R4", "the form, not whether the reason is a good one")
def exception_states(repo):
    known = {d.id: {r.id.split(".")[1] for r in d.rules} for d in repo.defaults}
    if "exceptions" in repo.record and not isinstance(repo.record["exceptions"], dict):
        yield RECORD, "exceptions must be tables such as [exceptions.DEF-004]"
    for name, entry in exceptions(repo).items():
        if name not in known:
            yield RECORD, f"exceptions.{name} is not a default in {VERSION}"
            continue
        if not isinstance(entry, dict):
            yield RECORD, f"exceptions.{name} must be a table with state and reason"
            continue
        if entry.get("state") not in STATES:
            yield RECORD, f"exceptions.{name}: state must be one of {', '.join(STATES)}"
        if not isinstance(entry.get("reason"), str) or not entry["reason"].strip():
            yield RECORD, f"exceptions.{name}: add a reason"
        rules = entry.get("rules", ["R1"])
        if not isinstance(rules, list) or not rules:
            yield RECORD, f'exceptions.{name}: rules must be a list such as ["R2"], or be left out'
        else:
            for rule in rules:
                if not isinstance(rule, str) or rule not in known[name]:
                    yield RECORD, f"exceptions.{name}: there is no rule {rule}"
        paths = entry.get("paths", ["-"])
        if not isinstance(paths, list) or not paths or not all(isinstance(p, str) and p for p in paths):
            yield RECORD, f'exceptions.{name}: paths must be a list such as ["skills/old-one"], or be left out'
        elif "paths" in entry:
            for path in paths:
                target = (repo.root / path).resolve()
                if target == repo.root or not target.is_relative_to(repo.root):
                    yield RECORD, f"exceptions.{name}: {path} is not a file or folder inside this repository"
                elif not target.exists():
                    yield RECORD, f"exceptions.{name}: {path} no longer exists. Remove it from paths"


@check("DEF-001.R5", "that the file exists, not that it is a decision record")
def local_decisions(repo):
    for name, entry in exceptions(repo).items():
        if not isinstance(entry, dict) or entry.get("state") not in ("refined", "deviates"):
            continue
        path = entry.get("decision")
        if not isinstance(path, str) or not path:
            yield RECORD, f"exceptions.{name}: state {entry['state']} needs decision, the path of a local record"
            continue
        target = (repo.root / path).resolve()
        if not target.is_relative_to(repo.root) or not target.is_file():
            yield RECORD, f"exceptions.{name}: there is no file {path} in this repository"


@check("DEF-001.R8")
def same_version(repo):
    version = repo.record.get("version")
    if version != VERSION:
        yield RECORD, f"names {version}, but this check program is {VERSION}. Update both together"


@check("DEF-001.R10", "gaps and repeats, not the comparison with earlier releases")
def permanent_numbers(repo):
    own = load_defaults(repo.root / "defaults")
    if not own:
        raise NotChecked("concerns the repo-defaults repository itself")
    seen = set()
    for default in own:
        where = repo.show(default.file)
        if not default.file.name.startswith(f"{default.id}-"):
            yield where, f"the id {default.id or '(none)'} does not match the file name"
        if default.id in seen:
            yield where, f"{default.id} is used twice"
        seen.add(default.id)
        numbers = [int(r.id.split(".R")[1]) for r in default.rules]
        if numbers != list(range(1, len(numbers) + 1)):
            yield where, f"rules must run R1, R2, R3 without gaps or repeats; found {numbers}. Mark a withdrawn rule"


@check("DEF-002.R1")
def one_kind(repo):
    if not isinstance(repo.kind, str) or repo.kind not in KINDS:
        yield RECORD, f"kind must be one of {', '.join(KINDS)}"


@check("DEF-002.R4")
def known_traits(repo):
    traits = repo.record.get("traits", [])
    if not isinstance(traits, list):
        yield RECORD, "traits must be a list, such as []"
        return
    for trait in traits:
        if not isinstance(trait, str) or trait not in TRAITS:
            yield RECORD, f"unknown trait {trait}. Known: {', '.join(TRAITS)}"
        elif repo.kind not in TRAITS[trait]:
            yield RECORD, f"the trait {trait} fits only the kinds {', '.join(sorted(TRAITS[trait]))}"


@check("DEF-002.R5", "exceptions that name a profile which does not apply")
def matching_profiles(repo):
    for default in repo.defaults:
        profile = default.header.get("profile")
        if default.id in exceptions(repo) and profile not in repo.profiles:
            yield RECORD, f"exceptions.{default.id} has no effect: the {profile} profile does not apply here. Remove it"


@check("DEF-003.R4")
def record_status(repo):
    for path, fields, _ in repo.decisions:
        if fields.get("status") not in STATUSES:
            found = fields.get("status") or "none"
            yield repo.show(path), f"needs one status of {', '.join(STATUSES)}, in its header or a Status section; found: {found}"


@check("DEF-003.R9", "that a replacement is named, not that no record was removed")
def superseded_records(repo):
    for path, fields, body in repo.decisions:
        if fields.get("status") == "Superseded" and not fields.get("superseded_by"):
            if not re.search(r"superseded by|replaced by|withdrawn", body, re.I):
                yield repo.show(path), "is Superseded. Name the replacement in superseded_by, or say that it was withdrawn"


@check("DEF-004.R2")
def ways_into_main(repo):
    repo.release_request()
    request = repo.request
    if request.fork:
        yield request.source, f"comes from a fork. Send it to {repo.collecting} instead of {repo.release}"
    elif request.source != repo.collecting and not re.match(r"hotfix/.", request.source):
        yield request.source, f"may not go into {repo.release}. Send it to {repo.collecting}, or name an urgent repair hotfix/..."


@check("DEF-004.R3", "the name of the branch, not where work started")
def collecting_branch(repo):
    wanted, wrong = repo.collecting, "develop" if repo.collecting == "draft" else "draft"
    if repo.request:
        if repo.request.target == wrong:
            yield wrong, f"a {repo.kind} repository collects its work on {wanted}"
        elif repo.request.fork and repo.request.target not in (wanted, repo.release):
            yield repo.request.target, f"changes from a fork go to {wanted}"
        return
    if repo.git("rev-parse", "HEAD") is None:
        raise NotChecked("this folder is not a git repository with a commit")
    if repo.branch(wanted):
        return
    if repo.shallow or "refs/heads/*" not in (repo.git("config", "--get-all", "remote.origin.fetch") or "refs/heads/*"):
        raise NotChecked("this copy does not contain all branches")
    yield wanted, f"this branch does not exist. Create it from {repo.release or 'main'}; a {repo.kind} repository collects its work there"


@check("DEF-004.R5", "that a version was added, not what its entry says")
def main_is_released(repo):
    _, before, after = repo.release_request()
    if not after - before:
        yield "CHANGELOG.md", "has no new version. Add a heading such as ## v1.2.0 with the changes users will notice"


@check("DEF-004.R10", "the name of the branch in a change request")
def branch_names(repo):
    if not repo.request:
        raise NotChecked("needs a change request (--from and --into)")
    source = repo.request.source
    if source not in (repo.release, repo.collecting) and not BRANCH.fullmatch(source):
        yield source, (
            "name a work branch type/description, such as feat/export-to-csv or fix/typo-in-readme. "
            f"The type is one of {', '.join(TYPES)}, hotfix or release"
        )


@check("DEF-004.R9")
def main_flows_back(repo):
    base, _, _ = repo.release_request()
    head = repo.request.head
    if repo.git("rev-parse", "--verify", "--quiet", head + "^{commit}") is None or repo.shallow:
        raise NotChecked("the history is not complete here; fetch all of it")
    if repo.git("merge-base", "--is-ancestor", base, head) is None:
        yield repo.request.source, f"does not contain everything in {repo.release}. Merge {repo.release} into it first"


# System files, containers and "~" are often what a skill is about, so a person has to judge them.
FIXED = re.compile(
    r"(?<![\w.:/~}>-])/(?:Users|home)/(?!(?:vscode|user|username|you|runner|node|ubuntu)\b)\w[\w./-]*"
    r"|(?<![\w.:/~}>-])/(?:private/)?(?:var/)?tmp/[\w./-]*"
    r"|(?<![A-Za-z])[A-Za-z]:\\+Users\\+(?!(?:user|username|you)\b)\w+"
)


@check("DEF-005.R6", "personal home folders and fixed temporary folders, not other absolute paths")
def fixed_locations(repo):
    for skill in repo.skills:
        for path in repo.files_of(skill):
            data = path.read_bytes()
            if b"\0" in data[:4096]:
                continue
            for number, line in enumerate(data.decode("utf-8", "replace").split("\n"), 1):
                found = None if line.startswith("#!") else FIXED.search(line)
                if found:
                    yield f"{repo.show(path)}:{number}", f"contains {found.group()}. Use a path in the workspace or the skill"


def prompt_effect(text):
    """Return the effect of an agent or a command: from its header, or from a line such as "Effect: act"."""
    lines, body = split_header(text)
    header = parse_header(lines)
    metadata = header.get("metadata")
    effect = (metadata.get("effect") if isinstance(metadata, dict) else "") or header.get("effect")
    line = re.search(r"^[-*\s]*effect\**\s*:\**\s*`?(\w+)", without_code(body), re.M | re.I)
    return effect if isinstance(effect, str) and effect else line.group(1).lower() if line else ""


@check("DEF-006.R1", "SKILL.md files, and Markdown files in folders named agents or commands")
def declared_effect(repo):
    try:
        prompts, unknown = repo.prompts, None
    except NotChecked as reason:
        prompts, unknown = [], reason
    skills = [] if prompts and not any(p.name == "SKILL.md" for p in repo.files) else repo.skills
    for skill in skills:
        if skill.effect not in EFFECTS:
            found = skill.effect or "none"
            yield repo.show(skill.folder / "SKILL.md"), f"metadata.effect must be answer, write or act; found: {found}"
    for path in prompts:
        effect = prompt_effect(read(path))
        if effect not in EFFECTS:
            yield repo.show(path), f'add an effect to the header, or a line such as "Effect: answer"; found: {effect or "none"}'
    if unknown and all(skill.effect in EFFECTS for skill in skills):
        raise unknown


def carried(repo, name):
    wanted = read(HOME / "shared" / name)
    problems = list(copy_problems(repo, name, wanted))
    if not problems and any(skill.effect not in EFFECTS for skill in repo.skills):
        raise NotChecked("a skill does not declare its effect (DEF-006.R1)")
    return problems


def copy_problems(repo, name, wanted):
    for skill in repo.skills:
        if skill.effect in ("write", "act"):
            copies = [p for p in repo.files_of(skill) if p.name == name]
            if not copies:
                yield repo.show(skill.folder), f"declares {skill.effect}, so copy shared/{name} into references/"
            for copy in copies:
                if read(copy) != wanted:
                    yield repo.show(copy), f"differs from shared/{name} in {VERSION}. Copy it again, unchanged"


@check("DEF-006.R10", "SKILL.md files, not agents or single prompts")
def carries_consent(repo):
    yield from carried(repo, "consent.md")


@check("DEF-007.R7", "that the line is there, not later lines that undo it")
def outputs_ignored(repo):
    path = repo.root / ".gitignore"
    lines = {line.strip() for line in read(path).split("\n")} if path.is_file() else set()
    if not lines & {"outputs/", "/outputs/", "outputs", "/outputs", "outputs/*", "/outputs/*", "**/outputs/"}:
        yield ".gitignore", "add the line outputs/"


@check("DEF-007.R9", "SKILL.md files, not agents or single prompts")
def carries_outputs(repo):
    yield from carried(repo, "outputs.md")


@check("DEF-008.R1", "name and description, not the whole specification")
def open_format(repo):
    for skill in repo.skills:
        where, name = repo.show(skill.folder / "SKILL.md"), skill.header.get("name", "")
        description = skill.header.get("description", "")
        if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
            yield where, "name must have 1 to 64 lower-case letters, digits and single hyphens"
        elif name != skill.folder.name:
            yield where, f"name is {name}, but the folder is {skill.folder.name}. Make them equal"
        if not isinstance(description, str) or not 1 <= len(description) <= 1024:
            yield where, "description must have 1 to 1024 characters"


@check("DEF-008.R3", "the header, and that a version in the text is the same; DEF-006.R1 checks the effect")
def version_in_header(repo):
    for skill in repo.skills:
        where = repo.show(skill.folder / "SKILL.md")
        if not skill.metadata.get("version"):
            outside = "; it is there, but outside metadata" if skill.header.get("version") else ""
            yield where, f'add version under metadata, such as "0.1.0"{outside}'
        if "effect" in skill.header and not skill.effect:
            yield where, "move effect under metadata"
        line = re.search(r"^\**Version\**:\**\s*`?([\w.+-]+)", without_code(skill.body), re.M | re.I)
        version = skill.metadata.get("version")
        if line and version and line.group(1) != version:
            yield where, f"the text says version {line.group(1)}, but the header says {version}. Make them equal"


@check("DEF-008.R4")
def five_sections(repo):
    for skill in repo.skills:
        found = [h.strip(" #") for h in re.findall(r"^## (.+)$", without_code(skill.body), re.M)]
        if found[: len(SECTIONS)] != SECTIONS:
            wanted = ", ".join(SECTIONS)
            yield repo.show(skill.folder / "SKILL.md"), f"the first headings must be {wanted}; found: {', '.join(found) or 'none'}"


@check("DEF-008.R6", "the place and the link, not the wording")
def shared_texts_linked(repo):
    for skill in repo.skills:
        linked = {(skill.folder / target).resolve() for _, target in links(skill.body)}
        for name in ("consent.md", "outputs.md", "secrets.md"):
            for copy in (p for p in repo.files_of(skill) if p.name == name):
                if copy.parent != skill.folder / "references":
                    yield repo.show(copy), "belongs in the references/ folder of the skill"
                elif copy.resolve() not in linked:
                    yield repo.show(skill.folder / "SKILL.md"), f"add a link to references/{name}, to be read before it is needed"


@check("DEF-008.R7", "the length, not the notes on when to read more")
def short_main_file(repo):
    for skill in repo.skills:
        count = len(skill.text.rstrip("\n").split("\n"))
        if count >= 500:
            yield repo.show(skill.folder / "SKILL.md"), f"has {count} lines. Keep it under 500 and move detail to references/"


@check("DEF-008.R8", "links in Markdown files")
def links_stay_inside(repo):
    for skill in repo.skills:
        for path in repo.files_of(skill):
            if path.suffix == ".md":
                for number, target in links(read(path)):
                    inside = (path.parent / target).resolve().is_relative_to(skill.folder.resolve())
                    if target.startswith("/") or not inside:
                        yield f"{repo.show(path)}:{number}", f"links to {target}, outside the skill's folder"


def effect_rose(old, new):
    return old in EFFECTS and new in EFFECTS and EFFECTS.index(new) > EFFECTS.index(old)


@check("DEF-009.R2", "that a higher effect is a major change, not the other levels")
def power_is_major(repo):
    for _, _, old_skills, new_skills, same in repo.updates:
        for name in sorted((old_skills.keys() & new_skills.keys()) - same):
            (_, old, before), (folder, new, after) = old_skills[name], new_skills[name]
            comparable = SEMVER.fullmatch(old) and SEMVER.fullmatch(new)
            if effect_rose(before, after) and comparable and steps(old, new)[1] < 3:
                yield f"{folder}/SKILL.md", f"the effect rises from {before} to {after}, but {old} to {new} is not a major step"


@check("DEF-009.R4", "changes since the release branch, in a change request into it")
def changes_raise_versions(repo):
    for plugin, version, old_skills, new_skills, same in repo.updates:
        if order(plugin.version) <= order(version):
            yield plugin.file, f"{plugin.name} has changed since {repo.release}, but its version went from {version} to {plugin.version}"
        for name in sorted((old_skills.keys() & new_skills.keys()) - same):
            old, (folder, new, _) = old_skills[name][1], new_skills[name]
            if not SEMVER.fullmatch(new):
                yield f"{folder}/SKILL.md", f"the version must have three numbers, such as 1.2.0; found: {new or 'none'}"
            elif SEMVER.fullmatch(old) and order(new) <= order(old):
                yield f"{folder}/SKILL.md", f"has changed since {repo.release}, but its version went from {old} to {new}"


@check("DEF-009.R5", "the steps of the versions, not whether each level is right")
def plugin_follows_skills(repo):
    for plugin, version, old_skills, new_skills, same in repo.updates:
        needed = [(3, f"{name} was removed or renamed") for name in sorted(old_skills.keys() - new_skills.keys())]
        needed += [(2, f"{name} was added") for name in sorted(new_skills.keys() - old_skills.keys())]
        for name in sorted((old_skills.keys() & new_skills.keys()) - same):
            (_, old, before), (_, new, after) = old_skills[name], new_skills[name]
            if effect_rose(before, after):
                needed.append((3, f"{name} has a higher effect"))
            elif SEMVER.fullmatch(old) and SEMVER.fullmatch(new):
                needed.append((steps(old, new)[0], f"{name} went from {old} to {new}"))
        level, reason = max(needed, default=(0, ""), key=lambda entry: entry[0])
        given = steps(version, plugin.version)[1]
        if 0 < given < level:  # without any rise, DEF-009.R4 reports it
            yield plugin.file, f"{version} to {plugin.version} is a {LEVELS[given]} step, but {reason}: {LEVELS[level]}"


@check("DEF-009.R8")
def plugins_listed(repo):
    listed = repo.record.get("plugins")
    if not isinstance(listed, dict) or not listed:
        yield RECORD, "list each plugin in a table such as [plugins.my-plugin], with folder and version"
        return
    for name, entry in listed.items():
        folder, file = (entry.get("folder"), entry.get("version")) if isinstance(entry, dict) else (None, None)
        if not isinstance(folder, str) or not folder or not isinstance(file, str) or not file:
            yield RECORD, f"plugins.{name} needs folder, and version with the name of a file in it"
            continue
        place = (repo.root / folder).resolve()
        path = (place / file).resolve()
        if not place.is_relative_to(repo.root) or not place.is_dir():
            yield RECORD, f"plugins.{name}: there is no folder {folder} in this repository"
        elif not path.is_relative_to(place) or not path.is_file():
            yield RECORD, f"plugins.{name}: there is no file {file} in {folder}"
        elif not version_in(path.name, read(path)):
            yield repo.show(path), 'needs an entry version at the top level, such as "1.2.0"'


def package(repo, plugin):
    """Yield each file of a plugin, with its path inside the plugin."""
    folder = (repo.root / plugin.folder).resolve()
    for path in repo.below.get(folder, []):
        yield path, path.relative_to(folder)


@check("DEF-010.R1", "that a licence is there")
def licence_inside(repo):
    for plugin in repo.plugins:
        if not any(re.match(r"(licen[cs]e|copying)", inner.name, re.I) for _, inner in package(repo, plugin)):
            yield plugin.folder, "has no licence. Copy yours into the plugin, as a file named LICENSE"


@check("DEF-010.R3", "folders named outputs, tests or fixtures, and links in Markdown files")
def rest_stays_out(repo):
    for plugin in repo.plugins:
        unwanted = set()
        for path, inner in package(repo, plugin):
            extra = [part for part in inner.parts[:-1] if part in TEST_FOLDERS | {"outputs"}]
            if extra:
                unwanted.add(extra[0])
            elif path.suffix == ".md":
                for number, target in links(read(path)):
                    inside = (path.parent / target).resolve().is_relative_to((repo.root / plugin.folder).resolve())
                    if target.startswith("/") or not inside:
                        yield f"{repo.show(path)}:{number}", f"links to {target}, which is not part of the plugin"
        for name in sorted(unwanted):
            yield plugin.folder, f"contains a folder {name}. Keep it outside the plugin"


@check("DEF-011.R3", "the version, not where a listing takes it from")
def released_versions(repo):
    for plugin in repo.plugins:
        if SEMVER.fullmatch(plugin.version).group(4):
            yield plugin.file, f"{plugin.version} is an early version. Give a released plugin a version without an addition"


@check("DEF-013.R3", "that the file is there, not what it says")
def security_policy(repo):
    places = {(repo.root / folder).resolve() for folder in (".", "docs", ".github")}
    if not any(p.name.lower() == "security.md" and p.parent in places and read(p).strip() for p in repo.files):
        yield "SECURITY.md", (
            "is missing or empty. Copy it from templates/base/, and say how to report a problem privately. "
            "If your organisation has one policy for all repositories, a sentence that points there is enough"
        )


def own_permissions(lines):
    """Tell for each job of a workflow whether it names its own permissions."""
    found, name, job_indent, key_indent = {}, None, None, None
    start = next((n for n, line in enumerate(lines) if line.startswith("jobs:")), len(lines))
    for line in filter(None, lines[start + 1 :]):
        indent = len(line) - len(line.lstrip())
        if not indent:
            break
        job_indent = job_indent or indent
        if indent == job_indent:
            name, key_indent = line.strip().rstrip(":"), None
            found[name] = False
        elif name:
            key_indent = key_indent or indent
            if indent == key_indent and line.strip().startswith("permissions:"):
                found[name] = True
    return found


@check("DEF-013.R4", "the permissions in GitHub workflows, not whether a job needs what it asks for")
def automation_reads(repo):
    # Without permissions at the top level, every job has to name its own.
    for path in repo.workflows:
        lines = [re.sub(r"(^|\s)#.*", "", line).rstrip() for line in read(path).split("\n")]
        start = next((n for n, line in enumerate(lines) if line.startswith("permissions:")), None)
        given = []
        if start is None:
            jobs = own_permissions(lines)
            if not jobs or not all(jobs.values()):
                without = ", ".join(name for name, own in jobs.items() if not own)
                note = f". These jobs name none of their own: {without}" if without else ""
                yield repo.show(path), f"add permissions with contents: read at the top level, above jobs{note}"
                continue
        else:
            given.append(lines[start].removeprefix("permissions:"))
            for line in lines[start + 1 :]:
                if line and not line[0].isspace():
                    break
                given.append(line)
        if re.search(r"\bwrite(-all)?\b", " ".join(given)):
            yield f"{repo.show(path)}:{start + 1}", "gives every job permission to write. Move it to the job that needs it"
        for number, line in enumerate(lines, 1):
            if re.match(r"\s+permissions:\s*write-all\b", line):
                yield f"{repo.show(path)}:{number}", "asks for every permission. Name only those that the job needs"


def locked_actions(repo):
    """Read GitHub's lock file. Return the actions that it fixes for each workflow."""
    path, found, workflow = repo.root / ".github/workflows/actions.lock", {}, None
    section = ""
    for line in read(path).split("\n") if path.is_file() else []:
        if re.match(r"\w", line):
            section = line.split(":")[0]
        elif section == "workflows" and (key := re.match(r"\s+['\"]?([^'\"\s]+?)['\"]?\s*:\s*$", line)):
            workflow = found.setdefault(key.group(1), set())
        elif section == "workflows" and workflow is not None and (item := re.match(r"\s+-\s+['\"]?([^'\"\s]+)", line)):
            workflow.add(item.group(1))
    return found


@check("DEF-013.R5", "actions and reusable workflows on GitHub, not container images or installed packages")
def foreign_code_pinned(repo):
    locked = locked_actions(repo)
    own = [p for p in repo.files if p.name in ("action.yml", "action.yaml")]
    own = [p for p in own if not TEST_FOLDERS & set(p.relative_to(repo.root).parts[:-1])]
    for path in repo.workflows + own:
        for number, line in enumerate(read(path).split("\n"), 1):
            match = re.match(r"\s*(?:-\s+)?['\"]?uses['\"]?\s*:\s*['\"]?([^\s'\"#]+)", line)
            used = match.group(1) if match else "./"
            if used.startswith(("./", "$/")) or re.search(r"@([0-9a-f]{40}|[0-9a-f]{64}|sha256:[0-9a-f]{64})$", used):
                continue
            called = "/.github/workflows/" in used  # the lock file does not cover reusable workflows
            if called or used not in locked.get(repo.show(path), set()):
                yield f"{repo.show(path)}:{number}", f"{used} can change without notice. Name the full commit after the @"


@check("DEF-014.R1", "that the file is there, not what it says")
def agents_instructed(repo):
    path = repo.root / "AGENTS.md"
    if not path.is_file() or not read(path).strip():
        yield "AGENTS.md", "is missing or empty. Copy it from templates/base/ and fill it in"


@check("DEF-015.R1")
def wiki_folders(repo):
    named = repo.record.get("wiki")
    if not isinstance(named, dict) or not all(isinstance(named.get(key), str) and named[key] for key in ("sources", "pages")):
        yield RECORD, "add a table [wiki] with the folders sources and pages"
        return
    folders = [(repo.root / named[key]).resolve() for key in ("sources", "pages")]
    for key, folder in zip(("sources", "pages"), folders):
        if not folder.is_relative_to(repo.root) or not folder.is_dir():
            yield RECORD, f"wiki.{key}: there is no folder {named[key]} in this repository"
    if folders[0].is_relative_to(folders[1]) or folders[1].is_relative_to(folders[0]):
        yield RECORD, "the folders of the wiki must be apart, and neither may lie inside the other"


def linked_files(path):
    return {(path.parent / unquote(target)).resolve() for _, target in links(read(path))}


@check("DEF-015.R3", "that a page links to a source, not that each statement does")
def pages_name_sources(repo):
    sources, _, pages = repo.wiki
    for page in pages:
        if not any(target.is_relative_to(sources) and target.is_file() for target in linked_files(page)):
            yield repo.show(page), f"links to no file in {repo.show(sources)}. Name the sources it is written from"


@check("DEF-015.R6")
def index_is_complete(repo):
    _, folder, pages = repo.wiki
    index = folder / "index.md"
    if not index.is_file():
        yield repo.show(index), "is missing. It links to every page"
        return
    linked = linked_files(index)
    for page in pages:
        if page.resolve() not in linked:
            yield repo.show(index), f"does not link to {page.relative_to(folder).as_posix()}"


CO_AUTHOR = re.compile(r"^co-authored-by:[^<\n]*<([^>\n]*)>", re.I | re.M)


def address_patterns(repo):
    """Return the patterns of allowed commit addresses in the record, in lower case, or None if they are not valid."""
    commits = repo.record.get("commits")
    patterns = commits.get("addresses") if isinstance(commits, dict) else None
    if not isinstance(patterns, list) or not patterns or not all(isinstance(p, str) and p.strip() for p in patterns):
        return None
    return [p.strip().lower() for p in patterns]


def masked(address):
    """Show enough of an address to recognise it. The report may be public, and the address may be private."""
    name, at, domain = address.partition("@")
    return f"{name[:1]}…{at}{domain}" if at else "(no address)"


def new_commits(repo):
    """Return (short id, author, committer, message) for each commit of a change request."""
    if not repo.request:
        raise NotChecked("needs a change request (--from and --into)")
    base, head = repo.branch(repo.request.target), repo.request.head
    if not base or repo.shallow or repo.git("rev-parse", "--verify", "--quiet", head + "^{commit}") is None:
        raise NotChecked("the history is not complete here; fetch all of it")
    listed = repo.git("log", "-z", "--format=%h%x1f%ae%x1f%ce%x1f%B", f"{base}..{head}")
    if listed is None:
        raise NotChecked("could not read the commits of the change request")
    return [(entry.split("\x1f", 3) + ["", "", ""])[:4] for entry in filter(None, listed.split("\0"))]


@check("DEF-016.R1", "the form of the first line, not whether the type and the wording fit")
def conventional_subjects(repo):
    for commit, _, _, message in new_commits(repo):
        subject = message.strip().split("\n")[0].strip()
        if WRITTEN_BY_GIT.match(subject):
            continue
        if not SUBJECT.fullmatch(subject):
            yield commit.strip(), (
                f'the first line "{subject[:60]}" needs the form type(scope): description, such as '
                f'"fix: correct a link". Types: {", ".join(TYPES)}'
            )
        elif len(subject) > 72:
            yield commit.strip(), f"the first line has {len(subject)} characters. Keep it at 72 or fewer"
        elif subject.endswith("."):
            yield commit.strip(), "the first line ends with a full stop. Leave it out"


@check("DEF-016.R6", "the commits of a change request, not older history")
def known_addresses(repo):
    patterns = address_patterns(repo)
    if patterns is None:
        yield RECORD, 'add a table [commits] with a list named addresses, such as ["*@users.noreply.github.com"]'
        return
    found = {}  # (role, address): the commits where it appears
    for commit, author, committer, message in new_commits(repo):
        roles = [("author", author), ("committer", committer)] + [("co-author", a) for a in CO_AUTHOR.findall(message)]
        for role, address in roles:
            address = address.strip().lower()
            if not any(fnmatch.fnmatchcase(address, pattern) for pattern in patterns):
                found.setdefault((role, address), []).append(commit.strip())
    for (role, address), commits in found.items():
        also = f" It is also in {len(commits) - 1} later commit(s)." if len(commits) > 1 else ""
        yield commits[0], (
            f"the {role} address {masked(address)} is not allowed by [commits] in {RECORD}.{also} "
            "Use an address meant to be published, or add a pattern"
        )


# ---------------------------------------------------------------- running and reporting


@dataclass
class Report:
    kind: str = ""
    failed: list = field(default_factory=list)  # (rule, file, message)
    passed: list = field(default_factory=list)
    excepted: list = field(default_factory=list)  # (rule, state)
    unchecked: list = field(default_factory=list)  # (rule, reason)
    judgement: list = field(default_factory=list)
    skipped: list = field(default_factory=list)  # files that are test material


def excepted(repo, rule):
    """Return the state that sets a rule aside, if the record has a valid one."""
    if rule.id in ("DEF-001.R1", "DEF-001.R4"):
        return None  # without these two there is no record of exceptions to rely on
    name, number = rule.id.split(".")
    entry = exceptions(repo).get(name)
    if isinstance(entry, dict) and entry.get("state") in ("not-applicable", "deferred", "deviates"):
        rules = entry.get("rules")
        if rules is None or (isinstance(rules, list) and number in rules):
            return entry["state"]
    return None


def limited(repo, rule):
    """Return the files and folders to which an exception is limited, or None if it covers the whole repository."""
    entry = exceptions(repo)[rule.id.split(".")[0]]
    if "paths" not in entry:
        return None
    paths = entry["paths"] if isinstance(entry["paths"], list) else []
    targets = [(repo.root / path).resolve() for path in paths if isinstance(path, str) and path]
    return [target for target in targets if target != repo.root]


def covered(repo, where, paths):
    """Tell whether a problem lies in one of these files or folders. A line number may follow the file."""
    place = (repo.root / re.sub(r":\d+$", "", where)).resolve()
    return any(place.is_relative_to(path) for path in paths)


def run(root, request=None, defaults=None):
    repo = Repo(Path(root).resolve(), request, defaults=defaults or load_defaults(HOME / "defaults"))
    report, path = Report(), repo.root / RECORD
    if not path.is_file():
        report.failed.append(("DEF-001.R1", RECORD, "is missing. This repository has adopted nothing yet"))
        return report
    try:
        repo.record = tomllib.loads(read(path))
    except tomllib.TOMLDecodeError as error:
        report.failed.append(("DEF-001.R1", RECORD, f"cannot be read: {error}"))
        return report
    report.kind = repo.kind
    if "promptware" in repo.profiles:
        report.skipped = [repo.show(path) for path in repo.samples]
    for default in repo.defaults:
        if default.header.get("status") != "Accepted" or default.header.get("profile") not in repo.profiles:
            continue
        for rule in default.rules:
            if rule.withdrawn:
                continue
            state = excepted(repo, rule)
            paths = limited(repo, rule) if state else None
            if state and (paths is None or not rule.checked):
                report.excepted.append((rule, state if paths is None else f"{state}, only for the paths in the record"))
            if state and paths is None:
                continue
            if not rule.checked:
                report.judgement.append(rule)
            elif rule.id not in CHECKS:
                report.unchecked.append((rule, "this program has no check for it"))
            else:
                try:
                    problems = list(CHECKS[rule.id](repo))
                except NotChecked as reason:
                    report.unchecked.append((rule, str(reason)))
                    continue
                if paths is not None:
                    found = len(problems)
                    problems = [(where, message) for where, message in problems if not covered(repo, where, paths)]
                    if found > len(problems):
                        note = f"{state} for {found - len(problems)} problem(s) in the paths of the record"
                        report.excepted.append((rule, note))
                        if not problems:
                            continue
                report.failed += [(rule.id, where, message) for where, message in problems]
                if not problems:
                    report.passed.append(rule)
    return report


def text_of(report):
    lines = [f"repo-defaults {VERSION}" + (f", kind {report.kind}" if report.kind else ""), ""]

    def section(title, entries):
        if entries:
            lines.extend([f"{title} ({len(entries)})", *(f"  {entry}" for entry in entries), ""])

    section("FAILED", [f"{rule}  {where}: {message}" for rule, where, message in report.failed])
    section("Passed", [f"{r.id}  {r.name}" + (f" [only {LIMITS[r.id]}]" if r.id in LIMITS else "") for r in report.passed])
    section("Set aside by an exception", [f"{r.id}  {r.name}: {state}" for r, state in report.excepted])
    section("Not checked this time", [f"{r.id}  {r.name}: {reason}" for r, reason in report.unchecked])
    section("Skipped as test material", report.skipped)
    section("For a person to judge", [f"{r.id}  {r.name}" for r in report.judgement])
    if report.failed:
        lines.append(f"Result: {len(report.failed)} problem(s) to fix, or to record as an exception (DEF-001.R4).")
    else:
        lines.append("Result: no check failed. The rules listed above for a person still need one.")
    return "\n".join(lines)


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Check a repository against the defaults it has adopted.")
    parser.add_argument("folder", nargs="?", default=".", help="the repository to check (default: this folder)")
    parser.add_argument("--from", dest="source", default="", help="the branch a change request comes from")
    parser.add_argument("--into", dest="target", default="", help="the branch it goes into")
    parser.add_argument("--fork", action="store_true", help="the change request comes from a fork")
    parser.add_argument("--head", default="", help="the last commit of the change request (default: HEAD)")
    parser.add_argument("--version", action="version", version=VERSION)
    options = parser.parse_args(arguments)
    if bool(options.source) != bool(options.target):
        parser.error("--from and --into belong together")
    if not Path(options.folder).is_dir():
        parser.error(f"{options.folder} is not a folder")
    request = None
    if options.source:
        request = Request(options.source, options.target, options.fork, options.head or "HEAD")
    try:
        report = run(options.folder, request)
    except Exception as error:  # a fault in this program must not look like a failed check
        print(f"repo-defaults could not finish: {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print(text_of(report))
    return 1 if report.failed else 0


if __name__ == "__main__":
    sys.exit(main())
