# Update a threat model

Use this when the user asks to update or refresh an existing threat model.

1. **Find what changed since the model was analyzed.** Read `analyzed_revision` from the frontmatter; for `uncommitted, based on <commit>`, start from that commit. Run `git diff --stat -M <analyzed_revision>` to see committed and uncommitted changes together, and read the diffs that matter. Run `git log <analyzed_revision>..HEAD -- <model>` and `git diff -- <model>` to find edits people made to the model since then. If `analyzed_revision` is missing or unknown, validate the whole model instead ([validate.md](validate.md)).
2. **Map the changes to the model.** Match changed paths against each component's `Source` and each evidence entry's source. Also look for new entry points, dependencies, data stores and credentials anywhere in the diff, since a new file can be a new surface.
3. **If nothing the model describes changed, don't edit the file.** Not even `analyzed_revision`. Say in the summary which revision and working tree you checked and that the model still matches.
4. **Edit only the affected entries.** Keep IDs, the wording people wrote, unanswered questions and unaffected sections exactly as they are. Give new entries the next unused number. Mark removed entries `(retired)` with a reason.
5. **Separate facts from policy.**
   - *Factual corrections* describe what the system is and does: components, data flows, trust boundaries, evidence, and implementation and verification states. Apply them.
   - *Policy changes* are about what the team wants: objectives, requirements, assumptions, scope and accepted risks. Add them with `Decision: proposed`, and never edit the text of an approved entry. If the code now contradicts an approved requirement, set its implementation to `contradicted`, keep the guarantee as it is, and report the discrepancy.
6. **Mark stale verification.** When a change touches the code or tests behind a `passed` or `failed` result, set it to `stale` unless you re-ran the check. If you re-ran it, record the new result and its [revision](format.md#revisions).
7. **Update the metadata.** Set `analyzed_revision` to the [revision](format.md#revisions) you analyzed. If `status` was `reviewed`, set it to `changed-since-review`. Never change `last_human_review` or `reviewed_by`.

In the summary, list factual corrections and proposed policy changes separately, with their IDs.
