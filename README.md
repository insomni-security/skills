# Insomni skills

Open-source application security skills for coding agents, in the [Agent Skills](https://agentskills.io/specification) format. They work without an Insomni account or API key.

| Skill | What it does |
|---|---|
| [`threat-modeling`](skills/threat-modeling/SKILL.md) | Creates and maintains a `THREAT-MODEL.md` in your repository, and reviews changes against it |

## threat-modeling

A threat model in your repository is shared decision context for every agent that works on your code. This skill has your agent:

- document what a workflow protects, where trust changes, and what the code does today, with links to the code
- ask you targeted questions about intended behavior it can't infer from the code
- keep observed behavior, approved requirements, assumptions and open questions apart, so nothing is marked approved until a person approves it
- review a change against the approved model on the base branch, and propose model updates separately from code findings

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

Start with one workflow where you've had to explain the same security decision more than once:

> Create a THREAT-MODEL.md for this repo. Start with workspace invitations.

Replace workspace invitations with a workflow from your application. Your agent traces the workflow through the code and writes `THREAT-MODEL.md` with a section like this:

```markdown
## Workspace invitations

### Where does trust change?

Invitee → `POST /invitations/<token>/accept` (app/web.py) → `accept_invitation`
(app/invitations.py) → `invitations` and `memberships` tables
- Untrusted input: the token in the URL; the session identifying the accepting user.
- Decision point: `accept_invitation` rejects accepted, revoked and expired tokens.

### What must stay true?

INV-01 When an admin is removed from a workspace, their pending invitations must be
permanently invalidated, even if the admin is added back.
- Status: Proposed

### What needs a decision?

- Should demoting an admin revoke their pending invitations? Today `remove_member`
  revokes them and `change_role` doesn't (app/members.py). Owner: platform team.
```

Then it asks you a few questions like the last one. Answer them, and the agent records your decisions as approved requirements with your name and the date. Your corrections are the most valuable context in the file.

After that, try:

> Review this branch against the threat model.

> We decided demoted admins' invitations should be revoked. Record that in the threat model.

Agents don't look for `THREAT-MODEL.md` on their own. Add a line to `AGENTS.md` or `CLAUDE.md` telling them to read it before changing the workflows it covers. The skill offers to do this for you.

### Tested agents

Tested on 2026-12-23 with skills CLI 1.12.2, using the evals in [`evals/threat-modeling`](evals/threat-modeling).

| Agent | Version | Discovery | Invocation and evals |
|---|---|---|---|
| Claude Code | 2.1.285 (Claude Opus 5.5) | Yes | Yes. Chose the skill on its own for all 7 evals and met their expectations. |
| GitHub Copilot CLI | 1.0.129 (auto model) | Yes | Yes. Chose the skill on its own for the first-prompt eval. Its questions were shorter and less specific than Claude Code's. |
| Codex CLI | 0.180.0 | Yes, in the prompt Codex sends its model | Not yet tested |
| Gemini CLI | 0.74.1 | Yes, in trusted folders only | Not yet tested |
| Cursor | Not tested | Not tested | Not tested |

Known limitations:

- **Gemini CLI** skips project skills in folders you haven't trusted. Trust the folder when Gemini CLI asks, or install with `-g`.
- **Agents with smaller models** follow the structure but ask terser questions. Read the open questions in `THREAT-MODEL.md` as well as the agent's reply.
- **All agents** load a skill only when the request matches its description. If your agent doesn't use it, mention the threat model in your prompt or ask for the skill by name.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). To report a security issue, see [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE)
