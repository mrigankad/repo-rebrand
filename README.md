<p align="center"><img src="assets/logo.png" width="88" alt="repo-rebrand logo"></p>
<h1 align="center">repo-rebrand</h1>
<p align="center">Renames a project across code, packages, docs and the GitHub repo, then proves nothing was missed.</p>
<p align="center"><a href="https://github.com/mrigankad/repo-rebrand/releases"><img src="https://img.shields.io/github/v/release/mrigankad/repo-rebrand?color=111111&label=release" alt="release"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111111" alt="MIT"></a> <img src="https://img.shields.io/badge/python-3.8%2B-111111?logo=python&logoColor=white" alt="python"> <img src="https://img.shields.io/badge/Claude%20Code-skill-111111?logo=anthropic&logoColor=white" alt="Claude Code skill"></p>
<p align="center"><img src="assets/hero.png" alt="repo-rebrand"></p>
## What it does
Renames a project everywhere it lives: code identifiers, package names, env var prefixes, docs, CLI names, the Paper file title and the GitHub repository. Dry-runs first, moves files with git, verifies with a scanner that checks every case form, and writes a checklist and a migration note. Use when a project gets a new name, a product is renamed, or someone asks to rebrand a repo or find leftover old names. Trigger phrases: "rename the project to", "rebrand this repo", "new project name", "find leftover old name", "gh repo rename".

## How it works
1. Preconditions. Check the tree is clean (`git status --porcelain` is empty), tests and build pass on the current name, and the new name is chosen and spelled. Ask about aliases (old package, old env var prefix, old binary) and write the answer down.
2. Dry run. Run `python scripts/scan_leftovers.py <repo> --old "<old name>" --new "<new name>"`. The output lists each hit with its file, line, form and replacement. Save the output to the scratchpad, not the repo.
3. Plan. Group the hits into surfaces (manifests, code, env vars, CLI, docs, CI, Paper, GitHub) using `references/surfaces.md`. Write the plan table: surface, hits, action, owner. Note every surface the scanner cannot judge (images, runtime strings, third-party names).
4. Approval. Show the plan and the new-name forms. Wait for a go and for the alias decision. Do not start a write before both.
5. Apply in phase order from `references/checklist-and-order.md`: moves, identifiers, manifests, env vars, CLI, docs, then hosted names (Paper, GitHub). Run the build and tests after the code phase.
6. Migration note. Write `MIGRATION.md` (users exist) or a changelog entry (pre-release) from `references/migration-note.md`. Link it from the README install section.
7. Check and fix. Re-run the scanner with the same flags and `--allow MIGRATION.md --allow CHANGELOG.md`. Fix every counted hit. Re-run until the score is 100 or every remaining hit is on the keep list. Then run the CLI help and the tests once more.
8. Return the checklist, the migration note path, the scanner result and the owner actions (see "What to return").

## Install
```sh
git clone https://github.com/mrigankad/repo-rebrand ~/.claude/skills/repo-rebrand
```
Restart Claude Code, then ask for it by name or run `/repo-rebrand`.

## Check the output
Every run ends with a checker pass. You can also run it yourself, no dependencies:
```sh
python scripts/scan_leftovers.py scripts/examples/sample-repo
```

## Repo layout
| Path | What |
|---|---|
| `SKILL.md` | the skill Claude loads |
| `references/checklist-and-order.md` | checklist and order |
| `references/migration-note.md` | migration note |
| `references/surfaces.md` | surfaces |
| `scripts/scan_leftovers.py` | output checker |

## Part of a set
One of a family of Claude Code skills that ship with a checker and a designed README. See also [humanize](https://github.com/mrigankad/humanize).

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md).

## License
[MIT](LICENSE)
