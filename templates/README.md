# Templates

Files to copy into your own repository. They are CC0: change them freely, and no credit is needed.

## base: every repository

Copy the contents of `base/` to the root of your repository. If a file already exists there, keep yours and add
what is missing.

| File | What to do | Rule |
| --- | --- | --- |
| `repo-defaults.toml` | set the source, the release and your kind | DEF-001.R2, DEF-002.R1 |
| `CONTRIBUTING.md` | fill in the source address, the maintainers and the collecting branch | DEF-003.R5, DEF-004.R3 |
| `CHANGELOG.md` | add an entry for each release | DEF-004.R5 |
| `SECURITY.md` | say how to report a problem privately, and which releases are repaired | DEF-013.R3 |
| `AGENTS.md` | fill in the collecting branch and what to run | DEF-014.R1 |
| `docs/adr/TEMPLATE.md` | copy it for each decision, with a number in the file name | DEF-003.R4 |

Replace everything in `<angle brackets>`. Then create the collecting branch and, if your hosting service allows it,
protect both branches (DEF-004.R4).

## promptware: repositories with skills

Use these in addition to `base/`.

| File | What to do | Rule |
| --- | --- | --- |
| `gitignore` | add its lines to your `.gitignore` | DEF-007.R7 |
| `skills/skill-name/SKILL.md` | copy the folder for each skill, and give the folder and `name` the same name | DEF-008.R1 |

Then copy the shared texts the skill needs from [shared/](../shared/) into its `references/` folder, unchanged:

| Text | Needed when the skill | Rule |
| --- | --- | --- |
| `consent.md` | writes or acts | DEF-006.R10 |
| `outputs.md` | writes or acts | DEF-007.R9 |
| `secrets.md` | uses a service with a login, or handles secrets | DEF-008.R11 |

[meeting-summary](../examples/meeting-summary/SKILL.md) is a finished example.

## host: texts for your hosting service

`host/` has the text for an issue and for a change request. Each service looks for them in a different place:

| Service | `issue.md` becomes | `change-request.md` becomes |
| --- | --- | --- |
| GitHub | `.github/ISSUE_TEMPLATE/issue.md` | `.github/pull_request_template.md` |
| GitLab | `.gitlab/issue_templates/Default.md` | `.gitlab/merge_request_templates/Default.md` |

On GitHub, begin `issue.md` with a header that has `name` and `about`. The places are described by GitHub for
[issues](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/about-issue-and-pull-request-templates)
and [pull requests](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/creating-a-pull-request-template-for-your-repository),
and by [GitLab](https://docs.gitlab.com/user/project/description_templates/) for both (read on 2026-12-27).

On any other service, look up its location for templates, or paste the text by hand.
