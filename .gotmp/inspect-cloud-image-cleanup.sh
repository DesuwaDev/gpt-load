set -eu
cd /root/gpt-load
printf 'deployment\n'
docker inspect --format 'image={{.Config.Image}} id={{.Image}} state={{.State.Status}} restarts={{.RestartCount}} health={{if .State.Health}}{{.State.Health.Status}}{{end}} compose_files={{index .Config.Labels "com.docker.compose.project.config_files"}}' gpt-load
docker inspect --format '{{range .Mounts}}mount={{.Source}} -> {{.Destination}}{{println}}{{end}}' gpt-load
docker compose -f /root/gpt-load/docker-compose.yml config --images
printf 'temporary_artifacts\n'
if [ -d /root/gpt-load/.oauth-diag ]; then
 find /root/gpt-load/.oauth-diag -maxdepth 1 -type f -printf '%f %s bytes\n' | sort
fi
printf 'local_hotfix_images\n'
docker image ls --filter reference='gpt-load:*' --format '{{.Repository}}:{{.Tag}} {{.ID}}'
printf 'local_health\n'
curl --fail --silent --show-error --max-time 5 --output /dev/null --write-out 'health=%{http_code}\n' http://127.0.0.1:3001/health
curl --fail --silent --show-error --max-time 5 --output /dev/null --write-out 'ui=%{http_code}\n' http://127.0.0.1:3001/
