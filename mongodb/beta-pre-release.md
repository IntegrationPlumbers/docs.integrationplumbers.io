---
title: Open Beta notice
nav_order: 2.5
---

# MongoDB Plug-in for Oracle Enterprise Manager — Open Beta

**Pre-release notice and terms of use. Please read before installing.**

| | |
|---|---|
| Product | Integration Plumbers MongoDB Plug-in for Oracle Enterprise Manager |
| Release | Open Beta: plug-in `ip.em.xmgb`, in two editions built from one source: `24.1.9.<n>.0` for Enterprise Manager 24ai (24.1) and `13.5.9.<n>.0` for Enterprise Manager 13.5. The current drop is 24.1.9.5.0 and 13.5.9.3.0, which replaces the first drop, 24.1.9.4.0 and 13.5.9.2.0, and upgrades it in place. The exact build is in the release's `<version>_ip.em.xmgb_2000_0.opar.build-info.txt` |
| Beta period | From 2 December 2026 until general availability. Beta licence keys expire on 2 March 2027, 90 days after the start, and can be reissued if general availability comes later |
| Intended use | Evaluation in non-production Enterprise Manager environments |
| Reference | [Getting started](getting-started.md): from importing the plug-in to the first collecting target |

Many of us run MongoDB beside Oracle and watch it from a second console, or not at all. This beta brings MongoDB into the Enterprise Manager you already use, so the same people, templates, incident rules and notifications cover both.

**The short version:** this is a read-only beta of the MongoDB plug-in for Enterprise Manager 24ai and 13.5. It monitors standalone servers, replica sets, config server replica sets and sharded clusters through one least-privilege monitoring account, with no host agent on the MongoDB servers. It is for evaluation outside production, it is supported on a best-effort basis, and moving from it to general availability is a clean install.

This notice has eight sections: what the release is (1), the terms you accept by installing (2), what you need before you start (3), how to install (4), what the beta covers and what it does not (5), how to reach us (6), how licensing works during the beta (7), and what the plug-in does with your data (8).

**Related documents.** This notice links to the release notes ([What's new](whats-new.md)), the [least-privilege validation](prerequisites.md#least-privilege) and the [troubleshooting](troubleshooting.md) page. The install steps start at [Getting started](getting-started.md).

## 1. What this release is

This is a **pre-release build** of the plug-in, made available so that you can run it against real MongoDB estates, judge it critically, and tell us what you find before general availability. Its metric groups, alerts, compliance rules and console pages have been deployed and exercised in our lab on Enterprise Manager 24ai, and smoke-tested on Enterprise Manager 13.5. What a beta cannot have yet is the breadth of validation that only other people's environments provide.

The beta is a **separate plug-in from the general-availability (GA) release**, by design:

| | Open Beta | General availability |
|---|---|---|
| Plug-in ID | `ip.em.xmgb` | `ip.em.xmgo` |
| Target types | `ip_mongodb_database_beta`, `ip_mongodb_replica_set_beta`, `ip_mongodb_config_server_rs_beta`, `ip_mongodb_sharded_cluster_beta`, shown as *MongoDB Database (Beta)* and so on | `ip_mongodb_database`, `ip_mongodb_replica_set`, `ip_mongodb_config_server_rs`, `ip_mongodb_sharded_cluster` |
| Versions | `24.1.9.<n>.0` (Enterprise Manager 24ai) and `13.5.9.<n>.0` (Enterprise Manager 13.5); n = beta drop | `24.1.<n>.<lab>.0` (Enterprise Manager 24ai) and `13.5.<n>.<lab>.0` (Enterprise Manager 13.5) |
| Licence keys | Issued for `ip.em.xmgb` | Issued for `ip.em.xmgo` |

- **Beta to beta:** later beta drops upgrade in place and keep your targets, their credentials and their history. This was verified in our lab from drop 24.1.9.2.0 to 24.1.9.3.0, and from 24.1.9.3.0 to 24.1.9.4.0 and 13.5.9.1.0 to 13.5.9.2.0.
- **Beta to GA is a clean install.** GA is a different plug-in with different target types. Nothing the beta created in your Management Repository carries into GA: not the targets, metric history, incidents or thresholds you tuned. A beta install remains identifiable as such in any audit. Plan the GA rollout as a fresh deployment alongside, then retire the beta. To copy the thresholds you changed, the release notes describe a threshold export and import ([Beta to GA: carry your thresholds](install-and-upgrade.md#beta-to-ga)). The export and the import were run in our lab on 2 December 2026, carrying a changed threshold from a beta target to its GA twin.

## 2. Terms of use — installing means you accept

> **Integration Plumbers MongoDB Plug-in for Oracle Enterprise Manager — Open Beta**
>
> This is a pre-release (beta) build provided for evaluation. **By installing, deploying or using it you accept the following:**
>
> 1. **Not for production.** Deploy it to a non-production Enterprise Manager and monitor non-critical MongoDB servers. Do not use it for production monitoring, for compliance-of-record, or as the basis for operational decisions about production systems until the general-availability release.
> 2. **No warranty and no service level.** The software is provided "as is". There is no guarantee of availability, accuracy, fitness for a particular purpose, response time or resolution. Integration Plumbers is not liable for loss, damage or cost arising from its use during the beta.
> 3. **Behaviour may change.** Metric names, collection intervals, default thresholds, compliance rules and console pages may change between beta drops and before GA. Changes that need action on your side are recorded in the [release notes](whats-new.md).
> 4. **Support is best effort.** Findings go to **helpdesk@integrationplumbers.io** — every email opens a ticket you can follow in the [customer portal](https://integrationplumbers.zohodesk.com/portal/en/home) — and are handled on a best-effort basis during business days, not through a production support queue (section 6).
> 5. **Licensed for the beta only.** Beta licence keys are issued for the beta plug-in, expire on 2 March 2027 unless reissued, and do not license the GA release. The plug-in reads the key locally on the agent host; it sends nothing outside your Enterprise Manager installation.
> 6. **Your environment, your data.** You are responsible for the credentials you grant the plug-in (a read-only monitoring account is all it needs — [Prerequisites: the monitoring roles and user](prerequisites.md#monitoring-roles)) and for the systems you point it at.
>
> If you do not accept these terms, do not install the software.

## 3. Before you install

- **Enterprise Manager 24ai (24.1), Release Update 13 or later, and 13.5 (RU ≥ 22) while under Oracle support.** Each line has its own OPAR: `24.1.9.<n>.0_ip.em.xmgb_2000_0.opar` for 24ai and `13.5.9.<n>.0_ip.em.xmgb_2000_0.opar` for 13.5. A 13.5 OMS refuses the 24ai OPAR; install the OPAR built for your line. The beta was tested on 24ai Release Update 13, and smoke-tested on 13.5 Release Update 35.
- **A Linux x86-64 Management Agent** with network reach to each MongoDB server's port. The agent can be remote from the MongoDB hosts; nothing is installed on them.
- **MongoDB 7.0, 8.0 or 8.3, or Percona Server for MongoDB 8.0**, as a standalone server, a replica set, or a sharded cluster with at least one `mongos` the agent can reach. Section 5 shows what has been tested. MongoDB Atlas Dedicated clusters (M10 and above) are an experimental part of the beta, by connection string, and untested in it.
- **A monitoring account** on each deployment holding the `ipMonitor` role. [Prerequisites: the monitoring roles and user](prerequisites.md#monitoring-roles) has the role script and the two opt-in roles.
- **A beta licence key** for `ip.em.xmgb`, from your Integration Plumbers contact. You receive one key, and it covers all of your targets.

## 4. Installing the beta

The install pages, starting at [Getting started](getting-started.md), walk through every step for a standalone server, a replica set and a sharded cluster. In brief:

1. Import the OPAR, then deploy it to the Oracle Management Service (OMS) and to each agent that will monitor MongoDB.
2. Create the `ipMonitor` role and the monitoring user on each deployment.
3. Add the targets, with the monitoring credential and the licence key.
4. Optionally import and apply the Production monitoring templates, and associate the compliance standards.
5. Check that each target reads Up, and that each database target's License metric reads `Active`.

**Moving between beta drops:** import the new drop and deploy it to the OMS and then to every agent. Targets and their history are kept. When a drop appends columns to a metric group, restart the OMS once after both deploys; the [release notes](whats-new.md) say which drops need it.

**Removing the beta:** see [Install and upgrade: uninstall](install-and-upgrade.md#uninstall).

## 5. What the beta covers, and known limitations

### Tested configurations

Everything below was tested on Enterprise Manager 24ai Release Update 13, in our lab. A cell that reads "Not tested" means exactly that: the plug-in is meant to work there, but we have no evidence yet.

| MongoDB | Standalone | Replica set | Sharded cluster |
|---|---|---|---|
| 7.0 (Community) | Tested: every command the plug-in sends | Tested: a monitored rolling upgrade from 7.0 to 8.0 | Not tested |
| 8.0 (Community) | Tested: collection, licensing, time to first metric, every command | Tested: a primary, a secondary, a hidden member and an arbiter; failover and fault drills; a TLS set, with x.509 on its members' database targets | Tested: two shards, a three-member config server replica set and two `mongos`; the config-server majority drill |
| 8.3 (Community) | Tested: every command the plug-in sends | Not tested | Not tested |
| Percona Server 8.0 | Tested: every command; Kerberos (GSSAPI) from a lab host | Tested: read-only audit of every command the plug-in sends | Tested: read-only audit through `mongos` |
| MongoDB Atlas (M10 and above) | — | Not tested | Not tested |

MongoDB 9.0 is tracked but not in the tested set. MongoDB Enterprise was not run in the lab; Percona Server's audit log stands in for it in the beta, and Enterprise is evaluated as part of the general-availability work. Atlas is untested in the beta: testing on an M10 cluster is part of the general-availability work too.

### What is in the beta

| Area | In the beta |
|---|---|
| Target types | MongoDB Database (every member role, including hidden members and arbiters), MongoDB Replica Set, MongoDB Config Server Replica Set, MongoDB Sharded Cluster (read-only, through a `mongos` connection) |
| Metrics | 106 metric rows plus the monitoring self-check. Most node and replica-set metrics are collected every minute; per-database and per-collection statistics every 5 minutes, per-index statistics every 15, with a default cap of 200 collections per node |
| Alerts | 37 default alerts on, with documented or vendor-practice thresholds; 7 more are collected with thresholds not set, for you to arm |
| Monitoring templates | The Production template, one per target type, shipped beside the plug-in (not inside it) |
| Console pages | Overview, High Availability, Queries and Indexes, plus Sessions, Monitoring Readiness and License Info |
| Functions, all read-only | Replica-Set Health Check, Current Operations Viewer, Slow Query Analyzer (works with the profiler off), Explain Plan On Demand, Unused / Redundant Index Report, Connection Inspector, Index Build Monitor |
| Compliance | Rules 1 to 6: authentication enforced, TLS, audit logging (edition-aware), oplog window at least 24 hours, profiler not left at level 2, and no users granted `root` or `__system` |
| Security | One monitoring account with `ipMonitor`; SCRAM-SHA-256 and SCRAM-SHA-1, MONGODB-X509, and Kerberos (GSSAPI) from the agent user's ticket cache; TLS with a PEM CA bundle and hostname verification on |

### What is not in the beta

- **Write and control actions:** Kill Op, ending a session, aborting an index build, oplog resize and the other functions that change a deployment. Every beta function only reads.
- **Backup status** and the functions outside the GA cut.
- **On sharded clusters:** per-database, per-collection and per-index statistics on shard members, balancer control, Explain and the index report. Topology, balancer state, ranges, jumbo ranges, orphans and `mongos` liveness are in.
- **Targets:** a separate `mongos` target and the Atlas API project target.
- **Pages:** the Storage & WiredTiger and Sharding pages. Their metrics are collected and alertable in the beta.
- **Alerts:** 14 of the 51 default alerts are off; 7 of those are not collected at all in the beta.
- **Compliance:** rule 7 (balancer windows), rule 12 (feature compatibility version matches the binary; the "FCV behind binary" alert covers the same condition) and every rule after them.
- **The Non-Prod monitoring template.**
- **Authentication:** LDAP, OIDC and AWS; a Kerberos keytab property and credential type.
- **Platforms:** Windows agents, Kubernetes declared-topology mode, MongoDB 9.0 and Percona Server 7.0 or 8.3.
- **Agent-side automatic discovery** of local `mongod` and `mongos` processes. You add each target yourself.

### Known limitations

1. **Explain works only for Enterprise Manager users who set the host credential.** Explain Plan On Demand runs as an Enterprise Manager job under the `MongoDBHostCreds` preferred credential, which is per Enterprise Manager user. Set it with emcli, not on the console's preferred-credential page, which did not save it in our lab. Only SYSMAN has been tested. See [Targets and properties: the Explain host credential](targets-and-properties.md#explain-host-credential).
2. **`ipMonitorExplain` lets the monitoring account read every document.** Explain needs the privilege of the command it plans, so the opt-in role reads every document in every user database. Grant it only where that is acceptable.
3. **After an upgrade that appends columns, restart the OMS once.** Until it restarts, the appended columns stay blank and a condition on them has nothing to evaluate; one drop's configuration snapshot did not load at all. The deploy reports success either way. The [release notes](whats-new.md) list each such drop.
4. **Compliance standards are not enabled automatically.** A new target has no compliance result until you associate a standard with it.
5. **Some groups stay empty when there is nothing to report.** The profiler group has no rows where no database is profiled and the slow-operation log has no entries; the connection-clients group has none where no client other than the plug-in is connected.
6. **The Slow Query Analyzer can undercount on busy nodes.** With the profiler off it reads MongoDB's log ring, which holds the latest 1,024 events. The self-check reports when the ring overflowed.
7. **Index usage counts reset when a `mongod` restarts.** The Unused / Redundant Index Report treats an index as unjudged until its count is older than the window.
8. **Use the hostnames MongoDB itself advertises.** Members must be reachable by the names in their replica set configuration; Kubernetes members that are not are unsupported in the beta.
9. **The beta monitoring templates are not yet proven by import.** The GA templates were imported and applied in our lab; the beta copies are generated from them and checked file by file, but have not been imported on an OMS yet. A GA and a beta template on one OMS has not been tried either.
10. **Kerberos from the agent is not yet proven end to end.** GSSAPI was proven from a lab host's ticket cache; the agent-side ticket refresh on an Enterprise Manager agent host has not been run.
11. **Atlas is experimental and untested.** No Atlas connection has been made in our lab, and the install guide gives no Atlas steps for the beta ([Targets and properties: MongoDB Atlas](targets-and-properties.md#atlas)).
12. **Members link to their replica set or cluster once a day.** A container target picks up its member targets from a topology collection that runs when it is added and then daily, so a member added later can take up to 24 hours to appear under it.
13. **Query values are shown or hidden per target, not per user.** Values are hidden by default. One target property decides for everyone (section 8): the plug-in removes the values before Enterprise Manager stores the row, so once the property is set to 1, every Enterprise Manager user who can view that target sees the query values, including users with view rights only. Hiding them per user is not part of the beta. A user with only View rights on the target cannot change the property. To make the change reach the plug-in, an administrator needs Operator rights on the target and, as far as we can tell (not yet tested), at least View rights on the target's monitoring agent: in our lab, an Operator with no rights on the agent changed the value in Enterprise Manager's repository only, and the plug-in kept hiding values ([Targets and properties: the properties of each type](targets-and-properties.md#properties)).
14. **Database targets on shard members: the MongoDB 8.0+ collection error is fixed in 24.1.9.5.0 and 13.5.9.3.0; two cases remain.** On 24.1.9.4.0 and 13.5.9.2.0, a database target on a shard member of a MongoDB 8.0 or later cluster reported a collection error every 5 minutes (error code 13, "You are connecting to a sharded cluster improperly by connecting directly to a shard"), and each refusal added one to the member's `shardingStatistics.unauthorizedDirectShardOps` counter. From 24.1.9.5.0 and 13.5.9.3.0 the plug-in sends such a member no command that MongoDB refuses there, and the first collection after the agent upgrade clears the error. On such a member the database group's unattributed bytes now read blank, because the user databases' sizes cannot be read there ([What's new](whats-new.md#this-drop)). Keep the database targets on shard members, since the cluster's pages need them ([Targets and properties: A sharded cluster](targets-and-properties.md#sharded-cluster)). What remains:
    - **MongoDB 7.0.11 to 7.x:** a shard member counts the plug-in's per-database, per-collection and per-index reads in `unauthorizedDirectShardOps` and logs a warning, but does not refuse them, so on 7.x that counter grows with every collection while the target exists. The plug-in keeps those reads on 7.x on purpose: without them a 7.x sharded cluster would have no per-database, per-collection or per-index figures. We have not tested a 7.x sharded cluster in our lab; this comes from MongoDB's own behaviour. Expect the counter's growth in MongoDB's metrics. General availability revisits this.
    - **Explain on an 8.0+ shard member:** Explain Plan On Demand run against a shard member's database target is refused by MongoDB, which counts each run twice in `unauthorizedDirectShardOps`, and the job reports a missing role; no role the plug-in asks for lets it run there. Explain on sharded clusters is not in the beta (see [What is not in the beta](#what-is-not-in-the-beta)). Run Explain on a replica set or standalone target instead.

## 6. Feedback and support during the beta

The beta exists for your findings: bugs, metrics that look wrong or differ from what your previous tooling reported, thresholds that fire when they should not (or stay quiet when they should fire), console pages that render badly in your browser, unclear documentation. Send them to **helpdesk@integrationplumbers.io**; every email opens a ticket you can follow in the [customer portal](https://integrationplumbers.zohodesk.com/portal/en/home), or open the ticket there directly. Please include:

- the plug-in version (`emcli list_plugins_on_server`);
- your Enterprise Manager version and Release Update;
- the MongoDB version, edition (Community, Enterprise or Percona) and topology (standalone, replica set or sharded cluster);
- the target type, and the metric group or page involved;
- any deploy log, agent log or collection-error text, and the target's Monitoring Readiness page, which names any missing privilege and the role that grants it.

Support during the beta is **best effort, during business days, with no service level**: we read everything, fix what we can in a later drop, and tell you when we cannot. Findings feed directly into GA certification.

## 7. Licensing during the beta

Each **MongoDB Database (Beta)** target needs the beta licence key in its **MongoDB Database Plug-in Licence** credential. The plug-in checks the key on the agent host every 15 minutes and reports the result in the target's **License** metric and on its **License Info** page:

| Status | Meaning | Collection | What to do |
|---|---|---|---|
| `Active` | The key is genuine, issued for this plug-in and in date | Every group collects | Nothing |
| `Grace Period` | The key has expired but is inside its grace period | Every group collects; warning on the License metric | Request a new key |
| `Expired` | The key's expiry date and grace period have passed | Stopped | Request a new key |
| `License Required` | No key has been entered | Stopped | Enter your beta key in the licence credential |
| `Invalid Signature` | The key text was altered, or was issued for a different plug-in (a GA key on the beta reads this) | Stopped | Paste the key exactly as issued, and use the key issued for `ip.em.xmgb` |
| `Exceeded Limit` | A key limited to a number of targets is in use on more database targets than it allows | Reported (critical); collection continues | Ask for a key that covers your targets |

While collection is stopped, every metric group except Response and License reports a collection error that begins `Collection stopped by license status:` and names the status, and the License metric raises a critical alert. Availability monitoring continues, so the target reads Up rather than Down. Collection resumes at each group's next interval once a valid key is set.

The replica set, config server and sharded cluster types also carry a Plug-in Licence credential, but in this beta they have no License metric and do not check the key; their License Info pages show their member database targets. Each customer receives one beta key, which covers all of that customer's targets. A key limited to a number of targets needs the OMS host, port and an Enterprise Manager user on each database target, so that the plug-in can count them ([Targets and properties: licence key](targets-and-properties.md#licence-key)).

## 8. What the plug-in does with your data

- **It reads metadata and statistics, not your application data.** With `ipMonitor` the plug-in runs server-status, configuration, replication, sharding and storage-statistics commands. The role includes MongoDB's built-in `clusterMonitor`, which can also read the `local` and `config` databases and every database's profiler collection, so it could read oplog and profiler entries. The plug-in reads only the oplog's first and last timestamps, and keeps only the shape of each slow query from the profiler and the slow-operation log, with its values redacted by default. Every command it issues is listed, with the role that allows it, in the [least-privilege validation](prerequisites.md#least-privilege).
- **`ipMonitorExplain` is the exception.** This opt-in role lets the monitoring account read every document in every user database (section 5, limitation 2). Explain plans a query without running it unless you choose otherwise.
- **Query values are hidden by default.** The Slow Query Analyzer and the operation lists redact the values in queries. A target property turns them on (`ip_mongodb_database_beta_profiler_show_literals`, or `ip_mongodb_sharded_cluster_beta_show_literals` for a cluster's operation list). It applies to the target, not to a user: once it is set to 1, everyone who can view the target sees the values (section 5, limitation 13). A user with View rights only cannot change it; the change needs Operator rights on the target and, we expect, a privilege on its monitoring agent (limitation 13). On the database type, showing them also costs Enterprise Manager string history.
- **What it collects stays in Enterprise Manager.** The agent uploads metric values and configuration snapshots to your Management Repository, like any other Enterprise Manager target.
- **Credentials stay in Enterprise Manager's credential store.** The monitoring password, licence key, OMS password and TLS client-key password are Enterprise Manager credentials. The agent hands them to the collector on its standard input, never on a command line or in the environment.
- **A small state file per target stays on the agent host,** under `<agentStateDir>/ip_plugin/xmgb/state/`, readable by the agent user only. It holds facts the alerts need across polls: the last server version and feature compatibility version and when they changed, the last profiler entry read, and each replica set member's last applied position. An undeploy does not remove it ([Install and upgrade: uninstall](install-and-upgrade.md#uninstall)).
- **Network.** The agent connects to the MongoDB ports you configure, identifying itself with an application name that ends in `-MongoDB-Plugin`, so its sessions are easy to find in `$currentOp` and the audit log: match `appName` on that ending. For a limited licence key only, it also calls the OMS's own REST API to count the plug-in's database targets.
- **The licence key is checked on the agent host.** The check needs no outside service.

---

In short: the beta gives you MongoDB monitoring inside Enterprise Manager 24ai and 13.5 with one read-only account, for evaluation outside production. What you find in your estate shapes the GA release, and we would like to hear it. This notice covered what the release is, the terms, the prerequisites, the install outline, the scope and its limits, support, licensing and data handling; the install pages, starting at [Getting started](getting-started.md), have the steps.

*Open Beta build. Not for production monitoring or compliance-of-record. See section 2.*
