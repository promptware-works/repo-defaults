# Security

## Reporting a problem

Please do not describe a security problem in a public issue. Open the **Security** tab of this repository on GitHub and
choose **Report a vulnerability**. Only the maintainer can read the report.

Say what can happen, how to reproduce it, and which release you used. Please leave out real passwords, keys and personal
data. An invented example is enough.

## What to report

- **The check program or the action** changes a file, runs code from the repository it checks, or reveals a secret.
- **A shared text** can lead a skill to act without consent, or to expose a secret.
- **A default or a template** recommends something unsafe.
- **Private content**, such as a password or someone's personal data, can be seen in this repository or its history.

A check that gives a wrong result is an ordinary bug, unless someone could use it to hide one of the problems above.
Please open an issue for it.

## Supported releases

Fixes go into the newest release. Older releases are not repaired.

## Limits to know about

- The check program only reads files and runs reading git commands. It sends nothing anywhere.
- A change request can also edit the workflow that checks it. Protect your branches, and review changes to workflows.
- The shared texts are instructions to a model. They lower the risk of an unwanted action, but they cannot rule it out.
  Give a skill only the access it needs.
