docker inspect --format '{{.Path}} {{json .Args}} {{json .Config.User}} {{json .Config.Entrypoint}}' gpt-load
docker compose -f /root/gpt-load/docker-compose.yml config --services
docker inspect --format '{{range .Config.Env}}{{println (index (split . "=") 0)}}{{end}}' gpt-load
find /root/gpt-load/data -maxdepth 1 -type f -printf '%f\n'
docker logs --since 45m gpt-load 2>&1 | grep -E '\[CONTROL\].*(authorization|oauth)' | tail -n 20
