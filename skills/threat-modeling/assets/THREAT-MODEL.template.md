# Threat model for [service or application]

Owner: [team or person who approves changes] · Last reviewed: [date, commit and reviewer, or "unreviewed"]
Scope: [components and environments covered]
Related systems: [dependencies, their owners and links to their models]
Not yet modeled: [workflows in scope that have no section yet]

## [Workflow name]

### What are we protecting?

- Asset: [data or capability, and who owns it]
- Actors: [who can do what, including former, limited and unauthenticated users]
- Harm: [who could be affected and how]

### Where does trust change?

[Actor] → [entry point](path/to/file) → [service or function](path/to/file) → [data store]
- Untrusted input: [what the caller controls]
- Decision point: [where identity, permission or ownership is checked](path/to/file)
- Assumption: [what another system must guarantee] Status: [Proposed | Approved by name, date]

### What could go wrong?

- [Actor] could [action] when [condition], resulting in [impact].

### What must stay true?

[ID-01] When [event occurs], [required behavior] must hold even if [edge case].
- Why: [reason, or a link to the decision]
- Status: [Proposed | Approved by name, date]

### What does the code do today?

- [ID-01] Enforcement: [what enforces it](path/to/file)
- [ID-01] Evidence: [test or other verification](path/to/test), or "none found"
- Gap: [where the code differs from a requirement, or what remains unverified]

### How would we catch a regression?

Given [initial state], when [sequence of events], then [observable result].
Also check that [a legitimate operation] still succeeds.

### What needs a decision?

- [Question about intended behavior] Today: [observed behavior](path/to/file). Owner: [who decides].
- Revisit when [a specific entry point, dependency or permission changes].
