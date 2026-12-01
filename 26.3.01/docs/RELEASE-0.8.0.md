# 0.8.0 Dual SDK & reliability

- Preserve the 0.7.1 UI and native definitions; no migration or server-side security claim.
- Event projection ignores events whose JSON actor does not match server Created By. Old demo-identity events with mismatching creator are also excluded, not deleted. Export/inspect old history before upgrade. This is a client validation, not a permission boundary.
- Accumulate milliseconds across pause/skip and round only for display. Replaying historical events can change displayed durations. Early end retains elapsed time but does not count the active person as completed.
- Help projection follows unresolved help/blocker topics; reject nonboolean resolve state.
- Idle connected polling no more than once per 10 s; active or disconnected polling every 2 s. Full history replay and 5000-row cap remain; do not treat as production-ready.
- Separate SDK targets, same source and version, isolated generated build directories; 26.2.01 uses the existing Kanban Maven repository by default. No actual SDK build performed here.
- Known remaining issues: server authorization, person lookup, membership enforcement, transactionality, scalable snapshots, history paging.
