from datetime import datetime, timezone


class Forbidden(Exception):
    pass


def role_of(conn, workspace_id, user_id):
    row = conn.execute(
        "SELECT role FROM memberships WHERE workspace_id = ? AND user_id = ?",
        (workspace_id, user_id),
    ).fetchone()
    return row["role"] if row else None


def require_admin(conn, workspace_id, user_id):
    if role_of(conn, workspace_id, user_id) != "admin":
        raise Forbidden("admin role required")


def revoke_pending_invitations(conn, workspace_id, inviter_id):
    conn.execute(
        """UPDATE invitations SET revoked_at = ?
           WHERE workspace_id = ? AND invited_by = ?
             AND accepted_at IS NULL AND revoked_at IS NULL""",
        (datetime.now(timezone.utc).isoformat(), workspace_id, inviter_id),
    )


def remove_member(conn, actor_id, workspace_id, user_id):
    require_admin(conn, workspace_id, actor_id)
    with conn:
        if role_of(conn, workspace_id, user_id) == "admin":
            revoke_pending_invitations(conn, workspace_id, user_id)
        conn.execute(
            "DELETE FROM memberships WHERE workspace_id = ? AND user_id = ?",
            (workspace_id, user_id),
        )


def change_role(conn, actor_id, workspace_id, user_id, role):
    require_admin(conn, workspace_id, actor_id)
    with conn:
        conn.execute(
            "UPDATE memberships SET role = ? WHERE workspace_id = ? AND user_id = ?",
            (role, workspace_id, user_id),
        )
