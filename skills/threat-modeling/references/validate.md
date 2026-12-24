# Validate a threat model

Use this when the user asks whether the threat model is accurate, current or still matches the code.

Validation is read-only. Report what you find in the summary and don't edit the file. If the user also asks you to fix the model, apply the factual corrections following [update.md](update.md).

Check the model against the code in the working tree, including uncommitted changes:

1. **Missing sources.** Every path and symbol in the evidence table should still exist. When one doesn't, check whether it moved (`git log --follow -M`, `git diff -M --stat <revision>`) and report the new location, or report the evidence as missing.
2. **Stale claims.** For each evidence entry, check whether the files it cites changed after its revision. A `passed` or `failed` verification is stale when its test or the code it covers changed. An observed claim is stale when its source changed. Read the change and say whether the claim still holds.
3. **Implementation states.** For each requirement, confirm its implementation claim. Report code that now contradicts an approved requirement as a discrepancy. Don't change the requirement.
4. **Unverified isn't missing.** Report a control as missing only after you've searched for it, and say where you looked. A requirement with no verification evidence is `unverified`, not `failed`.
5. **Claims without evidence.** Report material claims that have no evidence entry, and `inferred` or `assumed` claims that have no linked question or assumption.
6. **Controls without requirements.** Report controls in the code that protect an asset in the model but have no requirement. Suggest a requirement with `Decision: proposed`.
7. **Documentation that the code contradicts.** Believe the code, report the contradiction, and name the entries that rely on the documentation.

You can run the project's existing tests to refresh verification evidence. Cite the command and the [revision](format.md#revisions) it ran against.
