import pytest

from app.db import connect


@pytest.fixture
def conn():
    conn = connect()
    conn.executemany(
        "INSERT INTO users (id, email) VALUES (?, ?)",
        [(1, "owner@example.com"), (2, "admin@example.com"), (3, "new@example.com")],
    )
    conn.execute("INSERT INTO workspaces (id, name) VALUES (1, 'Acme')")
    conn.executemany(
        "INSERT INTO memberships (workspace_id, user_id, role) VALUES (1, ?, 'admin')",
        [(1,), (2,)],
    )
    return conn
