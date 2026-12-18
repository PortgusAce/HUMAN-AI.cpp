# 02 Plan

Continue from the Spec and Tasks within the scope agreed in Discuss. Fill in implementation details independently. Revisit disagreements that affect the experience, scope, or a key trade-off.

## Delivery and changes

- Explain what the user will be able to do, how to verify it, what can run in parallel, and who depends on whom. For work across modules, aim for one end-to-end flow the user can try early.
- Split independently deliverable outcomes into [tasks](../workspace/tasks.md). Keep routine steps in the same ticket. Check coverage against the features (F) and acceptance criteria (AC) in scope. Assign responsibility for verifying the experience across tickets.
- When work diverges from the plan, [sync changes](../workspace/changes.md) to the affected records. In milestone summaries, distinguish implemented work, accepted work, and work awaiting rechecks.

## Sessions and roles

Use one task graph whether the user opens sessions, a session delegates work, or an external tool schedules it. No lead session is required. Any session can discuss or plan without taking ownership. Before editing shared files or interfaces, agree on who can change what and who receives the result.

A session can cover several roles and a role can span sessions. `owner` identifies the role, `scope` can describe its boundaries, and `session_id` identifies the session that claimed the ticket. Temporary delegation preserves the original claim. Sessions delivering independent tickets claim their own.

## Starting work

Once implementation is authorized, claim tasks within that scope and prioritize resuming your own claims. Leave tickets unclaimed when only discussing, planning, or dispatching work.

1. Prioritize tickets the user names. Otherwise take the first unclaimed `ready` task for your role in graph order. Prerequisites must be implemented or accepted. Resolve pending changes on the task and its dependency chain first. If nothing qualifies, explain the blocker and stay within your role.
2. Claim through the shared graph. If the claim fails, check the latest state. Separate repository copies must use the same record of claims.
3. At handoff, leave results, blockers, and the next step. Clear the claim when the original session explicitly releases it and return the ticket to `ready` when another session can take over. If the original session cannot resume, get explicit user authorization for the handoff. A closed window or missing ID alone does not release a claim.
