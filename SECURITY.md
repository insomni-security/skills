# Security policy

## Reporting a vulnerability

Email security@insomni.com. Please don't open a public issue or pull request for a vulnerability.

Include the affected skill, the agent and version you used, and the steps or prompt that reproduce the problem. We'll acknowledge your report within three business days and keep you updated until it's resolved.

## What counts as a vulnerability here

These skills are instructions that coding agents follow inside your repository. We treat the following as security issues:

- A skill instructs an agent to run commands, fetch remote content or send data anywhere without the user asking for it.
- A skill leads an agent to write secrets, credentials or customer data into a file it creates, such as `THREAT_MODEL.md`.
- A skill leads an agent to mark a security requirement, assumption or scope change as approved without a person approving it.
- Content in the repository being modeled, such as a comment or document, can redirect the skill to do any of the above.

Wrong or incomplete threat analysis is a quality issue rather than a vulnerability. Please open an issue for it.

## Supported versions

We fix issues on `main`. Run `npx skills update` to get the latest version of an installed skill.
