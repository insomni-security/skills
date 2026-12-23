# Interview the owner

Use this after drafting, when the user asks to go through open questions, or when the user answers one.

## Ask

Ask one to three questions at a time, the most consequential first, then wait for answers before asking more. A question about who owns the model or a decision counts toward the three. Ask only about decisions the repository can't resolve: intended behavior, acceptable risk, ownership, deployment facts that aren't in the repository. Never ask something you could find by reading the code or docs.

Each question names the behavior you observed, links its evidence, and spells out what each answer would mean:

> Q-1: Should only the account whose email was invited be able to accept an invitation? Today any signed-in user with the link can accept it (`accept_invitation` in `app/invitations.py`). Requiring a match stops forwarded or leaked links from working. Not requiring it lets people accept with a different address than the one invited.

## Record answers

- **A decision.** Record exactly what the person decided, no more. Approving a requirement sets `Decision: approved · Source: <name>, <date>`. Rejecting it sets `rejected`. A decision that creates a requirement adds a new `REQ-` entry with `Decision: approved`. If you don't know the person's name, ask for it.
- **A fact.** Add an `EV-` entry labeled `confirmed`, with the person's name and the date, and update the claims it supports.
- **A risk acceptance.** Record it only when the person explicitly accepts the risk. Ask for anything missing: rationale, review date, compensating controls.
- **The question.** Set its status to `answered` and link the entry that records the answer. Then check the code against any new or changed requirement and set its implementation and verification states.
- **No answer.** If the person doesn't know or the owner isn't available, keep the question `open`. Add the owner if you learned who it is, and a dated note of what was said. Never treat silence, enthusiasm or a partial answer as approval.

If `status` was `reviewed`, set it to `changed-since-review`. Never change `last_human_review` or `reviewed_by`. If the person says they've reviewed the whole file, tell them to update those two lines themselves.
