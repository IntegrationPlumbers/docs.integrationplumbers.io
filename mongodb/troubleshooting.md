---
title: Troubleshooting
nav_order: 12
---

# Troubleshooting

What goes wrong, what it looks like, and what to change.

## Replica set: no member rows with a custom monitoring role {#no-member-rows}

**Symptom.** A replica-set or config-server target is Up, but the `mongodb_replset_member` group has no rows at all, for any member, and reports one collection error per poll reading:

```
mongodb_replset_member: serverStatus on <host:port> was refused (Unauthorized, code 13): the monitoring user lacks the serverStatus privilege action on the cluster resource of that member - grant role ipMonitor (clusterMonitor holds it) on every member
```

The command in the message can also be `getParameter` or `replSetGetStatus`; the host is the first member that refused. When the set-level read itself is refused (below), the error is the driver's own Unauthorized message instead.

**Cause.** The monitoring user's role lacks a privilege action the group needs on the cluster resource. The group reads `replSetGetStatus` and `replSetGetConfig` through the set, then each data-bearing member over its own direct connection: `serverStatus`, `getParameter` (`featureCompatibilityVersion`) and `replSetGetStatus`. A code 13 (Unauthorized) on any of these reads, on any one member, fails the whole group: no row for any member, only the error. This is deliberate (a 13 is never turned into a blank value): most groups fail the same way when their core read is refused. What differs is that this group fails on any one member's read, and that it is stricter than the reads made optional on purpose, which blank columns instead:

| Group | A code 13 on one of its reads |
|---|---|
| `mongodb_replset_member` | The group's error, no rows at all |
| `mongodb_query` (the `$currentOp` aggregate) | Its four columns are blank; the row ships; the self-check shows `inprog` in `privilege_missing` (from its own `connectionStatus`) |
| `mongodb_profiler` | That source (`getLog`, or one database's `system.profile`) is left out; the group errors only when both sources are refused |

So "no member rows" on a target that uses a custom role in place of `ipMonitor` or `clusterMonitor` means a missing privilege, not a connection problem: a member that cannot be reached, or that refuses authentication (code 18), keeps its row with `reachable` 0.

**Exception.** A member the set shows in STARTUP2 (initial sync) clones users before roles, so its code 13 is `reachable` 0 with one WARN in the agent log, not the group's error.

**Fix.** Grant `ipMonitor`, which holds `clusterMonitor` ([What each role grants](prerequisites.md#what-each-role-grants)), or add the action the message names (`serverStatus`, `getParameter`, `replSetGetStatus`, `replSetGetConfig`) on `{ cluster: true }` to the custom role. Roles replicate within a replica set; on a sharded cluster create them on every shard set and on the config server set as well ([Run the role script](prerequisites.md#run-the-role-script)). The rows return on the next poll.

## Shard member: a code 13 that no role fixes {#shard-member-code-13}

**Symptom.** On a database target for a member of a shard replica set, MongoDB answers a command with code 13 (Unauthorized) and the message "You are connecting to a sharded cluster improperly by connecting directly to a shard", and the member's `shardingStatistics.unauthorizedDirectShardOps` counter rises. Where it shows:

- **Beta 24.1.9.4.0 / 13.5.9.2.0 on MongoDB 8.0 or later:** the database group's collection error every 5 minutes. Fixed in 24.1.9.5.0 / 13.5.9.3.0: upgrade, and the first collection after the agent upgrade clears the error.
- **Explain Plan On Demand against an 8.0+ shard member:** the job is refused and reports a missing role.
- **MongoDB 7.0.11 to 7.x:** no error, but the counter grows with every collection, by design.

All three are known limitation 14 of the [Open Beta notice](beta-pre-release.md#5-what-the-beta-covers-and-known-limitations).

**Cause.** This is not a missing privilege. From 8.0, in a cluster of two or more shards, MongoDB refuses an operation on a user database or collection sent straight to a shard member, whatever the user's roles, unless the user holds `directShardOperations`; from 7.0.11 it counts such operations. The sharded figures belong to the cluster target, which reads them through a `mongos`.

**Fix.** Do **not** grant `directShardOperations` to the monitoring account to silence it. The plug-in never needs it (the role script never grants it), and it lets the account operate on a shard behind the cluster's back. Upgrade a 24.1.9.4.0 / 13.5.9.2.0 beta to the current drop, keep the shard members' database targets ([Targets and properties: A sharded cluster](targets-and-properties.md#sharded-cluster)), and run Explain on a replica set or standalone target.

## Getting support {#support}

Send what you find to support during the beta: the [Open Beta notice, section 6](beta-pre-release.md#6-feedback-and-support-during-the-beta) says where, and what to include.
