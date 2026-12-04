set -eu
mkdir -p /root/gpt-load/.oauth-diag
chmod 700 /root/gpt-load/.oauth-diag
docker tag sha256:c100137e26e77976918cb3358df747ea90bdee47e8d53ec3906f118703a599ad gpt-load:before-oauth-diag-467bfc8
cat > /root/gpt-load/.oauth-diag/Dockerfile <<'EOF'
FROM gpt-load:before-oauth-diag-467bfc8
COPY --chmod=0755 gpt-load /app/gpt-load
EOF
cat > /root/gpt-load/.oauth-diag/compose.override.yml <<'EOF'
services:
  gpt-load:
    image: gpt-load:oauth-diag-467bfc8
    pull_policy: never
EOF
docker image inspect --format '{{.Id}}' gpt-load:before-oauth-diag-467bfc8
