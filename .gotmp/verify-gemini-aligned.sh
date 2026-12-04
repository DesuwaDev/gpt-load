set -eu
chmod 755 /root/gpt-load/.oauth-diag/verify-gemini-alignment
docker cp /root/gpt-load/.oauth-diag/verify-gemini-alignment gpt-load:/tmp/verify-gemini-alignment
docker exec gpt-load /tmp/verify-gemini-alignment
docker inspect --format '{{.State.Status}} {{if .State.Health}}{{.State.Health.Status}}{{end}}' gpt-load
