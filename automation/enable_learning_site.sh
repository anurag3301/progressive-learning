#!/bin/bash
# Final step for https://learning.anurag3301.dev:8443 on the VPS (run once, after the DNS
# A record for learning.anurag3301.dev points at this server). Mirrors notify.anurag3301.dev:
#  - certbot webroot cert (port 80 is served by webserver-redirect, which answers
#    /.well-known/acme-challenge for any host), deploy hook copies it for Caddy
#  - appends the staged site block /etc/caddy/learning.caddy.pending (basic auth +
#    reverse_proxy 127.0.0.1:8377) to the Caddyfile, validates, reloads
# The main site on :443 (gunicorn) is not touched. Login password: ~/.pl_learning_password
set -euo pipefail
D=learning.anurag3301.dev
IP=$(curl -s -4 ifconfig.me)
getent hosts "$D" | grep -q "$IP" || { echo "DNS: $D does not resolve to $IP yet"; exit 1; }

if [ ! -d /etc/letsencrypt/live/$D ]; then
  sudo certbot certonly --non-interactive --agree-tos --keep-until-expiring \
      --webroot -w /home/anurag/anurag3301.dev/home/public -d "$D" \
      --deploy-hook /usr/local/sbin/caddy-cert-hook-learning.sh
fi
sudo /usr/local/sbin/caddy-cert-hook-learning.sh || true   # make sure certs are in place

if ! grep -q "$D" /etc/caddy/Caddyfile; then
  sudo cp /etc/caddy/Caddyfile /etc/caddy/Caddyfile.bak-learning
  sudo sh -c "cat /etc/caddy/learning.caddy.pending >> /etc/caddy/Caddyfile"
fi
if ! sudo caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile >/dev/null 2>&1; then
  echo "Caddyfile invalid; restoring backup"
  sudo cp /etc/caddy/Caddyfile.bak-learning /etc/caddy/Caddyfile
  exit 1
fi
sudo systemctl restart caddy   # admin is off in this Caddyfile, so reload cannot work
sleep 2
echo -n "unauthenticated: "; curl -s -o /dev/null -w "%{http_code}\n" "https://$D:8443/"
echo -n "with login:      "; curl -s -o /dev/null -w "%{http_code}\n" -u "anurag:$(cat ~/.pl_learning_password)" "https://$D:8443/api/library"
