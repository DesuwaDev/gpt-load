set -u
docker inspect --format 'image={{.Config.Image}} status={{.State.Status}} started={{.State.StartedAt}} health={{if .State.Health}}{{.State.Health.Status}}{{end}}' gpt-load
curl --silent --show-error --max-time 5 --output /dev/null --write-out 'local_health_http=%{http_code}\n' http://127.0.0.1:3001/health
docker logs --since 5m --tail 100 gpt-load 2>&1 | grep -E 'startup.ready|panic|fatal|BAD_GATEWAY|observation|server started|error_code' | tail -n 25
