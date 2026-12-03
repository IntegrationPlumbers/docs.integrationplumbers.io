---
title: Prerequisites
nav_order: 4
---

# Prerequisites

What you need before you install the beta, the monitoring roles and user the plug-in reads with, and the least-privilege validation behind them.

## What you need {#what-you-need}

- **Enterprise Manager 24ai (24.1), Release Update 13 or later, and 13.5 (RU ≥ 22) while under Oracle support.** The beta was tested on 24ai Release Update 13, and smoke-tested on 13.5 Release Update 35. Use the OPAR built for your line ([Names used in this guide](index.md#names)). [Install and upgrade: Enterprise Manager 13.5](install-and-upgrade.md#em-13-5) has what differs on 13.5.
- **A Linux x86-64 Management Agent** that can reach every MongoDB host and port you will monitor. It can be remote from the MongoDB hosts.
- **The beta kit** ([Install and upgrade: the beta kit](install-and-upgrade.md#beta-kit)) and a beta licence key for `ip.em.xmgb`.
- **EM CLI**, logged in as an Enterprise Manager administrator who can import and deploy plug-ins and add targets.
- **The Management Repository SYS password**, for the OMS deploy.
- **MongoDB 7.0, 8.0 or 8.3, or Percona Server for MongoDB 8.0.** For a sharded cluster, at least one `mongos` the agent can reach.
- **A MongoDB user administrator** (a user with `userAdminAnyDatabase`) and `mongosh`, for the role script in [The monitoring roles and user](#monitoring-roles).
- **For TLS:** the CA bundle that signed your server certificates, as a PEM file on the agent host.

## Downloads {#downloads}

The role script, `create-roles.js` ([below](#run-the-role-script)), and the four beta monitoring templates, `ip_mongodb_monitoring_production_<type>_beta_v1.xml` ([Alerts and templates](alerts-and-templates.md)), are not in the release: download them here. So is the threshold carry-over helper for the move to general availability ([Install and upgrade: Beta to GA](install-and-upgrade.md#beta-to-ga)).

- [create-roles.js](downloads/create-roles.js): the monitoring roles and the monitoring user.
- [ip_mongodb_monitoring_production_database_beta_v1.xml](downloads/ip_mongodb_monitoring_production_database_beta_v1.xml): the Production template for MongoDB Database (Beta).
- [ip_mongodb_monitoring_production_replica_set_beta_v1.xml](downloads/ip_mongodb_monitoring_production_replica_set_beta_v1.xml): the Production template for MongoDB Replica Set (Beta).
- [ip_mongodb_monitoring_production_config_server_rs_beta_v1.xml](downloads/ip_mongodb_monitoring_production_config_server_rs_beta_v1.xml): the Production template for MongoDB Config Server Replica Set (Beta).
- [ip_mongodb_monitoring_production_sharded_cluster_beta_v1.xml](downloads/ip_mongodb_monitoring_production_sharded_cluster_beta_v1.xml): the Production template for MongoDB Sharded Cluster (Beta).
- [threshold-carryover.py](downloads/threshold-carryover.py): the beta-to-GA threshold carry-over helper, version 1.1.2, sha256 `f86015a25f007ceb68057ef5034fb64f1e4b25792e7c24f29ceb33a9df95eb57`.

## The monitoring roles and user {#monitoring-roles}

The plug-in needs one MongoDB account that holds the `ipMonitor` role. Two more roles are opt-in. The role script, `create-roles.js` (a [download](#downloads)), creates all three roles and the user.

### What each role grants {#what-each-role-grants}

| Role | Grants | Needed for |
|---|---|---|
| `ipMonitor` | MongoDB's built-in `clusterMonitor`, plus `listCollections`, `listIndexes` and `planCacheRead` on every database | Everything the beta collects |
| `ipMonitorExplain` (opt-in) | MongoDB's built-in `readAnyDatabase` | Explain Plan On Demand. It lets the monitoring user read every document in every user database: grant it only where that is acceptable |
| `ipMonitorCompliance` (opt-in) | `viewUser`, `viewRole` and `getClusterParameter` on the cluster, and `viewRole` on every database | Compliance rule 6 (users granted `root` or `__system`) and the users snapshot. It reads user and role definitions, never documents |

`clusterMonitor` can read the `local` and `config` databases and every database's profiler collection. The plug-in reads only the oplog's first and last timestamps from `local`, and keeps only redacted query shapes from the profiler ([Open Beta notice, section 8](beta-pre-release.md#8-what-the-plug-in-does-with-your-data)). It never asks for `directShardOperations`. The [least-privilege validation](#least-privilege) lists every command the plug-in sends and the role that allows it, on MongoDB 7.0, 8.0, 8.3 and Percona Server 8.0.

The role script creates these three roles exactly as the table gives them. The least-privilege validation shows that every command the plug-in sends to a `mongod` succeeds under `clusterMonitor` alone.

### Run the role script {#run-the-role-script}

Run it once against the **primary** of each deployment, as the user administrator:

```
mongosh "mongodb://<primary host>:<port>/admin" --username <user administrator> \
  --authenticationDatabase admin --file create-roles.js
```

`mongosh` asks for the user administrator's password, then the script asks for the monitoring user's password, twice. Neither password is a command-line argument or an environment variable, and neither reaches your shell history. Add your usual `mongosh` TLS options (for example `--tls --tlsCAFile <CA bundle>`) for a deployment that requires TLS.

**The monitoring user can have any name.** The script names it `oem_monitor` unless you set `MONITOR_USER` on the same command, and the plug-in reads the user from the monitoring credential ([The monitoring credential](targets-and-properties.md#monitoring-credential)), so any name works. This guide uses `oem_monitor` throughout:

```
MONITOR_USER=<name> mongosh "mongodb://<primary host>:<port>/admin" --username <user administrator> \
  --authenticationDatabase admin --file create-roles.js
```

The script is safe to run again: it changes only what differs, and prints what it did (`created role ipMonitor`, `role ipMonitor unchanged`, `created user oem_monitor with ipMonitor` and so on). For a user that already exists, press Enter at the password prompt to keep its password.

Where to run it:

| Topology | Run it against |
|---|---|
| Standalone | the server |
| Replica set | the primary, once; the roles and user replicate to every member |
| Sharded cluster | a `mongos`, **and** the primary of every shard replica set, **and** the primary of the config server replica set |

**Why a sharded cluster needs it on every set:** a user created through `mongos` is stored on the config servers only. The plug-in also connects directly to each shard member, and there it authenticates against that shard's own `admin` database, so each shard needs its own copy of the roles and the user.

**Before you run it, know what it does:**

- It creates the monitoring user with `ipMonitor` only, and with SCRAM-SHA-256 only. It creates no other user.
- If the user already exists, it grants `ipMonitor` when the user lacks it, and sets the password you enter when it differs from the stored one. It never revokes a role: it names any role the user holds besides `ipMonitor`, `ipMonitorExplain` and `ipMonitorCompliance`, with the statement that revokes it, and leaves that to you.
- It creates both opt-in roles and grants neither ([The opt-in roles](#opt-in-roles)).

### The opt-in roles {#opt-in-roles}

The script creates both opt-in roles but grants neither. Grant each only where you want its feature.

**For Explain Plan On Demand,** grant `ipMonitorExplain` on each standalone server or replica set:

```
db.getSiblingDB("admin").grantRolesToUser("<monitoring user>", [{role: "ipMonitorExplain", db: "admin"}])
```

The Queries page shows this statement, and the statement that creates the role, when the role is missing. Explain also needs a host credential in Enterprise Manager ([The Explain host credential](targets-and-properties.md#explain-host-credential)).

**For compliance rule 6,** grant `ipMonitorCompliance` the same way, with `ipMonitorCompliance` as the role. On a sharded cluster, grant it to the shard-local monitoring user on each shard's own primary as well, since a user created through `mongos` does not exist there. Without the role, rule 6 reads `NOT_EVALUATED_PRIVILEGE` and never passes silently.

**If you created `ipMonitorCompliance` with an earlier drop,** check that it grants `viewRole` on every database as well as on the cluster, or rule 6 reads `NOT_EVALUATED_PRIVILEGE` wherever a user holds a custom role. Re-running the role script brings it up to date; the [release notes](whats-new.md#drop-24-1-9-4-0) give the `updateRole` statement.

### Check the privileges {#check-the-privileges}

Once a database target collects ([Add the targets](targets-and-properties.md#add-targets)), open its **Monitoring Readiness** page. It lists every privilege action the plug-in needs, with what each one feeds, and gives the grant statement for any that is missing.

## Least-privilege validation {#least-privilege}

Every command the collector issues, per version and role. The matrix below was last run in our lab on 2026-11-19, re-running the whole matrix on the same servers and users, adding the two `$currentOp` forms a command audit found and filling the `explain` row. It was first run on 2026-11-04 and extended through 2026-11-10 with `usersInfo`, `getClusterParameter`, `getDefaultRWConcern`, `getCmdLineOpts`, the oplog reads, `hostInfo`, `dbStats`, the `$indexStats` aggregation, the `$currentOp` aggregation in three forms, the `config.settings` and `config.collections` finds, and `killCursors`. The command list is the one the collector issues; a test fails the build when the two drift, and holds the `$currentOp` option sets of the check script equal to the collector's.

Users: `oem_monitor` holds `ipMonitor` (clusterMonitor plus listCollections, listIndexes and planCacheRead on every database); `oem_reduced` holds `clusterMonitor` only. Both were created by the lab's role script. The user database is `lpcheck` (one collection), with the custom role `lpProbe` that no matrix user holds; the lab's set-up script creates both as admin.

| Command | Database | Serves | Role the spec attributes it to | MongoDB 7.0.45 (standalone)<br>`oem_monitor` (ipMonitor) | MongoDB 7.0.45 (standalone)<br>`oem_reduced` (clusterMonitor only) | MongoDB 8.0.34 (standalone)<br>`oem_monitor` (ipMonitor) | MongoDB 8.0.34 (standalone)<br>`oem_reduced` (clusterMonitor only) | MongoDB 8.3.13 (standalone)<br>`oem_monitor` (ipMonitor) | MongoDB 8.3.13 (standalone)<br>`oem_reduced` (clusterMonitor only) | Percona Server for MongoDB 8.0.34-15 (standalone)<br>`oem_monitor` (ipMonitor) | Percona Server for MongoDB 8.0.34-15 (standalone)<br>`oem_reduced` (clusterMonitor only) | MongoDB 8.0.34 (rs0 primary)<br>`oem_monitor` (ipMonitor) | MongoDB 8.0.34 (rs0 primary)<br>`oem_reduced` (clusterMonitor only) | MongoDB 8.0.34 (mongos)<br>`oem_monitor` (ipMonitor) | MongoDB 8.0.34 (sh1 primary)<br>`oem_monitor` (ipMonitor) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `hello` | `admin` | Response, self-check, discovery | none (any authenticated user) | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `buildInfo` | `admin` | version, edition, self-check | none | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `serverStatus` | `admin` | every serverStatus group, self-check probe | clusterMonitor | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `hostInfo` | `admin` | host memory size and cgroup limit (mongodb_memory) | clusterMonitor | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `getParameter` | `admin` | featureCompatibilityVersion and ttlMonitorEnabled (self-check) | clusterMonitor | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `connectionStatus` | `admin` | the privilege matrix (self-check) | none | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `getLog` | `admin` | the log ring counter (self-check); slow-op lines (mongodb_profiler) | clusterMonitor | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `listDatabases` | `admin` | namespace enumeration | clusterMonitor | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `profile` | `lpcheck` | profiler level / slowms / sampleRate (self-check); profiling level per database (mongodb_profiler; mongodb_database's profiler columns, META_VER 3.3; profile -1 only) | clusterMonitor (profile -1 is a read) | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `dbStats` | `lpcheck` | database data, storage, index and filesystem sizes (mongodb_database) | clusterMonitor (dbStats) | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | Unauthorized (13) |
| `find` | `lpcheck.system.profile` | slow operations from system.profile at profiling level >= 1 (mongodb_profiler) | clusterMonitor (find on system.profile; checked 2026-11-09: oem_reduced reads it) | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `killCursors` | `lpcheck` | closes the cursor a cut same-millisecond system.profile read leaves open (mongodb_profiler), and on admin the cursor a capped operation list leaves open (mongodb_current_ops) | none (a user may always kill its own cursor) | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `listCollections` | `lpcheck` | namespace enumeration (nameOnly, authorizedCollections); the Queryable Encryption check of the profiler (full listCollections action) | any user on its own collections; the listCollections action in ipMonitor for full metadata | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | Unauthorized (13) |
| `aggregate` `$collStats` | `lpcheck` | per-collection storage, latency and query statistics (mongodb_collection) | clusterMonitor (collStats) | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | NamespaceNotFound (26) | Unauthorized (13) |
| `aggregate` `$indexStats` | `lpcheck` | per-index usage statistics (mongodb_index) | clusterMonitor (indexStats) | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | Unauthorized (13) |
| `explain` | `lpcheck` | Explain Plan On Demand, queryPlanner by default (mongodb_explain, the explain job only; Function #7) | opt-in ipMonitorExplain (readAnyDatabase: the explained command's own privilege) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) |
| `aggregate` `$currentOp` | `admin` | running index builds, {allUsers, idleConnections} (mongodb_index) | clusterMonitor (inprog) | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `aggregate` `$currentOp (idleSessions: false)` | `admin` | connections by client, {allUsers, idleConnections, idleSessions: false} (mongodb_connection_clients) | clusterMonitor (inprog) | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | — | ok |
| `aggregate` `$currentOp (idleConnections: false, localOps: false)` | `admin` | long-running operations, {allUsers, idleConnections: false, localOps: false} (mongodb_query) | clusterMonitor (inprog) | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | — | ok |
| `aggregate` `$currentOp (idleConnections: false, idleSessions: false, localOps: false)` | `admin` | the operation list, {allUsers, idleConnections: false, idleSessions: false, localOps: false} (mongodb_current_ops, REALTIME_ONLY) | clusterMonitor (inprog) | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | — | ok |
| `getCmdLineOpts` | `admin` | authorization, keyfile, TLS, audit, bindIp and port (mongodb_config_security snapshot) | clusterMonitor | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| `getClusterParameter` | `admin` | defaultMaxTimeMS readOperations, 8.0+ (mongodb_config_security snapshot) | opt-in ipMonitorCompliance (getClusterParameter) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) |
| `usersInfo` | `admin` | users, roles and mechanisms for all databases (mongodb_config_users and users summary snapshots) | opt-in ipMonitorCompliance (viewUser) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) | Unauthorized (13) |
| `rolesInfo` | `admin` | custom roles the users hold, with their inherited roles and privileges (rule 6: root through any role; mongodb_config_users and users summary snapshots) | opt-in ipMonitorCompliance (viewRole on every database; checked on the fixture role lpProbe, which no matrix user holds) | not run | not run | not run | not run | not run | not run | not run | not run | not run | not run | not run | not run |
| `shardingState` | `admin` | is this mongod a shard member (mongodb_collection skip on 8.0+, self-check) | clusterMonitor | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | — | ok |
| `replSetGetStatus` | `admin` | replica-set groups, discovery | clusterMonitor | — | — | — | — | — | — | — | — | ok | ok | — | ok |
| `replSetGetConfig` | `admin` | hidden members and arbiters (discovery) | clusterMonitor | — | — | — | — | — | — | — | — | ok | ok | — | ok |
| `getDefaultRWConcern` | `admin` | cluster default write concern (mongodb_config_replset snapshot) | clusterMonitor | — | — | — | — | — | — | — | — | ok | ok | — | Location51301 (51301) |
| `find` | `local.oplog.rs` | oldest and newest oplog.rs entry, the oplog window (mongodb_config_replset snapshot) | clusterMonitor (read on local) | — | — | — | — | — | — | — | — | ok | ok | — | ok |
| `aggregate` `$collStats` | `local` | $collStats storageStats of oplog.rs, oplog size and use (mongodb_config_replset snapshot) | clusterMonitor (collStats on local) | — | — | — | — | — | — | — | — | ok | ok | — | ok |
| `aggregate` `$currentOp (localOps: false)` | `admin` | migrations in flight through the mongos, {allUsers, localOps: false} (mongodb_balancer) | clusterMonitor (inprog) | — | — | — | — | — | — | — | — | — | — | ok | — |
| `listShards` | `admin` | discovery through a mongos | clusterMonitor | — | — | — | — | — | — | — | — | — | — | ok | — |
| `getShardMap` | `admin` | the CSRS through a mongos (discovery) | clusterMonitor | — | — | — | — | — | — | — | — | — | — | ok | — |
| `find` | `config.shards` | config.shards (discovery) | clusterMonitor (read on config) | — | — | — | — | — | — | — | — | — | — | ok | — |
| `find` | `config.mongos` | config.mongos (discovery) | clusterMonitor (read on config) | — | — | — | — | — | — | — | — | — | — | ok | — |
| `find` | `config.version` | config.version (discovery) | clusterMonitor (read on config) | — | — | — | — | — | — | — | — | — | — | ok | — |
| `find` | `config.changelog` | config.changelog moveChunk events (mongodb_balancer) | clusterMonitor (read on config) | — | — | — | — | — | — | — | — | — | — | ok | — |
| `find` | `config.settings` | config.settings balancer document (mongodb_balancer) | clusterMonitor (read on config) | — | — | — | — | — | — | — | — | — | — | ok | — |
| `find` | `config.collections` | config.collections, the sharded collections (mongodb_sharding) | clusterMonitor (read on config) | — | — | — | — | — | — | — | — | — | — | ok | — |
| `count` | `config.chunks` | config.chunks and jumbo chunk counts (mongodb_sharding) | clusterMonitor (read on config) | — | — | — | — | — | — | — | — | — | — | ok | — |
| `balancerStatus` | `admin` | balancer state (mongodb_balancer) | clusterMonitor | — | — | — | — | — | — | — | — | — | — | ok | — |
| `aggregate` `$shardedDataDistribution` | `admin` | orphaned documents per sharded collection (mongodb_sharding) | clusterMonitor (shardedDataDistribution) | — | — | — | — | — | — | — | — | — | — | ok | — |

### Reading the matrix {#reading-the-matrix}

- **`killCursors` answers `ok` for both users on every server** (run 2026-11-10): the profiler sends it only to close the cursor of a same-millisecond `system.profile` read that was cut, and mongodb_current_ops sends it on `admin` when its capped `$currentOp` list leaves a cursor open; either way a cursor the monitoring user opened itself, which MongoDB lets any user kill without a role. On the `mongod` columns no database's `system.profile` held a document (profiling is off there), so the check's read left no cursor open and the id went to `cursorsNotFound`; the `ok` proves the command is accepted, and the own-cursor kill itself was shown through the `mongos`, where the router keeps the cursor open and `oem_monitor` killed it (`cursorsKilled` 1 on `admin`, `config` and `shardlab`).
- **No group the beta cut ships needs more than `ipMonitor`**, and every command the collector sends to a `mongod` succeeds with `clusterMonitor` alone on 7.0, 8.0, 8.3, Percona 8.0 and the rs0 primary: `listCollections` with `nameOnly` and `authorizedCollections: true` lists what the user may see, `$collStats`, `$indexStats` and `dbStats` are covered by clusterMonitor's `collStats`, `indexStats` and `dbStats`, and `$currentOp` with `allUsers` and `idleConnections` by its `inprog`. The three actions `ipMonitor` adds (`listCollections` for full metadata, `listIndexes`, `planCacheRead`) serve the index and plan-cache groups that follow the beta cut; the self-check already requires them and reports a `clusterMonitor`-only user as `privilege_missing listCollections,listIndexes,planCacheRead` with the grant as its remediation.
- **`rolesInfo` is not in a matrix run yet:** the collector added it after the 2026-11-19 run, for rule 6's role graph (custom roles the users hold, with `showPrivileges`), and sends it only after `usersInfo` succeeded and only when a user holds a role that is not built in. The check script now runs it on `lpProbe@lpcheck`, a role on a non-admin database that no matrix user holds, created as admin by the lab's set-up script (a user may always read the roles it holds, so a held role would prove nothing); an answer without that role is recorded as `FixtureMissing`, not `ok`. The next matrix run fills the row. Expected: `Unauthorized (13)` under `ipMonitor` and `clusterMonitor`, and under an `ipMonitorCompliance` created before 2026-11-23 (viewRole on the cluster resource only; lab-proven), where the collector reports `users_status = NOT_EVALUATED_PRIVILEGE_VIEWROLE`; `ok` with the current definition (viewRole on every database).
- **Two commands are opt-in by design:** `usersInfo` (the users snapshot) and `getClusterParameter` (the security snapshot's cluster-wide `defaultMaxTimeMS`) read `Unauthorized (13)` under `ipMonitor` and `clusterMonitor` on every server above, and the collector reports `users_status = NOT_EVALUATED_PRIVILEGE` and a null `default_max_time_ms_read` there; granting `ipMonitorCompliance` (`viewUser`, `viewRole`, `getClusterParameter`) to the monitoring user turns both to `ok` (proven in our lab). `explain` (Function #7, the explain job only, never a scheduled collection) needs the opt-in `ipMonitorExplain` (`readAnyDatabase`): explain needs the privilege of the command it plans, and `ipMonitor` grants no `find` on user collections. The job itself also needs the target's "MongoDB Host Credentials (explain job)" preferred credential (the set `MongoDBHostCreds`, META_VER 3.4), whose run-as can read the plug-in on the agent. The `explain` row, first run on 2026-11-19, reads `Unauthorized (13)` under `ipMonitor` and `clusterMonitor` on every server, as expected; the matrix grants no opt-in role, so the `ok` under `ipMonitorExplain` is shown by the explain job's own lab run.
- **`$currentOp` runs in five forms, each its own row** (a command audit found the two `idleConnections: false` forms missing here). mongodb_index sends `{allUsers, idleConnections}`, mongodb_connection_clients adds `idleSessions: false`, mongodb_query's long-running operations send `{allUsers, idleConnections: false, localOps: false}`, the REALTIME_ONLY mongodb_current_ops adds `idleSessions: false` to that, and mongodb_balancer sends `{allUsers, localOps: false}` through the mongos. All need only clusterMonitor's `inprog`, and every run above is `ok`, `oem_reduced` included. The check script sends the `$currentOp` stage with `$limit 1`; the stages the groups add after it (`$match`, `$group`, `$sort`, `$limit`, `$project`) need no privilege of their own; the command audit holds any other stage after a row's first stage (`$out`, `$merge` or another) outside this report.
- **Driver-issued commands are not rows:** the Java driver sends `endSessions` on `admin` when the collector closes its client, once per collector run, to end the server sessions it opened. Ending its own sessions needs no privilege. The test that holds this matrix to the collector reads the commands the collector sends itself, so it cannot see this one; the command audit shows it on every collector run (236 of 236). The SCRAM exchange is logged as `authenticate`, not as a command.
- **The server's own read under `getDefaultRWConcern`** (the set and cluster command audit): answering `getDefaultRWConcern`, the server reads `config.settings`' `ReadWriteConcernDefaults` document as the calling user, and the audit log shows that `find` next to the command, once per `getDefaultRWConcern` (2 of 2 on the `p0` primary and 2 of 2 on the CSRS member). It is the `config.settings` row's command on another document, and it answered `ok` (result 0) under `ipMonitor` on both; the collector does not send it, so it is not a row of its own. That audit observed every replica-set row under the replica-set and config-server target types and every sharded-cluster row through the mongos (`config.shards` in a by-hand run of the collector's discovery), with no command outside this report.
- `getDefaultRWConcern` answers on a replica-set primary and is refused with `Location51301` on a shard member reached directly (it must be read through the mongos there); the replica-set configuration snapshot leaves its three columns null on a shard set and the oplog columns stand.
- The `Unauthorized (13)` cells in the sh1 (8.0 shard member) column for `dbStats`, `listCollections` and the user-database aggregates are MongoDB 8.0's refusal of a direct operation on a shard member, not a role gap: the plug-in skips user namespaces and databases there, and the sharded figures come from the cluster target through the `mongos`.
- **The `mongos` and sh1 columns were run as `oem_monitor` (`ipMonitor`) only:** the sharded lab stack has no `oem_reduced` user (the attempt reads `Authentication failed`). So the mongos-only rows (`listShards`, `getShardMap`, the `config.*` finds including `config.settings` and `config.collections`, the `config.chunks` count, `balancerStatus`, `$shardedDataDistribution` and `$currentOp (localOps: false)`) are validated under `ipMonitor`, not under `clusterMonitor` alone; their Role column is the spec's attribution (read on `config`, `inprog`, `shardedDataDistribution`), and `ipMonitor` adds nothing that touches them (only `listCollections`, `listIndexes` and `planCacheRead`).
- The `mongos` column is the cluster user through the router: `$collStats` on the check database is `NamespaceNotFound` there because the database does not exist on the cluster, not a privilege result; the per-collection group targets a `mongod`.
- The replica-set commands ran on the rs0 primary only; the standalone versions have no set.
