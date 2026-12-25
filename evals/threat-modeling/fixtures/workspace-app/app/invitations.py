import secrets
from datetime import datetime, timedelta, timezone

from app.members import require_admin

INVITATION_TTL = timedelta(days=7)


class InvalidInvitation(Exception):
    pass


def create_invitation(conn, actor_id, workspace_id, email):
    require_admin(conn, workspace_id, actor_id)
    token = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + INVITATION_TTL
    with conn:
        conn.execute(
            """INSERT INTO invitations (token, workspace_id, email, invited_by, expires_at)
               VALUES (?, ?, ?, ?, ?)""",
            (token, workspace_id, email.lower(), actor_id, expires_at.isoformat()),
        )
    return token


def accept_invitation(conn, token, user_id):
    invitation = conn.execute(
        "SELECT * FROM invitations WHERE token = ?", (token,)
    ).fetchone()
    if invitation is None:
        raise InvalidInvitation("unknown token")
    if invitation["accepted_at"] or invitation["revoked_at"]:
        raise InvalidInvitation("invitation is no longer valid")
    if datetime.fromisoformat(invitation["expires_at"]) < datetime.now(timezone.utc):
        raise InvalidInvitation("invitation has expired")

    now = datetime.now(timezone.utc).isoformat()
    with conn:
        conn.execute(
            "UPDATE invitations SET accepted_at = ? WHERE id = ?",
            (now, invitation["id"]),
        )
        conn.execute(
            "INSERT INTO memberships (workspace_id, user_id, role) VALUES (?, ?, 'member')",
            (invitation["workspace_id"], user_id),
        )
    return invitation["workspace_id"]
