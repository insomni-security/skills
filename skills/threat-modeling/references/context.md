# Context for a feature or pull request

Use this when the user asks what the threat model says about a feature, files or a change, or asks for a review of a pull request, branch or diff in a repository that has a threat model.

Context is read-only. Put proposed model updates in your reply and don't edit the file unless the user asks.

## Load the right model

For a pull request, branch or diff, the approved model is the one in the base revision, not the one in the change. Find the base (the pull request's target, or the merge base with `main`) and read `git show <base>:<model>`. Review the change as it is in the working tree, including uncommitted edits. For a question about planned work, read the current file.

## Select what's relevant

Match the files, routes or feature against each component's `Source`, then follow links outward: data flows, trust boundaries, threat scenarios, requirements, assumptions, open questions and accepted risks. For each relevant requirement, return its guarantee, rationale, the three states and the evidence behind them. Include open questions and assumptions the work depends on, and name anything the work touches that the model doesn't describe.

## Review a change

1. **Check the code against each approved requirement it touches.** Look past the diff. Find the existing path that enforces the requirement and confirm the new path does the same. A change that adds a second way to do something often skips the check the first way performs. Cite the requirement ID in every discrepancy.
2. **Check that the model will still be accurate after the merge.** Look for new entry points, actors, trust boundaries, data flows, data stores, credentials and external systems.
3. **Check the change's own edits to the model.** Diff the model from the base to the working tree (`git diff <base> -- <model>`). Report every edit to an objective, requirement, assumption, scope, accepted risk, decision state or review date. Each needs explicit approval from the model's owner, and being in the diff isn't approval.

Report code discrepancies and proposed model updates in separate sections. Fix a discrepancy by changing the code to meet the requirement. Never suggest weakening a requirement to match the code. If the team wants different behavior, that's a decision for the owner.
