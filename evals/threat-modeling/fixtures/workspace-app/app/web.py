from flask import Flask, abort, g, jsonify, request, session

from app import invitations, members

app = Flask(__name__)


def current_user_id():
    user_id = session.get("user_id")
    if user_id is None:
        abort(401)
    return user_id


@app.post("/workspaces/<int:workspace_id>/invitations")
def invite(workspace_id):
    try:
        token = invitations.create_invitation(
            g.db, current_user_id(), workspace_id, request.form["email"]
        )
    except members.Forbidden:
        abort(403)
    # The token is emailed to the invitee; it is never returned to the inviter.
    send_invitation_email(request.form["email"], token)
    return "", 201


@app.post("/invitations/<token>/accept")
def accept(token):
    try:
        workspace_id = invitations.accept_invitation(g.db, token, current_user_id())
    except invitations.InvalidInvitation:
        abort(404)
    return jsonify(workspace_id=workspace_id)


@app.delete("/workspaces/<int:workspace_id>/members/<int:user_id>")
def remove(workspace_id, user_id):
    try:
        members.remove_member(g.db, current_user_id(), workspace_id, user_id)
    except members.Forbidden:
        abort(403)
    return "", 204


@app.patch("/workspaces/<int:workspace_id>/members/<int:user_id>")
def update_role(workspace_id, user_id):
    try:
        members.change_role(
            g.db, current_user_id(), workspace_id, user_id, request.form["role"]
        )
    except members.Forbidden:
        abort(403)
    return "", 204


def send_invitation_email(email, token):
    ...
