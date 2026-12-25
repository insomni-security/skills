# Deployment

Workspaces runs as a single Flask service behind nginx, which terminates TLS.
nginx writes an access log line, including the request path, for every request.
Logs are kept for 30 days.

Invitation emails go out through the transactional email provider. The app hands
the provider the recipient address and the invitation link, and nothing else.

There is one production environment. Staging uses a separate database with
synthetic data.
