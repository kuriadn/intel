#!/usr/bin/env bash
# Expand shared Let's Encrypt cert fayvad.com with ai.fayvad.com (keeps all existing SANs).
#
# Prerequisites:
#   1. DNS A/AAAA for ai.fayvad.com → this host
#   2. Nginx vhost for ai.fayvad.com (deploy/nginx-ai-8022.conf.snippet in fayvad-production)
#   3. nginx -t && systemctl reload nginx
#
# Usage: sudo bash deploy/certbot-expand-ai.sh
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CERT_NAME="${CERT_NAME:-fayvad.com}"
CERT_PATH="/etc/letsencrypt/live/${CERT_NAME}/fullchain.pem"
NEW_NAME=ai.fayvad.com

cd "$REPO_ROOT"

echo "Testing nginx…"
nginx -t
systemctl reload nginx

if ! test -f "$CERT_PATH"; then
  echo "Certificate not found at $CERT_PATH" >&2
  exit 1
fi

mapfile -t EXISTING < <(
  openssl x509 -in "$CERT_PATH" -noout -text \
    | grep -oE 'DNS:[^,]+' | sed 's/DNS://' | sort -u
)

if printf '%s\n' "${EXISTING[@]}" | grep -qx "$NEW_NAME"; then
  echo "$NEW_NAME already on certificate $CERT_NAME — nothing to do."
  exit 0
fi

declare -A SEEN=()
DOMAINS=()
for d in "${EXISTING[@]}" "$NEW_NAME"; do
  [[ -z "$d" ]] && continue
  [[ "$d" == "f-kadiri.fayvad.com" ]] && continue
  [[ "$d" == "www.f-kadiri.fayvad.com" ]] && continue
  [[ -n "${SEEN[$d]:-}" ]] && continue
  SEEN[$d]=1
  DOMAINS+=("$d")
done

echo "Expanding cert ${CERT_NAME} (${#DOMAINS[@]} names, incl. ${NEW_NAME})…"
CERTBOT_ARGS=()
for d in "${DOMAINS[@]}"; do
  CERTBOT_ARGS+=(-d "$d")
done

certbot certonly --nginx --cert-name "$CERT_NAME" --expand "${CERTBOT_ARGS[@]}"

nginx -t
systemctl reload nginx

echo ""
echo "Verify SAN:"
openssl x509 -in "$CERT_PATH" -noout -text | grep -oE 'DNS:[^,]+' | grep -F "$NEW_NAME" || true
echo ""
echo "Smoke test:"
curl -sk "https://${NEW_NAME}/api/v1/health/" || true
echo ""