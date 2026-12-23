# Threat model for Workspaces

Owner: Platform team · Last reviewed: 2026-11-30 at `4f2c9e1` by Dana Okafor
Scope: Flask web app (`app/`) and its SQLite database
Related systems: Transactional email provider (delivers invitation tokens)

## Workspace invitations

### What are we protecting?

- Asset: Membership in a workspace, which grants access to its data. Owned by the workspace's admins.
- Actors: Workspace admins (invite and remove members), members, invitees with a token, removed or demoted admins.
- Harm: An outsider or a removed admin gains or keeps access to a workspace's data.

### Where does trust change?

Invitee → `POST /invitations/<token>/accept` ([app/web.py](app/web.py)) → `accept_invitation` ([app/invitations.py](app/invitations.py)) → `invitations` and `memberships` tables
- Untrusted input: the token in the URL; the session cookie identifying the accepting user.
- Decision point: `accept_invitation` decides whether a token is still valid.
- Assumption: Only the invitee receives the token, through the email provider. Approved by Dana Okafor, 2026-11-30.

### What could go wrong?

- A compromised admin invites an account they control and accepts the invitation after the admin has been removed.
- An invitee uses an expired or already accepted token to join again.

### What must stay true?

INV-01 When an admin is removed from a workspace, their pending invitations to that workspace must be permanently invalidated, even if the admin is later added back.
- Why: Removing a compromised admin must cut off every path they set up to rejoin.
- Status: Approved by Dana Okafor, 2026-11-30.

INV-02 An invitation can be accepted at most once and never after it expires (7 days).
- Status: Approved by Dana Okafor, 2026-11-30.

### What does the code do today?

- INV-01 Enforcement: `remove_member` calls `revoke_pending_invitations` before deleting an admin's membership ([app/members.py](app/members.py)); `accept_invitation` rejects tokens with `revoked_at` set ([app/invitations.py](app/invitations.py)).
- INV-01 Evidence: `test_removing_admin_revokes_their_invitations` ([tests/test_invitations.py](tests/test_invitations.py)).
- INV-02 Enforcement and evidence: `accept_invitation` checks `accepted_at` and `expires_at`; `test_invitation_can_be_accepted_once`, `test_expired_invitation_is_rejected`.
- Gap: Demoting an admin with `change_role` does not revoke their pending invitations.

### How would we catch a regression?

Given an admin with a pending invitation, when the admin is removed and the invitee accepts, then acceptance fails.
Also check that invitations sent by admins who remain in the workspace still work.

### What needs a decision?

- Should demoting an admin to member revoke their pending invitations? Owner: Dana Okafor.
- Revisit when a new way to accept invitations or remove members is added.
