set -eu
docker compose -f /root/gpt-load/docker-compose.yml -f /root/gpt-load/.oauth-diag/compose.model-fix.yml up -d --no-deps --timeout 60 gpt-load
for attempt in 1 2 3 4 5 6 7 8 9 10; do
  if curl --fail --silent --max-time 3 http://127.0.0.1:3001/health >/dev/null; then
    docker inspect --format '{{.Config.Image}} {{.State.Status}} {{if .State.Health}}{{.State.Health.Status}}{{end}} {{index .Config.Labels "org.opencontainers.image.revision"}}' gpt-load
    docker logs --tail 15 gpt-load 2>&1 | grep -E 'startup.ready|server started'
    exit 0
  fi
  sleep 2
done
exit 1
