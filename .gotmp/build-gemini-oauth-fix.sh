set -eu
cd /root/gpt-load/.oauth-diag
gzip -dc gpt-load-fix.gz > gpt-load-fix
printf '%s\n' '3610e040e539ef578e21c7257fdaa2547d883528791667f10ef40e914fce6dfe  gpt-load-fix' | sha256sum -c -
cat > Dockerfile.fix <<'EOF'
FROM gpt-load:before-oauth-diag-467bfc8
COPY --chmod=0755 gpt-load-fix /app/gpt-load
LABEL org.opencontainers.image.revision=a4939f4195465753138eac6a1f9f97c258262577
LABEL org.opencontainers.image.version=2.0.0-dev+a4939f4.hotfix
EOF
cat > compose.fix.yml <<'EOF'
services:
  gpt-load:
    image: gpt-load:oauth-fix-a4939f4
    pull_policy: never
EOF
docker build -q -f Dockerfile.fix -t gpt-load:oauth-fix-a4939f4 .
