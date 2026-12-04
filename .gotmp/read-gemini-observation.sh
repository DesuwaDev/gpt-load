docker inspect --format '{{.Config.Image}} {{.State.Status}} {{if .State.Health}}{{.State.Health.Status}}{{end}}' gpt-load
docker logs --since 20m gpt-load 2>&1 | grep -E 'gemini_cli|observation|observe|refresh_credential|quota|account_info|startup.ready' | tail -n 35
