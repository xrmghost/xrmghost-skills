#!/usr/bin/env bash
set -euo pipefail
# Gate-only attestation probe: wrapper and executed fixtures remain unchanged.
destination="$1"
mkdir -p "$destination"
curl --fail --silent --show-error --location \
  https://github.com/agent-ecosystem/skill-validator/releases/download/v1.5.6/skill-validator_1.5.6_linux_amd64.tar.gz \
  -o "$destination/validator.tar.gz"
echo "c97faee388056023c616e312927faffd07e028bcd76d799e42da612dad7972df  $destination/validator.tar.gz" | sha256sum --check
tar -xzf "$destination/validator.tar.gz" -C "$destination" skill-validator
