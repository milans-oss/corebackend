# DFP 2.0 Core Backend V60 — Explicit Final Ranking Selection

## Fix

Final Ranking no longer mirrors every rated NGO automatically.

Only NGOs explicitly sent from Combined Review through `/ranking/final-selection` appear in:

- `/ranking/final-board`
- `/ranking/final-summary`
- Final Ranking editing controls
- Contact Tracker handoff from Final Ranking

This fixes the case where selecting one NGO rated 4 made all rating-4 NGOs appear in the same final tier.

## Persistence

Existing selections and overrides in `final_ranking_state.json` are preserved. No lead pool, workstream, Human Leads archive, undo/redo, or worker data is modified.
