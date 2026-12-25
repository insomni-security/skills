# Create a threat model

Use this when the repository has no threat model. If it has one, update it instead ([update.md](update.md)).

1. **Set the scope.** Use the area the user named. Otherwise cover the whole system at the component level, and trace the two or three flows where a mistake costs the most (sign-in, permissions, invitations, payments, file uploads, data export, admin actions) in depth. Mark everything else `Not assessed` and say what would need to be read.
2. **Read the documentation first.** README, `docs/`, `SECURITY.md`, architecture decision records, deployment and infrastructure configuration. Record what they say as `documented` evidence.
3. **Trace the code.** Find every entry point (routes, APIs, CLIs, jobs, webhooks, message consumers), the identity and permission checks, the data stores, the external services and the tests. Look for second paths to the same data or action, since that's where requirements usually break. Record what you read as `observed` evidence with its [revision](format.md#revisions).
4. **Fill in the template** following [format.md](format.md). Every architectural claim links to evidence. Draw the Mermaid diagram only from components and flows you have evidence for.
5. **Write requirements for controls you found.** Each one starts `Decision: proposed`. A control you traced in code is `Implementation: implemented`. It's `Verification: passed` only if you ran a test or check that covers it, and you cite the run. Otherwise it's `unverified`.
6. **Turn unclear intent into questions.** Some behavior is fine under one reasonable product decision and a vulnerability under another, such as invitations anyone holding the link can accept. When the code can't tell you which decision the team made, record the behavior as observed, add an open question that names both options, and don't write a requirement that picks one. Don't give it a severity or call it a bug.
7. **Check coverage with STRIDE.** For each trust boundary and each data flow that crosses one, consider spoofing, tampering, repudiation, information disclosure, denial of service and elevation of privilege. Add a threat scenario for each realistic one. Report in the summary which categories you considered and found nothing for, rather than filling the file with them.
8. **Set the metadata.** `status: draft`, `analyzed_revision` set to the [revision](format.md#revisions) you read, `last_human_review: none`, `reviewed_by: none`.
9. **Interview the owner.** Follow [interview.md](interview.md) and ask the first one to three questions. If the user said not to ask questions, still record them as open questions in the file and list them in the summary. The file is usable while they're open.

A threat model is not a findings report. Don't add severity ratings, ranked finding tables or fix plans to the file. List defects you notice under **Risks outside the model** in the summary.
