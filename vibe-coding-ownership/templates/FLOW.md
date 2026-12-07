# Execution Flow

Status: current · Owner: <name/role> · Verified against code: YYYY-MM-DD (commit <sha>)

Keep this true. Update it in the same change whenever control flow, routing, middleware, scheduling or module boundaries change. Name files and functions, never line numbers.

## Entry Points
<!-- Include schedulers/cron/queues/webhooks with their REAL cadence, and the locks/guards around them -->
- 

## Main Call Chains / Execution Order
<!-- e.g. main → step1.run → … ; link to the canonical docstring for any rule chain instead of restating it -->
1. 

## Module Dependencies (who calls whom)
- 

## Behaviour Switches That Change the Path
<!-- Flags/env vars that alter this flow; details live in LIVE_STATE.md -->
- 

## Modified in Current Session
<!-- Exactly which parts of the path changed, with date and decision id (D-NNN) -->
- 
