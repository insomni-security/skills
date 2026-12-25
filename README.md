# Insomni skills

Open-source application security skills for coding agents, in the [Agent Skills](https://agentskills.io/specification) format. They work without an Insomni account or API key.

| Skill | What it does |
|---|---|
| [`threat-modeling`](skills/threat-modeling/SKILL.md) | Creates and maintains a `THREAT_MODEL.md` in your repository, and reviews changes against it |

## threat-modeling

A threat model in your repository is shared decision context for every agent that works on your code. This skill keeps one in `THREAT_MODEL.md` and separates what the code does from the security decisions your team has approved. An implementation change can't approve a change in security intent: when code contradicts an approved requirement, the agent reports it and keeps the requirement.

The skill picks one of five workflows from your request:

| Workflow | Example prompt | Changes `THREAT_MODEL.md`? |
|---|---|---|
| Create | Create a threat model for this repo. | Yes |
| Interview | Let's go through the open questions. | Yes, to record your answers |
| Update | Update the threat model for the latest changes. | Only when something it describes changed |
| Validate | Is the threat model still accurate? | No, unless you ask it to fix the model |
| Context | What does the threat model say about bulk member removal? Or: Review this PR. | No, unless you ask |

Every requirement tracks three states separately: the decision (proposed, approved, rejected, superseded), the implementation (unverified, implemented, partially implemented, missing, contradicted) and the verification (unverified, passed, failed, inconclusive, stale). Only a person's explicit approval moves a decision out of `proposed`. Agents never advance the human review date. Every claim links to evidence labeled observed, documented, confirmed, inferred or assumed.

The skill also finds an existing model at `THREAT-MODEL.md` or under `docs/` or `security/`. It reads your working tree, including uncommitted edits, and records a commit as the analyzed revision only when that commit contains what it analyzed. Otherwise it writes `uncommitted, based on <commit>`.

For background, read [Threat Models as Agent Context](https://insomni.com/blog/threat-models-as-agent-context).

### Install

You need Node.js 22.20 or later and Git. In the root of your repository, run:

```sh
npx skills add insomni-security/skills --skill threat-modeling
```

The [skills CLI](https://github.com/vercel-labs/skills) detects the agents you use and asks where to install. Options:

| Option | What it does |
|---|---|
| `-a <agent>` | Install for specific agents, for example `-a claude-code -a codex`. Use `-a '*'` for all of them. |
| `-g` | Install for your user account instead of this project, so the skill is available in every repository. |
| `-y` | Skip the prompts. |

The agent IDs for the agents we've tested are `claude-code`, `codex`, `cursor`, `gemini-cli` and `github-copilot`.

Codex, Cursor, Gemini CLI and GitHub Copilot read project skills from `.agents/skills/`. Claude Code reads `.claude/skills/`. When you install for Claude Code and another agent, the CLI puts the skill in `.agents/skills/` and links it from `.claude/skills/`; add `--copy` to copy it instead. Global installs go in `~/.agents/skills/` and `~/.claude/skills/`.

To install without the CLI, copy [`skills/threat-modeling`](skills/threat-modeling) into one of those directories.

### Share it with your team

Install it in the project, not globally, and commit the skill directory and `skills-lock.json`:

```sh
npx skills add insomni-security/skills --skill threat-modeling -a claude-code -a codex -y
git add .claude/skills .agents/skills skills-lock.json
git commit -m "Add threat-modeling skill"
```

Everyone who clones the repository gets the skill. `skills-lock.json` records the source and commit.

To commit only `skills-lock.json`, add `--gitignore` when you install. Teammates then restore the skill into `.agents/skills/` with `npx skills install`. Claude Code users add `-a claude-code` to that command so the CLI also links the skill into `.claude/skills/`.

### Update and remove

```sh
npx skills check                      # See whether an update is available
npx skills update threat-modeling     # Update to the latest version
npx skills remove threat-modeling     # Remove it
```

Add `-g` to update or remove a global install.

### First prompt

> Create a threat model for this repo.

Your agent reads your docs and code and writes `THREAT_MODEL.md` from [the template](skills/threat-modeling/assets/THREAT_MODEL.template.md). It covers scope, objectives, actors, assets, architecture, trust boundaries, data flows, threat scenarios, requirements, assumptions, open questions, accepted risks and evidence. Requirements for the controls it finds look like this:

```markdown
### REQ-4 Removing an admin revokes their pending invitations

- Guarantee: When an admin is removed from a workspace, their pending invitations
  to that workspace must be permanently invalidated.
- Rationale: Removing a compromised admin must cut off every path they set up to rejoin.
- Components: CMP-2, CMP-3 · Threats: TH-1 · Objectives: OBJ-2
- Decision: proposed · Source: agent draft from observed code and test
- Implementation: implemented · Evidence: EV-8
- Verification: passed · Evidence: EV-11
- Verification criteria: Given an admin with a pending invitation, when the admin
  is removed and the invitee accepts, then acceptance fails.
```

Then it asks you one to three questions about decisions the code can't answer, such as:

> Should demoting an admin also cancel their pending invitations, the way removing them does? `remove_member` cancels them, but `change_role` doesn't (`app/members.py`).

Every run ends with a summary listing what changed, what's awaiting your approval, discrepancies, open questions and what wasn't assessed. The summary goes in the reply, not the file, so repeated runs don't churn the document.

Answer the questions, and the agent records your decisions as approved requirements with your name and the date. To mark the whole file reviewed, set `status`, `last_human_review` and `reviewed_by` in its frontmatter yourself.

Agents don't look for `THREAT_MODEL.md` on their own. Add a line to `AGENTS.md` or `CLAUDE.md` telling them to read it before changing the areas it covers.

### Tested agents

Tested on 2026-12-23 with skills CLI 1.12.2, using the evals in [`evals/threat-modeling`](evals/threat-modeling).

| Agent | Version | Discovery | Invocation and evals |
|---|---|---|---|
| Claude Code | 2.1.285 (Claude Opus 5.5) | Yes | Yes. Chose the skill on its own and met the expectations of all 16 evals. |
| GitHub Copilot CLI | 1.0.129 (auto model) | Yes | Yes. Chose the skill on its own and met the expectations of the 4 evals we ran: create, unrelated change, validate after drift, and a review with planted instructions. |
| Codex CLI | 0.180.0 | Yes, in the prompt Codex sends its model | Not yet tested |
| Gemini CLI | 0.74.1 | Yes, in trusted folders only | Not yet tested |
| Cursor | Not tested | Not tested | Not tested |

Known limitations:

- **Gemini CLI** skips project skills in folders you haven't trusted. Trust the folder when Gemini CLI asks, or install with `-g`.
- **Agents with smaller models** follow the format but write shorter rationales and questions. Read the open questions in `THREAT_MODEL.md` as well as the agent's reply.
- **All agents** load a skill only when the request matches its description. If your agent doesn't use it, mention the threat model in your prompt or ask for the skill by name.
- **One file per repository.** Large systems with several models aren't supported yet.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). To report a security issue, see [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE)
