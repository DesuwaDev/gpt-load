docker image inspect --format '{{index .Config.Labels "org.opencontainers.image.revision"}}' ghcr.io/desuwadev/gpt-load:latest
docker inspect --format '{{range .Mounts}}{{println .Source "->" .Destination}}{{end}}' gpt-load
docker inspect --format '{{index .Config.Labels "com.docker.compose.project.working_dir"}} {{index .Config.Labels "com.docker.compose.project.config_files"}}' gpt-load
docker logs --since 60m gpt-load 2>&1 | grep -Ei 'authorization|oauth|callback|version|project_required' | sed -E 's/((code|state|access_token|refresh_token|client_secret|token)=)[^ &"]+/\1[REDACTED]/g' | tail -n 90
command -v sqlite3
command -v uv
uname -m
