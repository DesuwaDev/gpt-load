set -eu
cd /root/gpt-load/.oauth-diag
gzip -dc gpt-load-model-fix.gz > gpt-load-model-fix
printf '%s\n' '28a4adaf10de2a4901b8d5a54c81180811793ae3d58881a6e240d0071c2ec97d  gpt-load-model-fix' | sha256sum -c -
cat > Dockerfile.model-fix <<'EOF'
FROM gpt-load:before-oauth-diag-467bfc8
COPY --chmod=0755 gpt-load-model-fix /app/gpt-load
LABEL org.opencontainers.image.revision=0d9ca5e6209d684fb7f6e243ac42a21d949ab7c1
LABEL org.opencontainers.image.version=2.0.0-dev+0d9ca5e.hotfix
EOF
cat > compose.model-fix.yml <<'EOF'
services:
  gpt-load:
    image: gpt-load:model-fix-0d9ca5e
    pull_policy: never
EOF
docker build -q -f Dockerfile.model-fix -t gpt-load:model-fix-0d9ca5e .
docker run --rm --entrypoint /app/gpt-load gpt-load:model-fix-0d9ca5e version
