docker logs --since 5m gpt-load 2>&1 | grep -E 'gemini_cli.authorization_failed|operation=complete_credential_authorization|operation=credential_stage_oauth_callback|startup.ready' | tail -n 12
docker inspect --format '{{.State.Status}} {{if .State.Health}}{{.State.Health.Status}}{{end}}' gpt-load
