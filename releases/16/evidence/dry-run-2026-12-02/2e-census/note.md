Row 2e read-only census, Wed 2 Dec ~07:28Z (diagnostic; no claim, no pod, no spend).
- Helper: scripts/qualification/runpod_check.py at astrid-dev main; runpod-lifecycle 0.3.1.dev0 (copy /home/user/codex/q23/runpod-lifecycle-pinned; Agent pins 9f88ef76 — not verified identical).
- Route: HTTPS_PROXY=http://127.0.0.1:41465 (live platform proxy this boot; /root/.ccr/README.md says 33817: stale), CA /root/.ccr/ca-bundle.crt.
- Guard 1: with the ambient env the helper exits 2 UNAPPROVED_PROVIDER_ENDPOINT (lowercase https_proxy/no_proxy aliases; NO_PROXY contains '*'). Fix: env -i with only HTTPS_PROXY, NO_PROXY=localhost,127.0.0.1, SSL_CERT_FILE, REQUESTS_CA_BUNDLE, NODE_EXTRA_CA_CERTS, QUALIFIER_APPROVED_*.
- Guards then pass. census --go exits 2 LIFECYCLE_ERROR; cause (key redacted): RunPod REST listing HTTP 401 "Subject token is invalid or expired".
- Result: failing (the supplied RunPod key is rejected, 401). Needs a valid key from the owner before Thu 08:00Z; GraphQL host itself is reachable through the proxy.
