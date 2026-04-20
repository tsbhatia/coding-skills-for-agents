---
name: github
description: Use for GitHub repository and pull request workflows, including listing repositories, browsing pull requests, inspecting PR commits/checks/files/diffs, creating pull requests, reviewing PRs, and posting actionable review comments. Use this whenever the user asks for GitHub, gh CLI, pull request, PR review, changed files, checks, or repository discovery work.
---

# GitHub Skill

Use this skill for GitHub workflows through the `gh` CLI and local `git`.

## Base Configuration

- Preferred tool: `gh`
- Auth: `gh auth status`
- Repository context: infer from the current Git remote when possible
- Default base branch: use the repository default branch from GitHub; fall back to `main` only when the default branch cannot be determined

Never print access tokens or secret values. If authentication is missing, ask the user to run `gh auth login` or run it only when they explicitly want an interactive login.

## Common Commands

### Check Authentication

```bash
gh auth status
```

### Resolve Repository Context

```bash
git remote -v
gh repo view --json nameWithOwner,defaultBranchRef,url
```

If the current directory is not a GitHub repository, ask for `<owner>/<repo>` and pass it with `--repo`.

### List Repositories

```bash
gh repo list <owner-or-org> --limit 100
```

Use `--json name,nameWithOwner,description,isPrivate,url,updatedAt` when structured output is useful.

### List Pull Requests

```bash
gh pr list --state open
gh pr list --state all --limit 50
gh pr list --author <user>
gh pr list --search "review-requested:@me"
```

Use `--json number,title,state,author,headRefName,baseRefName,isDraft,mergeable,updatedAt,url` for summaries.

### Inspect a Pull Request

```bash
gh pr view <number-or-url> --comments
gh pr view <number-or-url> --json number,title,state,body,author,headRefName,baseRefName,commits,files,reviewDecision,statusCheckRollup,url
gh pr checks <number-or-url>
gh pr diff <number-or-url>
```

When summarizing a PR, inspect the full PR scope using commits, files, and diff. Do not summarize only the latest commit.

## Create a Pull Request

Before creating a PR:

1. Inspect branch and remote context.
2. Compare against the default branch.
3. Review changed files and recent commits.
4. Draft a concise title and body from the actual diff.
5. Confirm with the user before creating the PR if the title/body contains assumptions.

Useful commands:

```bash
git status --short
git branch --show-current
git log --oneline <base>..HEAD
git diff --stat <base>...HEAD
gh pr create --base <base> --head <branch> --title "<title>" --body "<body>"
```

Recommended PR body:

```text
## Summary
- <what changed>

## Validation
- <tests/checks run, or "Not run: <reason>">

## Rollout Notes
- <migration, deploy, compatibility, or rollback notes if relevant>
```

Use `--draft` when the change is not ready for review.

## Review a Pull Request

Recommended process:

1. Inspect PR metadata, commits, changed files, checks, and diff.
2. Prioritize correctness, regressions, security, tests, and maintainability.
3. Prefer a small number of high-impact findings over many low-value comments.
4. Use inline comments when a finding maps to a changed line.
5. Include concrete suggestions and test expectations where useful.

Useful commands:

```bash
gh pr view <number-or-url> --json number,title,body,author,commits,files,reviewDecision,statusCheckRollup,url
gh pr checks <number-or-url>
gh pr diff <number-or-url>
gh pr checkout <number-or-url>
```

Post an overall review:

```bash
gh pr review <number-or-url> --comment --body "<review summary>"
gh pr review <number-or-url> --request-changes --body "<blocking findings>"
gh pr review <number-or-url> --approve --body "<approval note>"
```

For inline comments, use GitHub review comments through `gh api` only after resolving the target commit SHA, path, and line from the PR diff. If line mapping is uncertain, post a general review comment instead of guessing.

## Operational Rules

1. Never print tokens, cookies, or credential helper output.
2. Surface GitHub API and `gh` errors directly enough for the user to act.
3. Ask before creating PRs, posting reviews, approving, requesting changes, or mutating repository state unless the user explicitly requested that action.
4. Treat destructive repository operations, force pushes, branch deletions, and administrative changes as out of scope unless explicitly requested.
5. For PR summaries, account for all commits and files in the PR, not only the latest commit.
