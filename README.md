# GitHub Security Lab

**Deliberately vulnerable.** Fake secrets only. Never deploy it or add real credentials.
Use a **public** repo: secret scanning, push protection and CodeQL are free there. Private repos need paid add-ons.

## Module 1: Connect to GitHub
Install Git and GitHub CLI (`gh`), turn on 2FA on your account, then:

    git config --global user.name "Your Name"
    git config --global user.email "you@users.noreply.github.com"
    gh auth login          # GitHub.com > SSH > generate key > browser
    ssh -T git@github.com  # should greet you by username

## Module 2: First push
Create an empty public repo, but do NOT push yet. In its Settings > Advanced Security
(may be labelled "Code security"), enable Dependency graph, Dependabot alerts,
Secret Protection and Push protection. Leave CodeQL "default setup" off (we use a workflow).

    cd github-security-lab
    git init -b main
    git add . && git commit -m "Initial vulnerable lab"
    git remote add origin git@github.com:YOUR_USER/github-security-lab.git
    git push -u origin main

If push protection blocks you, read the message, then use its link to allow the secret
as "used in tests". Only do that because these values are fake.

## Module 3: Read the pipeline
In the **Actions** tab, open each job's log.

| Job | Finds | Expected |
|---|---|---|
| test, package | build and artifact | green |
| secrets (Gitleaks) | keys in code and history | red |
| sast (Bandit) | risky Python | red |
| dependencies (pip-audit) | known CVEs | red |
| CodeQL | data-flow flaws | see Security tab > Code scanning |

## Module 4: Find the issues yourself
Before opening any scanner report, list each issue: file, line, type, impact, fix.
Then compare with the reports. Note what you missed and what the tools missed.

## Module 5: Fix through pull requests
One issue per branch:

    git switch -c fix/sql-injection
    # edit, then run: pytest -q
    git commit -am "Use parameterised query"
    git push -u origin fix/sql-injection
    gh pr create --fill

Secrets: load from environment variables, and in Actions use Settings > Secrets and
variables. Deleting a line does not remove it from history: a real leaked key must be
**revoked and rotated first**. Try `git log -p -- config.py`.

## Module 6: Harden
1. Settings > Rules > Rulesets for `main`: require a PR and the `test`, `secrets`, `sast` and `dependencies` checks.
   Do this after Module 5 goes green, or add the checks one at a time as each passes.
2. Change `package` to `needs: [test, secrets, sast, dependencies]`.
3. Add `.github/dependabot.yml` for `pip` and `github-actions`.
4. Pin actions to full commit SHAs, and keep `permissions` minimal.
5. Fix `greet.yml` (pass the input through `env:`).

## ISO 27001:2022 evidence you can practise collecting
A.8.4 (source code access), A.8.8 (technical vulnerabilities), A.8.28 (secure coding),
A.8.29 (security testing): rulesets, PR reviews and scan logs.
