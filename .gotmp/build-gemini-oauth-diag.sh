set -eu
cd /root/gpt-load/.oauth-diag
gzip -dc gpt-load.gz > gpt-load
printf '%s\n' '272a9d0bd24f1f34ddc33782fe8ebcf333099c6ebfe481111d46701dfd9ab7dc  gpt-load' | sha256sum -c -
docker build -q -t gpt-load:oauth-diag-467bfc8 .
