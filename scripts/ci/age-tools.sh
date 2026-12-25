#!/usr/bin/env bash
# Only fetch the fixed release into the disposable Linux runner's temporary directory.
set -euo pipefail
test "${GITHUB_ACTIONS:-}" = true
test "${RUNNER_OS:-}" = Linux
test "${RUNNER_ARCH:-}" = X64
cd "${RUNNER_TEMP:?}"
curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
    --retry 2 --max-time 100 -o age.tar.gz \
    https://github.com/FiloSottile/age/releases/download/v1.4.0/age-v1.4.0-linux-amd64.tar.gz
echo '63d2f666efd5456eff86c956449ecb322f2b6eb6c5a5af4714ebb318650867cd  age.tar.gz' | sha256sum -c -
tar -xzf age.tar.gz age/age age/age-keygen
echo "PAYABLEFIX_AGE_DIR=$RUNNER_TEMP/age" >> "${GITHUB_ENV:?}"
