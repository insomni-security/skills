# Contributing

Thanks for helping improve these skills. Issues and pull requests are welcome.

## Repository layout

```
skills/<name>/SKILL.md     The skill, in the Agent Skills format
skills/<name>/references/  Files the skill loads when it needs them
evals/<name>/              Eval prompts, expectations and fixtures for the skill
scripts/                   Validation run in CI
```

Each skill follows the [Agent Skills specification](https://agentskills.io/specification). Its `name` matches its directory, and its `description` says when an agent should use it. Keep `SKILL.md` under 500 lines and move detail an agent needs only some of the time into `references/`.

## Changing a skill

A skill change is a behavior change for every agent that loads it, so test it like code.

1. Add or update an eval in `evals/<name>/evals.json` that shows the behavior you want. If you're fixing a problem, run the eval without your change first and confirm it fails.
2. Make the change.
3. Run the eval with your change in at least one agent and check each expectation by hand. Mention the agent, its version and the results in your pull request.
4. Run the checks below.

## Checks

CI runs these on every pull request. You need [uv](https://docs.astral.sh/uv/) and Node.js 22 or later.

```sh
uv run scripts/validate_skills.py                         # Frontmatter, links, evals
uv run --with pyyaml python -m unittest discover scripts  # Validator tests
npx skills add . --list                                   # The skills CLI finds every skill
```

The validator fails if a skill links to a missing file, links outside its directory, or bundles a file that `SKILL.md` doesn't reach.

## Running the threat-modeling evals

`evals/threat-modeling/setup.sh` builds a small Git repository for a scenario:

```sh
bash evals/threat-modeling/setup.sh bulk-remove /tmp/eval-bulk-remove
cd /tmp/eval-bulk-remove
npx skills add /path/to/this/repo --skill threat-modeling -a claude-code -y --no-lockfile
printf '.claude/\n.agents/\n' >> .git/info/exclude  # Keep the installed skill out of diffs
```

The scenarios are listed at the top of `setup.sh`. Start the agent in that directory, send the eval's prompt from `evals.json`, and check the result against the eval's `expectations` and the file's `common_expectations`. Several evals expect `THREAT-MODEL.md` to stay unchanged, so compare it with `git diff` after the run.

## Pull requests

Keep pull requests focused on one change. Don't include secrets, customer data or real vulnerability details in skills, fixtures or eval output.

By contributing, you agree that your contributions are licensed under the [MIT License](LICENSE).
