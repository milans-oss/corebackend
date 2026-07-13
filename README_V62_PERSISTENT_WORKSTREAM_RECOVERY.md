# DFP 2.0 Core Backend V62 — Persistent Workstream Recovery

This build prevents a wrong or missing `RUNS_DIR` from silently replacing the historical PM workstream with the bundled three-task demo scaffold.

## Recovery behaviour

- Checks the configured `RUNS_DIR` and common Railway volume paths before creating defaults.
- Prefers the directory containing the strongest existing PM workstream state.
- If a demo scaffold already exists, restores a stronger historical `workstream_data.json` from another mounted candidate path.
- Backs up the demo file before restoring historical state.
- Never replaces a real active workstream with a weaker/default file.
- Adds `GET /storage/diagnostics` and storage fields to `GET /health`.
- Adds `GET /storage/workstream-diagnostics` with PM-level task/submission counts.
- Adds admin-protected `POST /storage/recover-workstream` to copy the historical workstream from an older backend service or an inline JSON payload.

## Remote recovery

If the historical PM data is still served by an older backend service, call:

```json
POST /storage/recover-workstream
{
  "password": "<ADMIN_PASSWORD>",
  "source_base_url": "https://old-backend-production.up.railway.app"
}
```

The endpoint fetches `/workstream` from the old backend, validates it, backs up the current scaffold, and restores the stronger historical state.

## Correct Railway core configuration

- `DFP2_SERVICE_ROLE=core`
- `RUNS_DIR=/data/runs`
- Existing volume mounted so `/data/runs/workstream_data.json` is visible to the core service.

A volume attached to another Railway service is not directly readable. Use the remote recovery endpoint above or attach/copy the original volume.
