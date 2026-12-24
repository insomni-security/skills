# THREAT-MODEL.md format

Start a new file from [the template](../assets/THREAT-MODEL.template.md). Keep one file, `THREAT-MODEL.md`, at the repository root unless the repository already keeps its model somewhere else.

## Metadata

The YAML frontmatter holds:

| Field | Meaning | Who changes it |
|---|---|---|
| `schema_version` | Version of this format. Currently `1`. | Agents, only when migrating the file |
| `system` | Name of the system | Anyone |
| `scope` | Components, repositories and environments covered | Anyone. A change in scope is a policy change |
| `owners` | Who approves decisions in this file | People |
| `status` | `draft` until a person reviews the whole file, `reviewed` after, `changed-since-review` after any edit that follows a review | Agents set `draft` or `changed-since-review`. Only a person sets `reviewed` |
| `analyzed_revision` | The revision the content reflects. See [Revisions](#revisions) | Agents, when they change content after analyzing a newer revision |
| `last_human_review`, `reviewed_by` | Date and name of the last person who reviewed the whole file | Only people. Agents never advance them |

## Required sections

Keep every section from the template, in order, even when you know nothing about it yet. Say which of these applies instead of leaving it empty or deleting it:

- `Unknown`: you looked and couldn't determine it. Link the open question that would resolve it.
- `Not assessed`: nobody has looked yet. Say what would need to be read.
- `Confirmed absent`: you looked and it doesn't exist. Cite the evidence, such as the paths you searched.

`None.` is only for lists that are legitimately empty, such as accepted risks before anyone has accepted one.

## IDs

Every entry has a stable ID: `OBJ-`, `ACT-`, `AST-`, `CMP-`, `TB-`, `DF-`, `TH-`, `REQ-`, `ASM-`, `Q-`, `RISK-`, `EV-`, each followed by a number. Never renumber or reuse an ID. Give a new entry the next unused number. Mark a removed entry `(retired)` with a reason instead of deleting it, so links from tests, reviews and pull requests keep working.

## Security requirements

Each requirement has a stable ID, a title, a testable guarantee, a rationale, the components it affects, its decision source and verification criteria. Link the threats and objectives it addresses, and evidence where you have it.

Each requirement tracks three states independently:

| State | Values |
|---|---|
| Decision | `proposed`, `approved`, `rejected`, `superseded` |
| Implementation | `unverified`, `implemented`, `partially implemented`, `missing`, `contradicted` |
| Verification | `unverified`, `passed`, `failed`, `inconclusive`, `stale` |

- **Decision.** Only an explicit statement from a person moves a requirement out of `proposed`. Record who and when: `Decision: approved · Source: Dana Okafor, 2026-11-30`. Use `superseded by REQ-n` when an approved requirement replaces it.
- **Implementation** describes what the code does, whatever the decision. `implemented` and `partially implemented` cite the enforcing code. `missing` cites where you looked. `contradicted` cites code that does the opposite. If you haven't traced it, it's `unverified`. An unverified control is not a missing control.
- **Verification** describes evidence that the guarantee holds. Seeing the control in code is implementation evidence, not verification. `passed` and `failed` cite a test, a run or another check, and the revision it ran against. When a change touches the code that a result covers, the result becomes `stale` until it's checked again.

## Threat scenarios

Describe the circumstances, the undesirable outcome and the business impact in plain language. Link actors, assets, objectives, data flows and requirements by ID. Keep a scenario even after its controls work: it explains why the requirement exists. Use STRIDE (spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege) to check coverage, and record the category, but don't make readers know the framework to follow the scenario.

## Assumptions and open questions

An assumption records its source, your confidence, the requirements that depend on it and what happens if it's wrong. It has a decision state like a requirement, because accepting an assumption is a decision.

An open question has an ID, the entries it relates to, an owner if known, and a status: `open`, `answered` (link the entry that records the answer) or `withdrawn` (say why). Keep unanswered questions across runs. Never close a question because nobody answered it.

## Accepted risks

Only a person can accept a risk. Record the threat, the rationale, who decided, the date, when to review it again, and any compensating controls:

```markdown
- RISK-1 TH-4: tokens in URL paths can appear in proxy logs. Rationale: ... Decided by: Dana Okafor, 2026-11-30. Review by: 2027-05-30. Compensating controls: ...
```

## Provenance

Link every material claim to an `EV-` entry or to an open question. Label each source:

| Label | Meaning |
|---|---|
| `observed` | Read in code or configuration at a specific revision |
| `documented` | Stated in a project document. Cite it |
| `confirmed` | Stated by a person. Record who and when |
| `inferred` | Your reasoning from other evidence. Link the question that would confirm it |
| `assumed` | A working premise. Link the assumption |

Provenance says where a claim came from. It doesn't approve anything: a `confirmed` fact is still separate from an approved requirement.

## Revisions

A revision says exactly which content a claim reflects, so later runs can tell what changed since. Use the commit hash when everything you read for the claim is in that commit. When you read uncommitted changes, write `uncommitted, based on <commit>`, naming the commit those changes sit on. Never record a commit for content it doesn't contain.

The same applies to `analyzed_revision`. When a later run finds `uncommitted, based on <commit>`, it diffs from that commit and re-checks every entry labeled uncommitted.

## Keep it safe to share

Don't put secrets, tokens, credentials, customer data, internal hostnames or exploit payloads in the file. Describe the weakness instead. The file is as public as the repository.
