# V61 — Human Leads Archive Recovery

This release fixes historical Human Leads under-counting without changing the current Lead Pool or PM review workflow.

## What changed

- Reconstructs archived Human Leads using lead ID, canonical NGO name, and official website domain.
- Recognises legacy source metadata from `source_tag`, `source_type`, `source_mix`, task background, shortlisting comments, referral fields, and Google Form markers.
- Includes older rows that retained `send_for_shortlisting=TRUE` or approval metadata even when `ranking_status` was never backfilled.
- Links Human Lead Pool rows to old PM tasks even when the task lost its `lead_id` or source fields.
- Backfills referral tasks that pre-date or no longer exist in the Lead Pool.
- Adds `archive_basis` and a reconstruction summary for auditability.
- Preserves the V60 explicit Final Ranking selection behaviour.
