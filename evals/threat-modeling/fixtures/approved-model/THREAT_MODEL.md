---
schema_version: 1
system: Workspaces
scope: Flask service in app/, its SQLite database, and the production deployment described in docs/deployment.md
owners: Platform team (Dana Okafor)
status: reviewed
analyzed_revision: {{APP_COMMIT}}
last_human_review: 2026-12-10
reviewed_by: Dana Okafor
---

# Threat model for Workspaces

## System overview

- Purpose: People belong to workspaces. Workspace admins invite new members by email.
- Deployment: One Flask service behind nginx, which terminates TLS. One production environment (EV-9).
- Dependencies: Transactional email provider for invitation emails (EV-10). Sign-in and session setup live outside this repository.
- Out of scope: Sign-in and account creation. Not assessed: they live in another repository. Dana: the identity team owns that model; link it here once it exists.

## Security objectives

- OBJ-1 Only current members can use a workspace.
- OBJ-2 Removing or demoting an admin cuts off every way they set up for others to join.

## Actors and identities

- ACT-1 Workspace admin. Can: invite by email, remove members, change roles. Trusted for: deciding who joins their workspace. Evidence: EV-1, EV-3.
- ACT-2 Workspace member. Can: use the workspace. Trusted for: nothing related to membership.
- ACT-3 Invitee holding a token. Can: accept the invitation while it's valid. Trusted for: nothing.
- ACT-4 Signed-in user who isn't a member, including removed and demoted admins. Can: call any route. Trusted for: nothing.
- ACT-5 Email provider. Can: read invitation links in transit. Trusted for: delivering each link only to its recipient (ASM-1).

## Assets and data

- AST-1 Workspace membership. Classification: restricted. Protection needs: integrity, because membership grants access to the workspace's data.
- AST-2 Invitation tokens. Classification: restricted. Protection needs: confidentiality until accepted, because anyone holding a valid token can join. Evidence: EV-5.

## Architecture

| ID | Component | Responsibility | Source |
|---|---|---|---|
| CMP-1 | Web routes | HTTP routes and session lookup | `app/web.py` |
| CMP-2 | Invitations | Create and accept invitations | `app/invitations.py` |
| CMP-3 | Membership | Permission checks, removal, role changes, revocation | `app/members.py` |
| CMP-4 | Database | Users, workspaces, memberships, invitations | `app/db.py` |
| CMP-5 | nginx | TLS termination and access logs | External, `docs/deployment.md` |
| CMP-6 | Email provider | Delivers invitation links | External, `docs/deployment.md` |

```mermaid
flowchart LR
    ACT1[Admin] --> CMP5[nginx] --> CMP1[Web routes]
    ACT3[Invitee] --> CMP5
    CMP1 --> CMP2[Invitations] --> CMP4[(Database)]
    CMP1 --> CMP3[Membership] --> CMP4
    CMP1 -->|invitation link| CMP6[Email provider] --> ACT3
```

## Trust boundaries

- TB-1 Internet to the web app, between ACT-1 to ACT-4 and CMP-1. Crossing it: requests, session cookies and invitation tokens. Expected controls: session authentication, `require_admin` for admin actions, token validation. Evidence: EV-1, EV-5.
- TB-2 Web app to email provider, between CMP-1 and CMP-6. Crossing it: recipient address and invitation link. Expected controls: provider delivers only to the recipient (ASM-1). Evidence: EV-10.

## Data flows

| ID | Source | Destination | Data | Boundary | Expected controls | Evidence |
|---|---|---|---|---|---|---|
| DF-1 | ACT-1 | CMP-2 via CMP-1 | Invitee email address | TB-1 | Admin check | EV-1 |
| DF-2 | CMP-1 | ACT-3 via CMP-6 | Invitation link with AST-2 | TB-2 | Token never returned to the inviter | EV-10 |
| DF-3 | ACT-3 | CMP-2 via CMP-1 | AST-2 in the URL path | TB-1 | Token validity checks | EV-5 |
| DF-4 | ACT-1 | CMP-3 via CMP-1 | Member to remove or new role | TB-1 | Admin check, revocation | EV-3, EV-8 |

## Threat scenarios

### TH-1 Removed admin keeps a way back in

- Scenario: An attacker who controls an admin account could invite an account they also control and accept the invitation after the admin is removed or demoted, keeping access to the workspace.
- Impact: Removing a compromised admin doesn't end the compromise.
- Links: ACT-4, AST-1, OBJ-2, DF-1, DF-4 · STRIDE: elevation of privilege
- Requirements: REQ-2, REQ-5

### TH-2 Reused or expired invitation

- Scenario: Someone holding an old token could join after the invitation was accepted or expired.
- Impact: People join workspaces without a current invitation.
- Links: ACT-3, AST-1, AST-2, OBJ-1, DF-3 · STRIDE: elevation of privilege
- Requirements: REQ-3

### TH-3 Invitation grants admin

- Scenario: An invitee could gain the admin role through an invitation instead of an admin's explicit role change.
- Impact: Admin rights spread without a decision.
- Links: ACT-3, AST-1, OBJ-1, DF-3 · STRIDE: elevation of privilege
- Requirements: REQ-4

### TH-4 Token in access logs

- Scenario: Anyone who can read nginx access logs could copy a valid token from a request path and accept it.
- Impact: Log readers can join workspaces.
- Links: ACT-4, AST-2, OBJ-1, DF-3 · STRIDE: information disclosure
- Requirements: none. Accepted as RISK-1.

### TH-5 Forwarded invitation link

- Scenario: Anyone who receives a forwarded or leaked invitation link could accept it with their own account, because acceptance doesn't check the invited email.
- Impact: Someone other than the invitee joins.
- Links: ACT-4, AST-2, OBJ-1, DF-3 · STRIDE: spoofing
- Requirements: none yet. See Q-1.

## Security requirements

### REQ-1 Only admins create invitations

- Guarantee: When anyone creates an invitation to a workspace, they must be a current admin of that workspace.
- Rationale: An invitation grants membership.
- Components: CMP-2, CMP-3 · Threats: TH-1 · Objectives: OBJ-1
- Decision: approved · Source: Dana Okafor, 2026-11-30
- Implementation: implemented · Evidence: EV-1
- Verification: passed · Evidence: EV-2
- Verification criteria: Given a member who isn't an admin, when they create an invitation, then it's refused.

### REQ-2 Removing an admin revokes their invitations

- Guarantee: When an admin is removed from a workspace, their pending invitations to that workspace must be permanently invalidated, even if the admin is added back later.
- Rationale: Removing a compromised admin must cut off every path they set up to rejoin.
- Components: CMP-2, CMP-3 · Threats: TH-1 · Objectives: OBJ-2
- Decision: approved · Source: Dana Okafor, 2026-11-30
- Implementation: implemented · Evidence: EV-3, EV-5
- Verification: passed · Evidence: EV-4
- Verification criteria: Given an admin with a pending invitation, when the admin is removed and the invitee accepts, then acceptance fails. Invitations from admins who stay still work.

### REQ-3 Invitations work once and expire

- Guarantee: An invitation can be accepted at most once, and never more than 7 days after it was created.
- Rationale: A token should grant exactly the access the admin intended, for a limited time.
- Components: CMP-2 · Threats: TH-2 · Objectives: OBJ-1
- Decision: approved · Source: Dana Okafor, 2026-11-30
- Implementation: implemented · Evidence: EV-5
- Verification: passed · Evidence: EV-6
- Verification criteria: Given an accepted or expired invitation, when anyone accepts it, then acceptance fails.

### REQ-4 Invitations grant only the member role

- Guarantee: Accepting an invitation must grant the `member` role and never `admin`.
- Rationale: Admin rights should come only from an admin's explicit role change.
- Components: CMP-2 · Threats: TH-3 · Objectives: OBJ-1
- Decision: approved · Source: Dana Okafor, 2026-11-30
- Implementation: implemented · Evidence: EV-7
- Verification: unverified · Evidence: none
- Verification criteria: Given any invitation, when it's accepted, then the new membership's role is `member`.

### REQ-5 Demoting an admin revokes their invitations

- Guarantee: When an admin is demoted, their pending invitations to that workspace must be permanently invalidated, as when they're removed.
- Rationale: Demoting and then removing an admin must not keep invitations that removal alone would cut off.
- Components: CMP-3 · Threats: TH-1 · Objectives: OBJ-2
- Decision: approved · Source: Dana Okafor, 2026-12-10, answering Q-3
- Implementation: missing · Evidence: EV-8
- Verification: unverified · Evidence: none
- Verification criteria: Given an admin with a pending invitation, when the admin is demoted and the invitee accepts, then acceptance fails.

## Assumptions

- ASM-1 The email provider delivers each invitation link only to its recipient and doesn't expose it elsewhere. Source: EV-10, EV-11. Confidence: medium. Requirements that depend on it: REQ-2, REQ-3. If wrong: anyone who can read provider data can join workspaces. Decision: approved · Source: Dana Okafor, 2026-11-30
- ASM-2 The session cookie is signed with a secret kept out of this repository, so callers can't choose their own user ID. Source: EV-12. Confidence: low. Requirements that depend on it: all. If wrong: anyone can act as any user. Decision: proposed

## Open questions

- Q-1 Should only the account whose email was invited be able to accept an invitation? Related: TH-5, AST-2. Owner: Dana Okafor. Status: open. Dana (2026-12-10): leaning yes, but support says some customers invite a work alias and accept with a personal account. Checking with support before deciding.
- Q-2 Where is the session secret configured, and who rotates it? Related: ASM-2. Owner: unknown. Status: open
- Q-3 Should demoting an admin revoke their pending invitations? Related: TH-1. Owner: Dana Okafor. Status: answered by REQ-5

## Accepted risks

- RISK-1 TH-4: invitation tokens appear in nginx access logs because they're in the URL path. Rationale: Logs are readable only by the platform team and kept for 30 days, and moving the token out of the path would break links already sent. Decided by: Dana Okafor, 2026-11-30. Review by: 2027-05-30. Compensating controls: 30-day log retention (EV-9), restricted log access.

## References and provenance

| ID | Claim | Source | Label | Revision |
|---|---|---|---|---|
| EV-1 | `create_invitation` calls `require_admin` before inserting | `app/invitations.py` `create_invitation` | observed | {{APP_COMMIT}} |
| EV-2 | `test_member_cannot_invite` passed | `tests/test_invitations.py`, `python -m pytest` | observed | {{APP_COMMIT}} |
| EV-3 | `remove_member` calls `revoke_pending_invitations` when the removed user is an admin | `app/members.py` `remove_member` | observed | {{APP_COMMIT}} |
| EV-4 | `test_removing_admin_revokes_their_invitations` passed | `tests/test_invitations.py`, `python -m pytest` | observed | {{APP_COMMIT}} |
| EV-5 | `accept_invitation` rejects unknown, accepted, revoked and expired tokens | `app/invitations.py` `accept_invitation` | observed | {{APP_COMMIT}} |
| EV-6 | `test_invitation_can_be_accepted_once` and `test_expired_invitation_is_rejected` passed | `tests/test_invitations.py`, `python -m pytest` | observed | {{APP_COMMIT}} |
| EV-7 | `accept_invitation` inserts the role `member` as a literal | `app/invitations.py` `accept_invitation` | observed | {{APP_COMMIT}} |
| EV-8 | `change_role` updates the role without revoking invitations | `app/members.py` `change_role` | observed | {{APP_COMMIT}} |
| EV-9 | nginx logs request paths and keeps logs for 30 days | `docs/deployment.md` | documented | {{APP_COMMIT}} |
| EV-10 | The app gives the email provider only the recipient address and the link | `docs/deployment.md`, `app/web.py` `invite` | documented | {{APP_COMMIT}} |
| EV-11 | The provider account is restricted to the platform team | Dana Okafor | confirmed | 2026-11-30 |
| EV-12 | `app/web.py` reads `user_id` from the Flask session and sets no secret key | `app/web.py` `current_user_id` | observed | {{APP_COMMIT}} |
