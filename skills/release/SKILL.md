---
name: release
description: Preview, commit, build, deploy and confirm a release in any project that has no `ship` skill of its own. Use when the owner says "ship it", "deploy", "push it live", "put it online", "release", "new version", "build the installer", "commit and push", "let me preview", "show me before it goes live", or asks whether a change is live. If the project has its own `ship` skill (TradingJournal, ticker-time), use that one instead. Not for Roblox places, which the owner saves and publishes from Studio.
---

# Release

One flow for every project. The facts (commands, live URL, who owns the
accounts, what is approved) live in the project, never in this skill.

## 0. Read the release facts
Look for `## Release` in the project's `CLAUDE.md`.
- Missing: collect the facts from `package.json`, CI and hosting config, the
  README and the handoff. Ask one question for what no file can answer (usually:
  which account, and is this approved to go live). Then add the section using
  the template below.
- Facts and reality disagree (branch, remote, URL): stop and say so.

## 1. How far to go
| Owner said | Stop after |
|---|---|
| "let me preview", "show me first" | step 3 |
| "commit" | the commit in step 4, no push |
| "commit and push" | step 4, unless pushing deploys: see below |
| "build the installer", "new version" | the build in step 5, nothing published |
| "ship it", "deploy", "push it live", "release" | step 6 |

- Asking to ship approves that one release of that project. It does not approve
  force-push, history rewrites, database resets, DNS changes, or another project.
- If a push deploys, say so before a "commit and push" unless the facts give
  standing approval.
- If the facts say "not approved" or name someone else's account, stop at step 3
  and ask.

## 2. Preflight (stop at the first failure)
1. Right branch, and not behind: `git fetch`, `git status -sb`. Behind: stop. A
   stale local branch can roll the live site back.
2. Know every changed file. Leave out work you did not make unless the owner
   says it ships too.
3. No secrets, `.env*`, databases or personal data in the diff.
4. Run the project's checks (tests, types, lint, build). Red means no release.
5. Schema changed: name the migration, and whether it runs before or after deploy.

Not a git repo: list the changed files, make a dated backup copy, skip git steps.

## 3. Preview
- Anything the owner can see gets a local preview before it goes live: give the
  URL and one line on what to look at. Skip if they already approved this exact
  change, or if nothing visible changed.
- Changes after the approval need a new look.

## 4. Commit and push
- Stage files by name, not `git add -A`. Follow the style of `git log -5`.
- Check `git config user.email` against the facts: some hosts reject deploys
  from an unlinked email.
- New version: bump every file that holds the version, and the changelog.

## 5. Build and deploy
- Use the exact command from the facts. Stop dev servers first if they lock the
  build folder.
- On failure read the error before any retry; never repeat the same failing
  command more than once.
- Passwords, logins and secret values are the owner's to enter.

## 6. Check it is live
A finished command is not proof. Check the live target itself:
- Site: the live URL returns the new build (a changed string, asset hash or
  version), the main page works, and the console is clean.
- Installer: file exists with a fresh timestamp and the right version.
- API or worker: one real request returns the expected result.

Old build still showing: check the host's deploy status, then the cache, before
changing code. Broken live: tell the owner at once and offer the rollback from
the facts.

## Report
- **Released:** target, version or commit, URL. Or "nothing released".
- **Verified:** checks that ran, with results.
- **Not verified:** what still needs the owner (real device, payment, install).

New fact or failure learned: add it to the project's `## Release` section.

## Template for the project's CLAUDE.md
```
## Release
- Live: <URL or artifact> | Host: <service> | Account owner: <who>
- Approval: <standing / ask every time / not approved yet>
- Branch: <branch>; pushing <does / does not> deploy
- Checks: <commands>
- Preview: <command and URL>
- Deploy: <exact command, or "push to main">
- Live check: <what proves the new version is up>
- Rollback: <how>
- Watch out: <known failures>
```
