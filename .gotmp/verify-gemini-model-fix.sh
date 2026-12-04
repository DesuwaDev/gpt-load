set -eu
chmod 755 /root/gpt-load/.oauth-diag/verify-model-selection
docker cp /root/gpt-load/.oauth-diag/verify-model-selection gpt-load:/tmp/verify-model-selection
docker exec gpt-load /tmp/verify-model-selection
docker inspect --format '{{.State.Status}} {{if .State.Health}}{{.State.Health.Status}}{{end}}' gpt-load
