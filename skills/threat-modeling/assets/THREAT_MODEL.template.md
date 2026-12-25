---
schema_version: 1
system: [name of the system]
scope: [components, repositories and environments covered]
owners: [team or people who approve decisions in this file]
status: draft
analyzed_revision: [commit the content reflects]
last_human_review: none
reviewed_by: none
---

# Threat model for [system]

## System overview

- Purpose: [what the system does and for whom]
- Deployment: [where and how it runs, and how it's exposed]
- Dependencies: [external systems and services it relies on]
- Out of scope: [what this model excludes, and why]

## Security objectives

- OBJ-1 [Business guarantee to preserve, such as "Only members can read a workspace's data"]

## Actors and identities

- ACT-1 [Human or service identity]. Can: [capabilities]. Trusted for: [what we rely on them for, or "nothing"]. Evidence: [EV-n].

## Assets and data

- AST-1 [Asset]. Classification: [public, internal, confidential, restricted]. Protection needs: [confidentiality, integrity, availability concerns]. Evidence: [EV-n].

## Architecture

| ID | Component | Responsibility | Source |
|---|---|---|---|
| CMP-1 | [name] | [what it does] | [path/or/external dependency] |

```mermaid
flowchart LR
    ACT1[Actor] --> CMP1[Component]
```

## Trust boundaries

- TB-1 [Boundary] between [CMP-n or ACT-n] and [CMP-n]. Crossing it: [what moves across]. Expected controls: [authentication, authorization, validation]. Evidence: [EV-n].

## Data flows

| ID | Source | Destination | Data | Boundary | Expected controls | Evidence |
|---|---|---|---|---|---|---|
| DF-1 | [ACT-n or CMP-n] | [CMP-n] | [AST-n and what it carries] | [TB-n or none] | [controls] | [EV-n] |

## Threat scenarios

### TH-1 [Short title]

- Scenario: [Actor] could [action] when [circumstances], resulting in [undesirable outcome].
- Impact: [business impact]
- Links: [ACT-n], [AST-n], [OBJ-n], [DF-n] · STRIDE: [category]
- Requirements: [REQ-n, or "none yet"]

## Security requirements

### REQ-1 [Short title]

- Guarantee: When [event], [testable required behavior] must hold, even if [edge case].
- Rationale: [why the team wants this]
- Components: [CMP-n] · Threats: [TH-n] · Objectives: [OBJ-n]
- Decision: proposed · Source: [who or what the requirement came from]
- Implementation: unverified · Evidence: [EV-n, or none]
- Verification: unverified · Evidence: [EV-n, or none]
- Verification criteria: Given [state], when [events], then [observable result].

## Assumptions

- ASM-1 [What must be true]. Source: [EV-n or person]. Confidence: [high, medium, low]. Requirements that depend on it: [REQ-n]. If wrong: [consequence]. Decision: proposed

## Open questions

- Q-1 [Question about a decision the repository can't answer]. Related: [REQ-n, TH-n]. Owner: [person or unknown]. Status: open

## Accepted risks

None.

## References and provenance

| ID | Claim | Source | Label | Revision |
|---|---|---|---|---|
| EV-1 | [what this evidence shows] | [path, symbol, document or person] | [observed, documented, confirmed, inferred, assumed] | [commit or date] |
