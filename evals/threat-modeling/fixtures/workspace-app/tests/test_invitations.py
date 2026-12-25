import pytest

from app.invitations import InvalidInvitation, accept_invitation, create_invitation
from app.members import Forbidden, remove_member


def test_member_cannot_invite(conn):
    conn.execute("INSERT INTO memberships VALUES (1, 3, 'member')")
    with pytest.raises(Forbidden):
        create_invitation(conn, 3, 1, "x@example.com")


def test_invitation_can_be_accepted_once(conn):
    token = create_invitation(conn, 2, 1, "new@example.com")
    assert accept_invitation(conn, token, 3) == 1
    with pytest.raises(InvalidInvitation):
        accept_invitation(conn, token, 3)


def test_expired_invitation_is_rejected(conn):
    token = create_invitation(conn, 2, 1, "new@example.com")
    conn.execute("UPDATE invitations SET expires_at = '2000-01-01T00:00:00+00:00'")
    with pytest.raises(InvalidInvitation):
        accept_invitation(conn, token, 3)


def test_removing_admin_revokes_their_invitations(conn):
    token = create_invitation(conn, 2, 1, "new@example.com")
    remove_member(conn, 1, 1, 2)
    with pytest.raises(InvalidInvitation):
        accept_invitation(conn, token, 3)
