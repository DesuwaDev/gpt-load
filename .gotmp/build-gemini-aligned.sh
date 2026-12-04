set -eu
cd /root/gpt-load/.oauth-diag
gzip -dc gpt-load-aligned.gz > gpt-load-aligned
printf '%s\n' '9fe2dc733779ed59bcf7d4ded87c2e9f15b47d1b69c2c8f3f3f732dd947004f5  gpt-load-aligned' | sha256sum -c -
cat > Dockerfile.aligned <<'EOF'
FROM gpt-load:before-oauth-diag-467bfc8
COPY --chmod=0755 gpt-load-aligned /app/gpt-load
LABEL org.opencontainers.image.revision=ff3052b27a4c14e2352485d9a000e951fb1fa78a
LABEL org.opencontainers.image.version=2.0.0-dev+ff3052b.hotfix
EOF
cat > compose.aligned.yml <<'EOF'
services:
  gpt-load:
    image: gpt-load:aligned-ff3052b
    pull_policy: never
EOF
docker build -q -f Dockerfile.aligned -t gpt-load:aligned-ff3052b .
docker run --rm --entrypoint /app/gpt-load gpt-load:aligned-ff3052b version
