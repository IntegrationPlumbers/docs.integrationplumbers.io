---
title: Upgrade notes
nav_order: 4.5
---

# Upgrade Notes

Release notes for changes that need operator action beyond a routine deploy: 
security remediation, target metadata that has to be activated, breaking column
changes. One section per release, **newest first**.

Internal builds that were never shipped to a customer are not listed here.

## GA Update 1 (24.1.12.0.0 / 13.5.12.0.0, 2026-12-01)

**Why the number goes from 10 to 12.** GA is `24.1.10.0.0` / `13.5.10.0.0`. The `24.1.11.N.0` / `13.5.11.N.0` numbers were
internal builds that were never shipped, and an Enterprise Manager OMS never imports a version lower than one it has
already seen, so the release number sorts above all of them.

**GA to Update 1 upgrades in place.** Deploy as in user guide [3.4](install-and-upgrade.md#34-upgrading): import, deploy to the OMS, restart the OMS, then deploy to
every agent. Existing targets, properties, thresholds you changed and collected history carry forward, and no target is
re-created. Update 1 changes the metadata of every target type, so the agents need the new version as well as the server.

| Type | GA | Update 1 | Moves between them |
|---|---|---|---|
| `ip_mysql_database` | 3.4 | 4.4 | Server flavor column (3.5), license key credential set (3.6), plain-word counter labels (3.7), CA Certificate File and TLS verify (3.8), Response `Reason` (3.9), Security Accounts `IS_ROLE` and `VIA_ROLES` (4.0), time-based replication lag ([4.1](targets-and-properties.md#41-target-properties)), Collector Status ([4.2](targets-and-properties.md#42-add-a-target-manually)), index and schema advisor ([4.3](targets-and-properties.md#43-add-a-target-with-em-cli)), advisor totals ([4.4](targets-and-properties.md#44-autodiscovery)) |
| `ip_mysql_cluster` | 1.8 | 2.6 | Cluster Routers (1.9), TLS verify (2.0), Cluster Health ([2.1](prerequisites.md#21-enterprise-manager-and-agents)), Response `Reason` ([2.2](prerequisites.md#22-mysql-shell-for-cluster-and-clusterset-targets)), endpoint budget and Monitoring Readiness page ([2.3](prerequisites.md#23-network-and-ports)), `ASSESSMENT_FAILED` ([2.4](prerequisites.md#24-the-monitoring-user)), Group Replication flow control ([2.5](prerequisites.md#25-tls)), Collector Status ([2.6](prerequisites.md#26-unix-socket-connections)) |
| `ip_mysql_clusterset` | 1.7 | 2.7 | MySQL Shell once per collection (1.9; 1.8 was not released), health stale (2.0), ClusterSet Routers ([2.1](prerequisites.md#21-enterprise-manager-and-agents)), TLS verify ([2.2](prerequisites.md#22-mysql-shell-for-cluster-and-clusterset-targets)), cluster fault tolerance ([2.3](prerequisites.md#23-network-and-ports)), Response `Reason` ([2.4](prerequisites.md#24-the-monitoring-user)), time-based replication lag ([2.5](prerequisites.md#25-tls)), Collector Status ([2.6](prerequisites.md#26-unix-socket-connections)), Health Source Mode ([2.7](prerequisites.md#27-backup-tool-visibility)) |
| `ip_mysql_router` | new | 1.3 | new target type at 1.2; Collector Status ([1.3](index.md#13-supported-mysql-versions-and-platforms)) |
| Job type `ip_mysql_run_explain` | 1.4 | 1.5 | passes the CA Certificate File |

Two new credential sets ship: `MySQLDatabaseLicenseMonitoringCreds` and `MySQLRouterRestMonitoringCreds`. The entries below
say what each move changes. A column appended to an existing metric group, and a group appended to a type, show rows only
after the OMS restart, on every OMS that monitors the targets.

**Dashboards ship as separate files.** The MySQL Fleet and MySQL Patch Currency dashboards for Enterprise Manager 24ai are
two JSON files beside the 24ai OPAR (`mysql-fleet-dashboard.json`, `mysql-patch-currency-dashboard.json`), with the import
note `mysql-dashboards-IMPORT.md`. They are not part of the OPAR, and the plug-in upgrade does not install them. Import
each one through **Enterprise → Dashboards**. No 13.5 version is provided.

### A license key is valid through its printed expiration date

A key is now valid through the expiration date printed on it: that date is the last day the key works, and the key is
Expired from the next day. Previously the key stopped working on its printed date.

- **What changes.** A key that expires on 2026-12-15 is `Active` through the end of 2026-12-15 and `Expired` from 2026-12-16.
  The check compares calendar dates. A missing or unreadable expiration date is still treated as not valid.
- **Days Remaining on the last day.** `days_remaining` is 0 on the last good day while `status` is `Active` and `licensed` is 1.
  An expired, missing or unreadable key also reports 0, so read `status` and `licensed` to tell them apart. The License Info
  page shows "Expires today" for the Active case.
- **Alerts.** No threshold or alert definition changes. The `days_remaining` alert (warning below 30, critical below 7) is
  already raised on the last day, as before. The `licensed` alert still fires only once the status leaves `Active`, which is
  now one day later than it used to.
- **Time zone.** The date comparison uses the local date of the agent host, as before. A key therefore rolls over to Expired at
  midnight on the agent host's clock, not at a fixed time worldwide.
- **No action needed.** The license key and its generator are unchanged, and no metadata version changes. Existing keys last
  one day longer than they did.

### Advisor totals, stable order and the unused-index check row (MySQL Database 4.3 to 4.4)

The index and schema advisor lists at most 100 objects of each kind. A compliance violation closes when its object stops
arriving, so a finding pushed past the 100th row was recorded as fixed. Three changes keep the findings open.

- **Stable order.** Tables without a primary key are listed by schema and table name; the estimated row count, which drifts
  between reads, no longer orders them. Unused and redundant indexes were already listed by name. Auto-increment columns stay
  fullest first, and columns with the same percent used are ordered by schema, table and column.
- **Exact totals.** Four new rules in the **MySQL Schema Standard** (which stays at version 1) stay open for as long as any
  finding of the kind exists, even when its per-object row is past the 100th. They read the uncapped counts in `IndexSummary`.

| Rule | Severity | Fires when |
|---|---|---|
| `xmys_adv_total_unused_indexes` | Minor Warning | the exact count of unused indexes is above 0, the server has been up at least 7 days and table I/O is observed |
| `xmys_adv_total_redundant_indexes` | Minor Warning | the exact count of redundant indexes is above 0 |
| `xmys_adv_total_tables_without_pk` | Warning | the exact count of base tables without a primary key is above 0 |
| `xmys_adv_total_auto_increment_near_limit` | Warning | at least one auto-increment column has used 80 percent or more of its integer type's range |

- **Unused-index check row.** When table I/O is not observed (`performance_schema` off or the table handler instrument
  disabled), `SchemaAdvisor` writes one `unused_index` row with `finding` 0 and the object `/usage-not-observed/`, and the
  new rule `xmys_adv_unused_index_check_not_running` (Minor Warning) fires on it. Before this change the group wrote no unused
  rows in that state, so every per-index unused violation closed without a trace. The per-index violations still close
  while the check cannot run; the new violation replaces them. A failed unused-index statement writes no such row: it is a
  collection error, as before. The existing per-index unused rule ignores the `finding` 0 row.
- **Transient failures keep the last values.** When any statement behind the `IndexSummary` row, or the table I/O check or
  (with unused indexes found) the uptime read behind `SchemaAdvisor`, times out, loses its connection (MySQL errors 2002,
  2003, 2006, 2013, 1040, 1205, 1213) or cannot connect, the group reports a collection error and writes no row, so EM keeps
  the previous values and the total rules and the unused-index violations do not close on a one-off failure. `IndexSummary`
  previously wrote a blank figure in that case.
- **Permanent failures still write the row.** Any other failure is permanent for that server (missing `sys` schema,
  account not allowed, an unsupported column or syntax) and still writes the row with a reason; with the instrumentation
  probe permanently refused, the check-not-running row is written.
- **Metadata.** `ip_mysql_database` `META_VER` 4.3 to 4.4, in the target and the collection file. `IndexSummary` gains four
  columns after `totals_note`: `no_primary_key_tables`, `auto_increment_near_limit`, `no_primary_key_note` and
  `auto_increment_note`. `SchemaAdvisor` gains no column. The five rules are new; no existing rule gains a column or a bind.
- **After the upgrade.** The appended columns populate only after an OMS restart, as for any appended column. A total
  rule does not fire until `IndexSummary` has collected once with the new columns, which takes up to one hour.
- **Limits.** The total of auto-increment columns uses the lower per-column threshold, 80 percent, and counts every column
  at or above it, including those past the 100 listed. The next value still comes from the server's statistics cache.

### Index and schema advisor rules (MySQL Database 4.2 to 4.3)

Five compliance rules in the **MySQL Schema Standard** report the objects behind the Indexes page counts and two schema
findings. Each violation names the schema, table and index or column and carries its evidence.

| Rule | Severity | Fires when |
|---|---|---|
| `xmys_adv_unused_index` | Minor Warning | an index has had no reads since the server started, and the server has been up at least 7 days (604,800 seconds) with table I/O observed |
| `xmys_adv_redundant_index` | Minor Warning | another index on the table covers the index |
| `xmys_adv_table_without_primary_key` | Warning | a base table in a user schema has no primary key |
| `xmys_adv_auto_increment_near_limit` | Warning | an auto-increment column has used 80 percent or more, and less than 95 percent, of its integer type's range |
| `xmys_adv_auto_increment_nearly_exhausted` | Critical | an auto-increment column has used 95 percent or more of its integer type's range |

- **Metadata.** `ip_mysql_database` `META_VER` 4.2 to 4.3, in the target and the collection file. One metric group,
  `SchemaAdvisor`, is appended: keyed by finding kind, schema, table and index or column, at most 100 rows per kind, collected
  hourly. No existing column, key, unit, threshold or compliance rule changes. The five rules are new and are added to the
  Schema Standard, which stays at version 1; a fresh install and an upgrade both receive them.
- **After the upgrade.** The new group populates only after an OMS restart, as for any appended group. The rules evaluate
  with the standard, so a target associated to the framework shows the new violations at its next evaluation.
- **What the rules do not see.** Unused-index rows appear only while `performance_schema` table I/O is observed. When the
  `sys` schema is missing, or the monitoring account may not read its views (MySQL errors 1049, 1146, 1142, 1143, 1044 and
  1356), the unused and redundant kinds are skipped, the other two kinds still upload, and Collector Status reads
  `NOT_CONFIGURED` with the reason. Any other failure, such as a timeout or a lost connection, makes the group report a
  collection error naming the kinds and upload no rows, so no open violation is cleared as if fixed; Collector Status
  reads `COLLECTION_ERROR`.
- **Limits.** Rows start at 50 percent used for auto-increment columns, below the first rule, so the metric shows a column
  before a rule fires. At most 100 objects of each kind are listed.
- **No new privilege.** The statements need only the SELECT access the Indexes page already uses on the `sys` schema.

### A replica cluster the agent cannot reach is decided from the primary cluster; no stale alert in JDBC_METADATA mode (MySQL InnoDB ClusterSet 2.7, no metadata change)

With the agent host's path to a replica cluster blocked, MySQL Shell reports that cluster `UNREACHABLE`, and the
plug-in read it as unhealthy: `replica_clusters_healthy` and `dr_promotion_ready` went to 0 and the DR Promotion Ready
alert raised CRITICAL while the cluster was running. The JDBC read reported the same cluster as not assessed, so the two
health sources disagreed. Both now ask the primary cluster's primary whether the cluster holds a live ClusterSet
replication connection ([2.2](prerequisites.md#22-mysql-shell-for-cluster-and-clusterset-targets)).

- **Metadata.** None. `ip_mysql_clusterset` stays at `META_VER` 2.7; no column, key, unit, threshold or compliance rule
  changes. The Java plug-in is replaced by the deploy. The finding is carried by existing columns: Fault Tolerance
  `UNREACHABLE` on the cluster row (already a WARNING) and the status text.
- **What changes without any action.** A running replica cluster the agent cannot reach reads -1 and `UNKNOWN` instead of
  0 and `NOT_READY`, so a DR Promotion Ready incident raised by a blocked route clears on the first collection. A replica
  cluster with no live replication connection keeps 0 on `ADMINAPI`, and reads 0 for `replica_clusters_healthy` on
  `JDBC_METADATA` where it read -1. On `JDBC_METADATA` an unreachable replica cluster now raises the Fault Tolerance
  WARNING that `ADMINAPI` already raised; it raised nothing before.
- **Health Stale in JDBC_METADATA mode.** A target with **Health Source Mode** `JDBC_METADATA` never asks MySQL Shell for a
  verdict, so the Health Stale alert raised WARNING after three collections and stayed open. It now never counts in that
  mode and `health_stale_since` reads `NONE`; an open incident clears on the next collection. `AUTO` and `ADMINAPI` count
  as before.
- **No new privilege.** The check reads `performance_schema.threads` and the InnoDB Cluster metadata with `SELECT`, which the
  monitoring user's global `SELECT` covers. Without it the check reports that it could not run and each source keeps its
  earlier answer.

### ClusterSet health without MySQL Shell (MySQL InnoDB ClusterSet 2.6 to 2.7)

A ClusterSet target on a segmented network, where the agent host cannot reach every member or MySQL Shell cannot be
installed, can now report health from JDBC. The new **Health Source Mode** property (`ip_mysql_clusterset_health_mode`)
takes `AUTO` (the default), `ADMINAPI` or `JDBC_METADATA`. `health_source` gains the value `JDBC_METADATA`: the row is
derived from the InnoDB Cluster metadata schema and the Group Replication views of the members the agent reached, and
`status_text` says what it does not assess.

- **Metadata.** `ip_mysql_clusterset` `META_VER` 2.6 to 2.7, in the target and the collection file. One optional instance
  property and its `ENVDB_HEALTH_MODE` on the ClusterSetHealth and ClusterSetClusters descriptors are added; no column, key,
  unit, threshold, schedule or compliance rule changes. Redeploy the plug-in to the OMS and the agents.
- **What changes without any action.** In `AUTO`, MySQL Shell is still tried first and nothing changes while it works. When
  MySQL Shell is missing (`MYSQLSH_NOT_FOUND`), times out, cannot reach a member (`MEMBER_UNREACHABLE`), or cannot be used
  with a Unix socket, Kerberos through a Router or a TLS Mode that needs a CA file, the row now reads
  `health_source` `JDBC_METADATA` instead of `REPOSITORY_ROLLUP`, with the same `fallback_reason`. Set the mode to `ADMINAPI`
  to keep the repository rollup for those cases. A script or notification rule keyed on `health_source` should add
  `JDBC_METADATA`.
- **The DR gate is not decided.** On `JDBC_METADATA`, `dr_promotion_ready` is -1 and `health_status` is `UNKNOWN`, as on the
  rollup, so the DR Promotion Ready alert (EQ 0) never fires on it. GTID lag and errant transactions read -1.
- **Alerts.** No alert is added or changed. With the mode set to `JDBC_METADATA` there is no MySQL Shell fault, so
  `fallback_reason` reads `NONE` and the Fallback Reason and Collector Status alerts for MySQL Shell stay quiet.
- **No new privilege.** The reads are `SELECT` statements covered by the monitoring user's global `SELECT`.

### A Collector Status metric group says why a group is empty (MySQL Database 4.1 to 4.2, MySQL InnoDB Cluster 2.5 to 2.6, MySQL InnoDB ClusterSet 2.5 to 2.6, MySQL Router 1.2 to 1.3)

An empty metric group reads the same whether the feature is absent, the group has not collected yet, or its collection is
failing. The new **Collector Status** metric group answers the question for every group of the target, with one of six
words: `OK`, `NOT_CONFIGURED`, `NOT_COLLECTED_YET`, `NO_DATA`, `COLLECTION_ERROR` or `DISABLED`. It has one row per metric
group, a `Reason` in plain text, and a legend row named `_Vocabulary` that lists the six words. The same words and columns
are used by the Db2 and SQL Server plug-ins.

- **Metadata.** `ip_mysql_database` `META_VER` 4.1 to 4.2, `ip_mysql_cluster` 2.5 to 2.6, `ip_mysql_clusterset` 2.5 to 2.6
  and `ip_mysql_router` 1.2 to 1.3, each in the target and the collection file. One metric group is appended to each type:
  no existing column, key, unit, threshold, schedule or compliance rule changes, so history and thresholds are kept. The
  group has eight columns: `MetricGroup` (the key), `Status`, `Reason`, `LastAttempt` (always empty; read
  `LastAttemptEpoch`), `RowsReturned`, `LastDurationMs`, `ConsecutiveErrors` and `LastAttemptEpoch`.
- **One new alert.** A `Status` of `COLLECTION_ERROR` raises a critical alert after two collections in a row, naming the
  group and the reason, and clears on the next collection that is not an error. No other word alerts. The group is collected
  every 5 minutes, and still collects while the target is down. The `fallback_reason` warnings on the Cluster and ClusterSet
  types stay as they were: a MySQL Shell fault on those types now raises both alerts.
- **Stale rows.** The status is written by each group's own collection. A group that stops completing collections, for
  example one the agent ends at its time limit, leaves its last status behind. A status older than three times the group's
  default collection interval (never less than 15 minutes; 24 hours for a group with no default schedule) is shown as
  `NOT_COLLECTED_YET` with the reason that no collection completed within the default collection interval, and
  `LastAttemptEpoch` keeps the time of the last run.
- **Schedules.** The rule knows only the shipped default: a group whose schedule you lengthened beyond three times its
  default reads `NOT_COLLECTED_YET` between runs.
- **Why a group is empty.** A group whose emptiness has a cause on the server reads `NOT_CONFIGURED` with a fixed reason
  instead of `OK`: no replication channel, binary logging off, `performance_schema` off or a consumer or instrument
  disabled, a missing or outdated `sys` schema, no audit log, firewall or NDB counters, no backup tool history, Group
  Replication not active, no InnoDB Cluster metadata, a Router that was not bootstrapped. A delta group reads
  `NOT_COLLECTED_YET` on its first collection, and an idle window reads `NO_DATA`. On MariaDB, `ReplicationByWorker` and,
  before 11.6, the two replication connection groups read `DISABLED`. The user guide ([6.5](metrics-reference.md#65-collector-status-why-a-group-is-empty)) lists every group.
- **Silent failures now show.** The 14 Sys groups, the two statement digest groups and the two wait groups used to write
  nothing when their query failed, so a failure read as an empty group. The failure now reads `COLLECTION_ERROR` with the
  error number, the SQLSTATE and a fixed phrase such as `privilege denied`, and raises the alert after two collections. A
  missing or outdated `sys` schema reads `NOT_CONFIGURED` instead. These groups still write no collection error line to
  Enterprise Manager. A Router REST failure reads `COLLECTION_ERROR` with a fixed phrase for the cause.
- **MySQL Shell faults raise more than one incident.** On the Cluster and ClusterSet types, the group status for
  `ClusterHealth`, `ClusterSetHealth` and `ClusterSetClusters` follows the MySQL Shell fallback reason. The reasons that
  raise the `fallback_reason` warning read `COLLECTION_ERROR`, so one fault raises that warning and a Collector Status
  CRITICAL for each affected group: three incidents on a ClusterSet target, two on a Cluster target. The reasons that
  describe the target (`NOT_A_CLUSTER`, `NOT_A_CLUSTERSET`, `MYSQLSH_NOT_FOUND`, `KERBEROS_NOT_SUPPORTED`,
  `KERBEROS_CLIENT_UNAVAILABLE`) read `NOT_CONFIGURED` and raise nothing, and `SOCKET_CONNECTION` reads `DISABLED`.
- **A target that does not answer.** While the target is down, the groups that ran just before EM marked it Down would
  each stay `COLLECTION_ERROR`, and each would raise its own critical alert. When the Response group shows the target did
  not answer (or has no current entry), every other group's `COLLECTION_ERROR` is shown as `NOT_COLLECTED_YET` with the
  reason "the target did not answer, see Response". The target-down event remains the alert.
- **Rows that carry no current attempt.** `RowsReturned`, `LastDurationMs` and `ConsecutiveErrors` are empty (0 over MCP)
  on rows that were never collected or are not current, and `LastAttemptEpoch` is 0 for a group never attempted. Read
  `Status` first.
- **Where the agent keeps it.** Each agent writes one small file per group under `ip_plugin/xmys/status/<target>` in the
  agent state directory, so the status survives a plug-in upgrade. The directories are created with mode 0700 and the
  files with mode 0600, readable by the agent user only. Nothing is read from or written to the collection cache. A
  target deleted and added again under the same name inherits the old files until each group has run once.
- **Order of deployment.** The group is new and its columns are appended, so deploy to the **OMS first, restart it, then the
  agents**: until the restart the management server does not store the new columns and the alert is not evaluated.
  After the restart, the group fills as each metric group completes a collection: a row reads `NOT_COLLECTED_YET` with
  the reason that no collection has completed for the group yet until then. Existing thresholds and schedules are kept.

### Risky Connector/J features are pinned off on every connection (security)

The plug-in now passes four MySQL Connector/J settings in the driver properties of every connection it opens, for
metric collection and for the Run EXPLAIN job alike:

| Setting | Value | What it prevents |
|---|---|---|
| `allowLoadLocalInfile` | `false` | the server asking the agent host for a local file through `LOAD DATA LOCAL` |
| `allowUrlInLocalInfile` | `false` | the server asking the agent host to fetch a URL through `LOAD DATA LOCAL` |
| `allowMultiQueries` | `false` | one statement string carrying several statements |
| `autoDeserialize` | `false` | the driver deserializing Java objects from `BLOB` values |

Connector/J resolves a setting given both as a connection URL parameter and in the driver properties to the
driver-properties value, so these hold even if one of them reaches the URL's parameters. This was checked against
Connector/J 8.4.0 and 9.7.0, the ends of the supported range. Connector/J 8.4.0 and later no longer have
`autoDeserialize`; the setting is kept for older drivers and is ignored by current ones.

The `Socket` property is now percent-encoded when the plug-in writes it into the connection URL. Before, a `&`, `?`,
`#` or `=` in it could add driver settings (for example `allowLoadLocalInfileInPath`, which enables `LOAD DATA LOCAL`
for one directory, or `sslMode`), and the driver's URL decoding turned a `+` into a space and a `%20` into a space. Now
the socket file the plug-in opens is exactly the path in the property, whatever characters it holds.

The only socket values refused are a path that does not start with `/` and a path containing a control character; the
refusal does not echo the value. The database name the Run EXPLAIN job sends is held at the connection layer to letters, digits, `_` and `$`,
the rule the job already applied.

- No operator action for ordinary socket paths such as `/var/lib/mysql/mysql.sock`; their URL is unchanged. A `Socket`
  value with a `+` or a `%` sequence that only worked because of the old decoding now names the file literally;
  correct the property to the real path.
- No collection or job uses any of the four features, so nothing that worked before stops working. The connection
  URL the plug-in builds is unchanged.

### The license key moves into a credential set (security; MySQL Database 3.5 to 3.6)

The MySQL Database target stored its license key in the plain property `ip_mysql_database_license`, so the key was clear text in
the repository (`mgmt$target_properties`) and readable by anyone with view access to the target, and over the EM MCP Server's
`ListTargetProperties`. The key now has its own hidden credential set, **MySQL Plug-in License Monitoring Credentials**
(`MySQLDatabaseLicenseMonitoringCreds`, one field, **Plug-in License Key**), bound to a new property
`ip_mysql_database_license_key`. Enterprise Manager keeps the credential in its credential store and obfuscated in the agent's
`targets.xml`.

The old property is **not** marked as a credential in place: doing that freezes the key, because the management server keeps
pushing the stale repository value over a renewal (found on the IBM Db2 plug-in). It stays a
plain property, labeled *legacy*, as the fallback.

- **Order of use.** The collector reads the credential first. It reads the old property only while the credential is empty,
  blank or unresolved. No target stops collecting at the upgrade, and nothing has to be re-entered.
- **Metadata.** `ip_mysql_database` `META_VER` 3.5 to 3.6, in the target and the collection file. Credential and property
  definitions only: no column, no condition. The InnoDB Cluster and ClusterSet types carry no license and are unchanged.
- **Deploy.** The usual import, then the OMS, then every agent. A deploy does not always re-bind existing targets to the new
  metadata, so before relying on the credential set, check that the target's metadata version reads 3.6.
- **To hide a key you already entered**, for each target: set the key in the credential set, clear the old property, then
  check that `License` still reads `Active` and that `emcli list -resource=TargetProperties` no longer shows the key. The
  commands are in the user guide, *Moving a key you entered before metadata 3.6* ([4.1](targets-and-properties.md#41-target-properties)). Set the credential **before**
  clearing the property.
- **Until you do**, an upgraded target's key stays readable exactly as it was. New targets should take the key through the
  credential from the start. `mysql-onboard.sh` still passes the key as a property (and so on its command line) and is
  unchanged by this release.
- **Rolling back** to the previous build: a target whose key is only in the credential reads `License Required` on the old
  metadata, which never reads the credential. Re-enter the key in the old property before downgrading.

### ClusterSet targets run MySQL Shell once per collection (MySQL InnoDB ClusterSet 1.7 to 1.9)

ClusterSet Health and ClusterSet Clusters each ran MySQL Shell every 5 minutes and read the same status document. They were
separate collection items, so the agent ran them up to four minutes apart. Both groups are now in one collection item.
The agent collects ClusterSet Clusters directly after ClusterSet Health, and ClusterSet Clusters reuses the status document
that ClusterSet Health read. On the lab, MySQL Shell starts for 12 ClusterSet targets fell from 22 to 15 in five minutes.

- **Metadata.** `ip_mysql_clusterset` `META_VER` 1.7 to 1.9, in the target and the collection file. No column and no
  condition changes. Version 1.8 was not released.
- **One schedule for both groups.** ClusterSet Clusters no longer has its own collection schedule. It follows the
  ClusterSet Health schedule, which is where **Metric and Collection Settings** now lists it.
- **A customized ClusterSet Clusters schedule is not kept.** After the upgrade the group collects on the ClusterSet Health
  schedule. A customized ClusterSet Health schedule is kept, and ClusterSet Clusters follows it.
- **Thresholds are kept.** The DR Promotion Ready and Fallback Reason conditions on ClusterSet Health are unchanged.
- **When MySQL Shell fails.** ClusterSet Health shares nothing, and ClusterSet Clusters runs MySQL Shell itself, as before.
- **Freshness.** ClusterSet Clusters shows the reading ClusterSet Health took a few seconds earlier. A shared status
  document is used for 60 seconds at most.

### Counter labels are rewritten in plain words (MySQL Database 3.6 to 3.7)

181 column labels on the MySQL Database target repeated the name of the server status counter, for example `Com Select`,
`Handler Read Key` and `Created Tmp Tables`. Each label now says what the counter counts. The change covers every `Com_*`
statement counter, every `Handler_*` counter, and the connection, temporary table, sort, table lock and thread counters in
the Connection Activity, Table Activity, Threads Activity and InnoDB Buffer Pool groups.

| Column | Label before | Label from 3.7 |
|---|---|---|
| `com_select` | Com Select | SELECT Statements |
| `com_insert` | Com Insert | INSERT Statements (excl. INSERT ... SELECT) |
| `com_alter_table` | Com Alter Table | ALTER TABLE Statements |
| `handler_read_key` | Handler Read Key | Index Lookups |
| `handler_read_rnd_next` | Handler Read Rnd Next | Table Scan Next-Row Reads |
| `aborted_connects` | Aborted Connects | Failed Connection Attempts |
| `created_tmp_disk_tables` | Created Tmp Disk Tables | Temporary Tables Created on Disk |
| `sort_merge_passes` | Sort Merge Passes | Merge Passes in Sorts |

The metrics reference lists every label.

What changes for you:

- **Console.** The chart legends on the Statements, Connection Statistics, Table and Row Statistics and InnoDB Buffer Pool
  pages, and the rows on **Metric and Collection Settings** and **All Metrics**, show the new labels.
- **Incidents.** Two columns that carry a shipped threshold are renamed: `aborted_connects_delta` (**Failed Connection
  Attempts (per 5-min interval)**) and `disk_tmp_table_pct` (**Temporary Tables on Disk (%, per 5-min interval)**). An
  incident names its metric by the label, so new events use the new wording. The condition messages are unchanged.
  `created_tmp_tables_delta` and `created_tmp_disk_tables_delta` are renamed the same way; they ship without a threshold.
- **Anything that matches a metric by its display label** (a report, a saved search, a notification rule filter, a script
  over the EM MCP Server) must be updated to the new label. Match on the internal column name where you can.

What does not change: column names, metric group names, units, thresholds, collection schedules and collected history. Custom
thresholds and custom schedules are kept by the upgrade.

### ClusterSet health raises an incident when it goes stale (MySQL InnoDB ClusterSet 1.9 to 2.0)

At GA, a ClusterSet whose MySQL Shell check stopped working kept reporting `health_status` `UNKNOWN` with no incident of its
own unless the cause was one of the fault reasons the Fallback Reason alert covers. ClusterSet Health now has two more
columns and one more condition:

| Column | Values |
|---|---|
| `health_stale` | 1 stale, 0 not stale, -1 when the staleness step itself failed |
| `health_stale_since` | `NONE` while health is current; once stale, the UTC time of the last READY or NOT_READY verdict |

- **Stale** means the target had a MySQL Shell verdict before and the last three collections in a row returned none. Three
  collections is 15 minutes at the shipped schedule. Change the count with the new optional target property **Health Stale
  After** (`ip_mysql_clusterset_health_stale_after`).
- **The condition** is a WARNING on `health_stale_since`. The message names the time of the last verdict. It clears on the
  next verdict.
- **A target that never had a verdict** (no MySQL Shell on the agent host, a socket connection) never fires.
- **After the upgrade** the first collection that returns a verdict starts the record. A target that is already without a
  verdict at upgrade time does not fire until it has had one.
- **A collection that returns no row** is not covered by this condition. A collection that fails with an error raises
  Enterprise Manager's own metric collection error. A target that is no longer part of a ClusterSet returns no row and
  no error.
- **Every later plug-in upgrade starts the record over.** The record of the last verdict is in the plug-in's cache file on
  the agent host, which is new for each plug-in version. An open Health Stale incident clears at the upgrade, and the
  target must return a verdict again before it can go stale.

The metadata version goes from 1.9 to 2.0. The columns are new columns in an existing metric group, so deploy to the **OMS
first, restart it, then the agents**: until the restart the management server does not store the new columns and the
condition is not evaluated. Existing thresholds and schedules are kept.

### Cluster and ClusterSet targets list their MySQL Routers (MySQL InnoDB ClusterSet 2.0 to 2.1, MySQL InnoDB Cluster 1.8 to 1.9)

A ClusterSet target has a new metric group, ClusterSet Routers, and a Cluster target has a new group, Cluster Routers. Each
lists the MySQL Routers registered in the InnoDB Cluster metadata, one row per Router. ClusterSet Routers also shows each
Router's routing policy: whether it follows the ClusterSet primary or is pinned to one cluster.

- **Metadata.** `ip_mysql_clusterset` `META_VER` 2.0 to 2.1 and `ip_mysql_cluster` `META_VER` 1.8 to 1.9, each in the
  target and the collection file. No existing column, condition or schedule changes.
- **Schedule.** Both groups collect every 15 minutes. Neither ships a threshold.
- **Privileges.** The groups read `mysql_innodb_cluster_metadata`. The monitoring account's `SELECT ON *.*` covers it. An
  account with narrower grants needs `SELECT` on that schema.
- **No MySQL Shell.** Both groups are plain SQL and collect on an agent host without MySQL Shell.
- **Which target lists a Router.** A Router bootstrapped against a ClusterSet is listed on the ClusterSet target only. A
  Router bootstrapped against a single cluster is listed on that Cluster target.
- **Old registrations.** A row left by an earlier bootstrap stays in the list until it is removed with
  `clusterSet.removeRouterMetadata()`.

### Cluster fault tolerance, and a new DR readiness check (MySQL InnoDB Cluster 2.0 to 2.1, MySQL InnoDB ClusterSet 2.2 to 2.3)

Both target types now report each cluster's own status and fault tolerance as MySQL Shell gives them, with thresholds, and
DR Promotion Ready no longer passes while a replica cluster is missing a member.

- **Metadata.** `ip_mysql_cluster` `META_VER` 2.0 to 2.1 and `ip_mysql_clusterset` `META_VER` 2.2 to 2.3, each in the target
  and the collection file. The Cluster type gains the metric group Cluster Health. ClusterSet Clusters gains five columns
  and ClusterSet Health gains one (`replica_clusters_complete`), all appended.
- **MySQL Shell on Cluster targets.** A Cluster target now runs MySQL Shell once every 5 minutes, for Cluster Health only.
  Install `mysqlsh` on the agent hosts that monitor Cluster targets ([2.2](prerequisites.md#22-mysql-shell-for-cluster-and-clusterset-targets)), and open a path from the agent host to every
  member ([2.3](prerequisites.md#23-network-and-ports)). Until you do, Cluster Health reads `NOT_ASSESSED` and raises no alert, and every other Cluster group
  collects as before.
- **A new WARNING you may see after the upgrade.** Where `mysqlsh` is installed and cannot be used for a reason an operator
  can fix (for example the monitoring account is refused, or a member is out of reach), `ClusterHealth.fallback_reason`
  raises a WARNING after two collections and names the reason.
- **A failed assessment holds an open incident.** `ip_mysql_cluster` `META_VER` 2.3 to 2.4, in the target and the
  collection file; no column added. When `mysqlsh` is installed and fails for a reason an operator can fix, Cluster
  Health `fault_tolerance` reads `ASSESSMENT_FAILED`, a WARNING after two collections. An incident that is open for
  `NO_QUORUM` steps down to WARNING and stays open while the cluster cannot be read. `NOT_ASSESSED` now means only that
  MySQL Shell is absent or does not apply, and still raises nothing.
- **If you changed the `fault_tolerance` WARNING pattern on a Cluster target.** A threshold set on a target takes
  precedence over the plug-in default, so the new default does not reach that target. Add `ASSESSMENT_FAILED` to your
  pattern. Without it the value matches nothing on that target, and an open incident clears when MySQL Shell fails.
- **No new thresholds.** The group ships no alert conditions. The queue-depth alerts stay the Group Replication Member
  Stats thresholds on the certification and applier queues: warning above 100, critical above 1000.
- **Privileges.** The group reads `performance_schema` and the server's variables. The monitoring account's
  `SELECT ON *.*` covers it; no grant is added.
- **First collection.** The change columns are empty for the first collection after the upgrade, then fill. A column
  is also empty for a window in which its counter restarted.
- **Plain Group Replication.** The group reads no InnoDB Cluster metadata, so it collects on a group that is not an
  InnoDB Cluster.
- **Deploy.** Deploy the plug-in to the OMS and the agents as for any metadata change. An agent on the previous drop
  does not collect the group.

- **New thresholds.** `fault_tolerance` on Cluster Health and on each ClusterSet Clusters row: CRITICAL for `NO_QUORUM`,
  `OFFLINE` and `ERROR`, WARNING for `NO_TOLERANCE`, `PARTIAL`, `UNREACHABLE`, `INVALIDATED`, `FENCED_WRITES` and `OTHER`,
  after two collections in a row.
- **A cluster built with one or two members warns.** It reads `NO_TOLERANCE` for as long as it has that size, on its own
  Cluster target and on its ClusterSet's row. Change the threshold for that target if that size is your design ([7.2](alerts-and-thresholds.md#72-changing-thresholds)).
- **DR Promotion Ready can change from 1 to 0.** A ClusterSet that reads ready today while a replica cluster runs on fewer
  members than it is configured with reads not ready after the upgrade, and the DR Promotion Ready CRITICAL raises after two
  collections. Rejoin or remove the missing member. A replica cluster built with one or two members, all ONLINE, is not
  affected.
- **A customized ClusterSet Clusters threshold set is not affected.** The group had no condition before this release.

### MySQL Router becomes a target type (new type `ip_mysql_router`, metadata 1.2)

The plug-in adds a fourth target type, MySQL Router (`ip_mysql_router`). One target monitors one MySQL Router process through
the Router's REST API: availability, version and uptime, metadata cache freshness, routes and their destinations, and the
open connections (user guide [1.2](index.md#12-target-types), 2.10 and 5.4). Existing targets are not affected. MySQL Database, MySQL InnoDB Cluster and
MySQL InnoDB ClusterSet targets keep their properties, credentials, thresholds and schedules, and nothing is re-created.

- **Metadata.** `ip_mysql_router` is a new type at `META_VER` 1.2, in its target and collection files. The two container
  types moved only for the Router lists in the previous entry: `ip_mysql_clusterset` is at 2.1 and `ip_mysql_cluster` at 1.9.
  `ip_mysql_database` is unchanged by this entry, and no job type changed.
- **New credential set.** `MySQLRouterRestMonitoringCreds` (credential type `MySQLRouterRestCreds`, columns `RestUsername` and
  `RestPassword`) holds a Router's REST user and password. No existing target uses it.
- **Deploy.** The usual cycle in [3.4](install-and-upgrade.md#34-upgrading): import, deploy to the OMS, restart the OMS, then deploy to the agents. The new type is
  not offered for an agent until the plug-in is deployed to it.
- **Nothing is created for you.** The upgrade adds no Router target, and Router targets are not autodiscovered. Add them in
  the console, with EM CLI, or with a `target_type` of `ip_mysql_router` row in the onboarding CSV (user guide [4.2](targets-and-properties.md#42-add-a-target-manually), 4.3 and
  4.7). Associate each Router target with the Cluster or ClusterSet target it serves so that the ClusterSet Overview can show it.
- **Licensing.** A Router target is not licensed and does not count toward the instance count of a license key.

### Monitoring Readiness checks the MySQL Shell and MySQL Router versions (no metadata change)

The Monitoring Readiness page of a ClusterSet target has two new checks. Both are optional, so neither can show
a target as Not functional, and neither raises an incident.

- **MySQL Shell version.** The page shows the version of MySQL Shell on the agent host beside the server version.
  A MySQL Shell older than 8.4, or of an older release series than the server (for example MySQL Shell 8.4 with
  MySQL Server 9.5), shows as Attention and names the release to install.
- **Registered MySQL Router versions.** A new section, Registered MySQL Routers, reads the version of every Router
  registered in the ClusterSet metadata. A Router of an older release series than the server shows as Attention
  and is named. A registration left behind by a Router that no longer exists is counted like any other, until it
  is removed. The AdminAPI operation for this is `removeRouterMetadata()`, on a Cluster object.

After the upgrade, a ClusterSet page that read "All 2 features are ready" reads "All 3 features are ready", or
shows Attention where one of the new checks finds a version out of range. The ranges are in user guide [2.2](prerequisites.md#22-mysql-shell-for-cluster-and-clusterset-targets) and
2.10. No target property, metric group or threshold changes.

### Collection queries run under a time limit (no metadata change)

Every statement a metric collection sends to a MySQL Database target now has a time limit. Before, the only limit
was the 60-second network timeout of the connection: the collection ended with a communications error, and the
statement kept running on the server.

- **`SELECT` statements stop at 50 seconds, on the server.** The plug-in sets `max_execution_time` on each
  collection session (`max_statement_time` on MariaDB). The server ends the statement with MySQL error 3024
  (MariaDB error 1969).
- **Any other statement stops at 55 seconds.** MySQL applies `max_execution_time` to `SELECT` statements only, so
  the driver cancels a `SHOW` statement that runs this long.
- **The collection error is named.** The metric group reports `QUERY_TIMEOUT: a collection query of <group> was
  stopped at the 50-second limit` (or the 55-second limit) for that collection, and the plug-in log holds the same
  line at ERROR. The next scheduled collection runs as usual.
- **The Run EXPLAIN job has the same limit.** An `EXPLAIN` the server has not answered after 50 seconds fails the
  job with `QUERY_TIMEOUT: the EXPLAIN was stopped at the 50-second limit`. Before, it failed at 60 seconds with a
  communications error.

The setting is a session variable on the plug-in's own connections. It changes no server setting and no other
session. A server that does not have the variable (MySQL before 5.7.8) keeps collecting with the driver limit
only. The whole-schema reads behind the Tables and Indexes pages, which stopped at 55 seconds, now stop at 50.

The limit shows in one metric column. **SELECTs with a Max Execution Time Set** (`max_execution_time_set`, in the
Connection Activity group) reports the server counter `Max_execution_time_set`, which counts every `SELECT` that
ran with a time limit. The plug-in's own collection `SELECT` statements now carry one, so after the upgrade the
column rises on every MySQL Database target, at a steady rate set by the collection schedules. A lab server with
no application workload and the default schedules gained about 20,600 a day.

The rise is the plug-in's own collection, not application activity. **SELECTs That Exceeded Max Execution Time**
rises by one for each collection `SELECT` the server stops at the limit, and stays flat otherwise.

A server that accepts the connection and is slow to answer the availability check reads Down after 50 seconds;
before, it read Down after 60. A server that has stopped answering altogether cannot enforce the limit and reads
Down at the driver limit or the network timeout, 60 seconds at the latest.

No target property, metric group or threshold changes. User guide [6.2](metrics-reference.md#62-how-to-read-a-metric-group) states the behavior.

### Replication lag in seconds from transaction timestamps (MySQL Database 4.0 to 4.1, MySQL InnoDB ClusterSet 2.4 to 2.5)

Replica lag was reported as Seconds Behind Source, and on a ClusterSet as a count of transactions. The plug-in now also
reports the lag in seconds, calculated from the transaction timestamps the replica applier records, beside those figures.
How it is calculated, and what each status means, is in [6.4](metrics-reference.md#64-replication-lag) of the user guide.

- **Metadata.** `ip_mysql_database` `META_VER` 4.0 to 4.1 and `ip_mysql_clusterset` 2.4 to 2.5, each in the target and the
  collection file. Columns are appended, so existing columns and collected history are unchanged: `time_lag_seconds`,
  `time_lag_status` and `clock_skew_seconds` after `lag_measured` on Replication Replica Activity; `time_lag_seconds` and
  `time_lag_status` on the end of ClusterSet Health; and `time_lag_seconds`, `time_lag_status` and `clock_skew_seconds` on
  the end of ClusterSet Clusters.
- **What alerted before, and still does.** On a MySQL Database target, `seconds_behind_source` (warning above 30 seconds,
  critical above 300) and the I/O and SQL thread conditions are unchanged. On a ClusterSet target no threshold ever fired on
  the GTID counts (`gtid_lag`, `missing_gtid_count`): the count only feeds the DR Promotion Ready gate, and that gate,
  its alert and the **DR Max Tolerated GTID Lag** property are unchanged. No default threshold was removed, so an
  upgraded target loses no alert.
- **What alerts now.** On a MySQL Database target, `seconds_behind_source` stays the lag alert for async replicas, and
  Time Lag is shown beside it with no threshold. On a ClusterSet target, each replica cluster's `time_lag_seconds` on
  ClusterSet Clusters warns above 30 seconds and is critical above 300, after two collections in a row. On both target
  types `time_lag_status` reading `CLOCK_SKEW` raises a warning after two collections in a row. A threshold you set on a
  column that existed before is untouched.
- **A delayed replica.** A replica with `SOURCE_DELAY` reads at least its delay in Time Lag. On a ClusterSet target, raise the
  threshold above the delay.
- **A multithreaded applier is needed.** Time Lag reads the worker table, which MySQL fills for a multithreaded applier
  (`replica_parallel_workers` of 1 or more, the default since MySQL 8.0.27). A single-threaded replica reads
  `NO_WORKER_DATA` with no lag, and Seconds Behind Source covers it.
- **ClusterSet targets read one more session.** Time Lag for a replica cluster is read by MySQL Shell opening one more
  session, to that cluster's primary (at most three replica clusters per collection, 15 seconds in all), with the same account, password or Kerberos ticket, TLS Mode and CA Certificate
  File as the status call. No new privilege is needed. The agent host needs a path to that primary, which it already needs
  for the status call. A replica cluster beyond the third, or one reached after the 15 seconds are spent, reads `NOT_ASSESSED`. When the session fails, Time Lag Status reads `NOT_ASSESSED` and every other column is unaffected.
- **Rolling back.** An agent on the previous build does not write the new columns, and they read empty.

The metadata versions go from 4.0 to 4.1 and from [2.4](prerequisites.md#24-the-monitoring-user) to 2.5. The columns are new columns in existing metric groups, so
deploy to the **OMS first, restart it, then the agents**: until the restart the management server does not store the new
columns and the conditions are not evaluated. Existing thresholds and schedules are kept.

### Response reports why a target is Down (MySQL Database 3.8 to 3.9, MySQL InnoDB Cluster 2.1 to 2.2, MySQL InnoDB ClusterSet 2.3 to 2.4)

A wrong password, a locked account and a lapsed Kerberos ticket marked a target Down exactly as a server outage did.
The Response metric now carries a second column, Reason, which names why the connection failed.

- **Metadata.** `ip_mysql_database` `META_VER` 3.8 to 3.9, `ip_mysql_cluster` 2.1 to 2.2 and `ip_mysql_clusterset` 2.3 to
  2.4, each in the target and the collection file. Response gains the text column `Reason`, after `Status`.
- **Values.** `NONE` while the target is up. When it is Down: `AUTH_FAILED`, `ACCOUNT_LOCKED`, `PASSWORD_EXPIRED`,
  `KERBEROS_TICKET`, `TLS`, `TLS_REQUIRED_BY_SERVER`, `NETWORK`, `TIMEOUT` or `OTHER`. The name is built from the driver's error class and the
  MySQL error code, never from a message, so it holds no account name, host or password.
- **A new incident.** `AUTH_FAILED`, `ACCOUNT_LOCKED`, `PASSWORD_EXPIRED` and `KERBEROS_TICKET` raise a CRITICAL
  incident after two collections in a row, beside the target-down event. A target whose monitoring login is failing
  when you upgrade raises it within two minutes. Availability is unchanged: the target is Down as before.
- **Monitoring Readiness.** The Database connection check leads with the same reason, and its advice is about that
  reason.
- **The agent and the OMS must both be on this drop.** The plug-in on the agent writes two values for Response, and
  the metadata of an earlier drop declares one.

### Security Accounts marks roles and names the role behind a privilege (MySQL Database 3.9 to 4.0, configuration snapshot 3 to 4)

The Security Accounts configuration metric gains two columns, and the seven account-privilege rules of the MySQL Security Standard use them. A dangerous privilege that reaches an account through a role is now reported once, on the account, with the role named.

**What changes**

- **`VIA_ROLES`** lists the roles that supply a flagged privilege to the account, as `role@host`. It is empty when the account holds every flagged privilege directly.
- **`IS_ROLE`** is 1 when at least one other account holds this account as a role, through a grant or through `mandatory_roles`.
- **The seven privilege rules** show `via_roles` in each violation. They no longer report a row that is both used as a role and locked. A role nobody holds, an unlocked role, and a login account granted to another account are still reported.
- **Accounts With Wildcard Host** no longer reports a row that is both used as a role and locked. `CREATE ROLE` gives a role the host `%`, so before this release the rule reported every role.
- **MariaDB targets** show a role as locked in Security Accounts, because a role cannot log in. Before this release the column read 0 for a role.

**What you will see after the upgrade**

- Violations on locked roles that an account holds clear at the first configuration collection after the upgrade, in the seven privilege rules and in Accounts With Wildcard Host. The violations on the accounts that hold those roles stay open.
- The rules treat a missing value in the two columns as "not a role", so no open violation clears before that collection.
- On a MariaDB target, configuration history records the change of Account Locked from 0 to 1 for each role.

**What to do**

Nothing is required.

### Query Analytics Trends and Waits: exact Week and Month totals (console pages, no metadata version change)

The Last week and Last month windows of the Query Analytics Trends and Waits pages no longer scale a rolled-up average by one factor for every row. They read Enterprise Manager's hourly and daily rollups and weight each statement, and each wait event, by the number of collections it was in.

**What changes**

- **Query Analytics Trends.** Executions, total latency, lock time, rows examined, rows sent and no-index executions are exact in the Last week and Last month windows. Before this release a statement that ran in a few collections of an hour or a day was counted as if it had run in all of them.
- **Waits.** The Socket Wait Time and Collections tiles and both tables are exact in the Last week and Last month windows. The chart is unchanged: it plots the rolled-up averages.
- **The page notes and the User Guide ([5.1](monitoring-pages.md#51-mysql-database-pages))** no longer describe the two windows as estimates.

**What you will see after the upgrade**

- Week and Month totals are lower than before for most statements, and the order of the table changes. In the lab the Last month window had counted one statement at 57,024 executions that ran 198 times, and ranked it 10th of 85; it now ranks 41st.
- The Last day window is unchanged.
- A changed collection schedule no longer distorts the Week and Month totals.

**What to do**

Nothing is required. No target metadata, collection or configuration version changes, and no data is recollected: the pages read rollup rows the repository already holds.

### Endpoint lists: a total timeout budget and per-endpoint checks (MySQL InnoDB Cluster 2.2 to 2.3)

- **A list of silent endpoints no longer outlasts the Response interval.** The connect timeout per attempt was 15
  seconds shared across the list with a floor of 5, and the driver makes one attempt more than the list is long.
  Twelve silent endpoints took 65 seconds and sixteen took 85. The timeout is now also held to 45 seconds shared over
  those attempts: 4 seconds from nine endpoints, 3 from eleven, 2 from fifteen. Lists of up to eight endpoints are
  unchanged.
- **A long list gives each endpoint less time.** With eleven or more endpoints, one that takes longer than 3 seconds
  to accept a connection is skipped. [Chapter 4](targets-and-properties.md#adding-and-modifying-targets) has the table.
- **The MySQL Shell session uses the same per-endpoint timeout,** so its process budget for sixteen endpoints is 92
  seconds where it was 140.
- **Monitoring Readiness lists the endpoints.** A Cluster or ClusterSet target with an endpoint list shows one
  Endpoint check per entry (reachable, refused, timed out or unreachable) and names the endpoint in use on the
  Database connection check. An endpoint that does not answer shows as a warning there. No alert is added.
- **The Cluster target gains a Monitoring Readiness page.** `ip_mysql_cluster` `META_VER` 2.2 to 2.3, in the target
  and the collection file, for the real-time metric group `readiness_detail`. Nothing is stored in the repository.
  The page shows the connection, the endpoints, MySQL Shell and the registered Routers, as the ClusterSet page does.

### Run EXPLAIN names a missing privilege (no metadata change)

MySQL checks the privileges a statement needs before it plans it. `EXPLAIN` of an `INSERT`, `REPLACE`, `UPDATE` or
`DELETE` statement therefore fails for a monitoring account that holds `SELECT` only.

- **The job's error names what is missing.** The job step ends Failed with `MISSING_PRIVILEGE: the monitoring
  account '<user>'@'<host>' does not hold the <privilege> privilege on table <table>`, followed by the reason.
  Before, the step output held MySQL's text, `<privilege> command denied to user ...`.
- **The Query Analyzer page shows that message whole.** It no longer adds "Edit your query and run again" to it.
- **Nothing else changes.** A `SELECT` on a table the account cannot read keeps MySQL's own message, and no grant
  is added to the monitoring account.

### Run EXPLAIN returns the classic plan on MySQL 9.7 (no metadata change)

A plain `EXPLAIN` answers in the format the server's `explain_format` variable names. MySQL 9.7 sets it to `TREE`,
which returns one column of text. The job read the twelve classic columns from that answer, found none, and ended
Succeeded with an empty plan row. The Explain Plan region of Query Analyzer showed an empty plan for the same reason.

- **The job asks a MySQL server for the classic table by name.** It sends `EXPLAIN FORMAT=TRADITIONAL`, which does
  not depend on `explain_format`. A MySQL 9.7 target now returns a plan. So does a MySQL 8.0.32 or later server whose
  administrator set `explain_format` to `TREE` or `JSON`.
- **A MariaDB target is unchanged.** MariaDB has no `FORMAT=TRADITIONAL` and receives a plain `EXPLAIN`, as before.
- **An answer that is not the classic table fails the job.** The job step ends Failed with one line that lists the
  columns the server returned. It no longer reports Succeeded with empty fields.
- **MySQL 8.0 and 8.4 targets with the default `explain_format` return the same plan as before.**

No job type version, target property, metric group or threshold changes. User guide [8.1](jobs.md#81-run-explain) states the behavior.

### TLS Mode verify_ca and verify_identity verify the server's certificate (MySQL Database 3.7 to 3.8, MySQL InnoDB Cluster 1.9 to 2.0, MySQL InnoDB ClusterSet 2.1 to 2.2)

The three target types gain one optional property, **CA Certificate File** (`ip_mysql_database_ca_file`,
`ip_mysql_cluster_ca_file`, `ip_mysql_clusterset_ca_file`): the absolute path of a PEM file of CA certificates on the
agent host. With TLS Mode `verify_ca` or `verify_identity` the plug-in trusts the certificates in that file and
nothing else. User guide [2.5](prerequisites.md#25-tls) has the procedure.

- **A target already set to `verify_ca` or `verify_identity` goes Down after the upgrade until it has a CA
  Certificate File.** Before, those modes were not supported, and the collections checked the server's certificate
  against the trust store of the agent's Java runtime. That trust store is no longer read. Every metric group
  reports `TLS_CA_FILE: TLS Mode verify_ca and verify_identity need the CA Certificate File property`. Set the
  property, or set TLS Mode to `required`. Targets on `required`, `disabled` or an empty TLS Mode are not affected.
- **A failed certificate check is named.** The target is Down, and Monitoring Readiness and each metric group's
  collection error read `TLS_CA_FILE`, `TLS_CA_NOT_TRUSTED`, `TLS_HOST_MISMATCH` or `TLS_CERTIFICATE_EXPIRED`
  with one sentence of explanation. Before, the driver reported these as `Communications link failure`.
- **ClusterSet health runs in the verify modes.** MySQL Shell is given the same CA Certificate File. Before, a
  ClusterSet target in either mode always reported `TLS_TRUSTSTORE_REQUIRED`. That reason now means the CA
  Certificate File is empty or unusable.
- **New `fallback_reason` value `TLS_VERIFY_FAILED`,** reported when MySQL Shell rejects a member's certificate.
  The `ClusterSetHealth.fallback_reason` WARNING fires for it. Notification rules keyed on the reason may want it.
- **The Run EXPLAIN job type moves from version 1.4 to 1.5.** It passes the CA Certificate File to the job.
- **The onboarding script accepts both modes.** A database, cluster or ClusterSet row takes `ca_file=<path>` in
  `notes`. The `ts_dir` and `ts_type` columns stay rejected: the plug-in does not read JKS or PKCS12 truststores.

No metric group, column or threshold of the MySQL Database or MySQL InnoDB Cluster type changes. The metadata
versions move because of the new property; deploy the plug-in to the OMS and the agents as for any metadata change.

### Group Replication flow control on the Cluster target (MySQL InnoDB Cluster 2.4 to 2.5)

A new metric group, Group Replication Flow Control (`GrFlowControl`), and a Flow Control page on the Cluster target report,
for each group member, the certifier and applier queue depths, the change since the previous collection in transactions
checked, conflicts detected, remote transactions applied, local transactions proposed and local transactions rolled back,
a conflict percentage and, on the connected member's row only, the `group_replication_flow_control_*` settings (user guide
5.2).

- **Metadata.** `ip_mysql_cluster` `META_VER` 2.4 to 2.5, in the target and the collection file. One group is appended; no
  existing column, key, threshold or schedule changes.
- **No alert conditions.** The group ships none. The queue-depth alerts stay the Group Member Stats thresholds, warning above
  100 and critical above 1,000.
- **First collection.** The change columns are empty for the first collection after the upgrade, then fill. A column is also
  empty for a window in which its counter restarted or the connected member changed.
- **Plain Group Replication.** The group reads no InnoDB Cluster metadata, so it collects on a group that is not an InnoDB
  Cluster. It needs no new privilege.
- **After the upgrade.** The group populates only after an OMS restart, as for any appended group.

### The server flavor is recorded (MySQL Database 3.4 to 3.5)

The InstanceInfo group gains a `flavor` column that reads `MySQL` or `MariaDB`, and the Configuration page shows it as the
Server of the Instance area. The plug-in now reads the flavor from the server's version string before it chooses a
version-specific statement, and Monitoring Readiness names the server by its flavor and version. Collection on MySQL servers
is unchanged. MariaDB is a supported platform; the metric groups that are not collected or stay empty on MariaDB are
listed in the user guide ([4.4](targets-and-properties.md#44-autodiscovery)).

- **Metadata.** `ip_mysql_database` `META_VER` 3.4 to 3.5, in the target and the collection file. One column is appended
  to InstanceInfo; nothing else changes.
- **After the upgrade.** The column fills only after an OMS restart, as for any appended column.

### Batch collection, optional and off by default (no metadata change)

Batch collection starts one Java process per target instead of one per collection, and serves the target's later
collections over one held MySQL connection. It is switched on in `collection-throttle.conf` in
`<agentStateDir>/ip_plugin/xmys/` (user guide [2.11](prerequisites.md#211-batch-collection-one-java-process-per-target-optional)). With no file the plug-in starts one process per collection, exactly as
before, so an upgrade changes nothing until you create the file.

- **Memory.** A collection helper starts with a 32 MB heap and stays near 85 MB resident for its lifetime. The guide gives the
  figure for the default 25 helpers.
- **Connector/J range warning.** With batch collection on, the out-of-range driver warning described below returns when
  a helper starts, not once per collection.

### Every collection Java process starts with short-lived-process flags (no metadata change)

The collection launcher starts each collection Java process with `-XX:+IgnoreUnrecognizedVMOptions -XX:TieredStopAtLevel=1
-XX:+UseSerialGC`. On the lab host that ran about 80 collection processes a minute this cut the CPU time of a launch by
18 to 33 percent. Jobs keep the old command line. The collector flag is left out when `JAVA_TOOL_OPTIONS`,
`_JAVA_OPTIONS` or `JDK_JAVA_OPTIONS` on the agent host already selects a collector, because the agent's Java 8 refuses two.
No operator action.

### A Connector/J outside the supported range is named in the log (no metadata change)

The plug-in's linkage with MySQL Connector/J is now tested against 8.4.0 and 9.7.0, the ends of the supported range, 8.4.0
through 26.10.x. A driver outside that range is not refused: collection continues, and the plug-in log names the driver
version and the range, at most once every 24 hours on each agent (user guide [2.9](prerequisites.md#29-mysql-connectorj-on-agent-hosts)).

### The MySQL Router REST call ignores JVM proxy settings (no metadata change)

The REST call to a MySQL Router always connects directly. A JVM-wide HTTP, HTTPS or SOCKS proxy setting on the agent host
(for example in `JAVA_TOOL_OPTIONS`) no longer sends the call to a proxy that cannot reach a Router on a private address.
The agent host needs a direct TCP path to the Router's REST port (user guide [2.10](prerequisites.md#210-mysql-router-rest-api)).

### The console shows every time in one time zone (no metadata change)

Times in the console are shown in the browser's time zone, and each page names the zone once in a "Times in" caption. The
console no longer mixes a labeled GMT time with the browser's. Console text that refers to the guide reads "User Guide §N.N". Collected values are unchanged.

### Bundled Apache Log4j 2 moves from 2.25.5 to 2.26.1 (no operator action)

Listed for the record: the plug-in's program (`ip_oem_mysql.jar`) bundles Apache Log4j 2 for its own logging, and this
release moves it from 2.25.5 to 2.26.1. GA already shipped 2.25.5, which carries the fix for CVE-2026-49844 (fixed in
2.25.5 and 2.26.1), so this is a version currency change and not a vulnerability fix.

- No operator action. Log4j 2.26.1 is compiled for Java 8, the Java the agent runs, and the upgrade itself changes
  neither logging configuration file.
- `THIRD-PARTY-NOTICES.txt` and the SBOM delivered with the plug-in list `log4j-api` and `log4j-core` 2.26.1.

## GA (24.1.10.0.0 / 13.5.10.0.0)

**Target metadata moves again (`META_VER`, from the last pre-release drop: MySQL Database 2.8 to 3.4, MySQL InnoDB Cluster 1.6 to 1.8, MySQL InnoDB ClusterSet 1.4 to 1.7).**
This release changes units and labels on the three target types, adds columns, and changes a default threshold, all of which
are collection metadata. Deploy to the **OMS first, restart it, then the agents**; an agent-only deploy leaves the previously
activated collection in place while EM reports success. GA is a fresh install: no earlier build upgrades in place to it,
so targets are created new at GA and get everything below from creation, with nothing to do (user guide [3.4](install-and-upgrade.md#34-upgrading) and 4.7).
What differs from the last pre-release drop:

- **Units.** Columns that carry a quantity now have their real Enterprise Manager unit (bytes, seconds, milliseconds,
  microseconds, hours, days, percent) instead of `NA`; plain counts, flags, coded settings and identifiers stay `NA`. Collected
  values are unchanged, so history and thresholds carry over, but a chart or report that formatted a column as a bare number
  may now show a unit.
- **Labels.** Labels now state what a flag's 1 means, what a coded column's values are, that `-1` means unknown or not
  assessed, whether a value is a `(setting)` or `(current)`, and the window a computed figure covers (user guide [6.3](metrics-reference.md#63-naming-conventions)). Status-counter groups
  are labeled `(cumulative since server start)`. Anything that matches a metric by its display label, rather than by its internal
  name, needs the new text; internal metric and column names are unchanged.
- **New columns.** Columns are added at the end of their groups, never reordered: an explicit "not available" flag beside
  every column that used to report a missing value as 0 (for example `backup_history_visible`, `never_expires`,
  `lag_measured`), and a real lock-wait age (`waiting_seconds`) on the InnoDB row lock group (from `INNODB_TRX.trx_wait_started`) and the time in the wait state on the metadata lock group (`PROCESSLIST_TIME`). Without the
  `PROCESS` privilege, which is in the documented grant set (user guide [2.4](prerequisites.md#24-the-monitoring-user)), every lock-wait age reads -1.
- **Monitoring Readiness metrics.** MySQL Database gains `readiness_detail`, a real-time-only metric the Monitoring Readiness
  page reads (it is probed live and never collected or stored), and `readiness_summary`, one row collected hourly that counts
  features by status for the Home page; MySQL InnoDB ClusterSet gains `readiness_detail`. Neither carries an alert condition.
  Targets created at GA have them from creation; there is nothing to configure. The checks are read-only: the statement that
  would fix a check is shown on the page, and the plug-in never runs it.
- **Tables and Indexes metrics.** MySQL Database gains three groups, `TableStorage`, `IndexStorage` and `IndexSummary`, each collected hourly and kept as history, with no alert condition. `TableStorage` and `IndexStorage` hold the 500 largest tables and indexes plus one `/other/` row and one `/system/` row (the MySQL-owned schemas) so totals stay complete; `IndexSummary` is one row counting full-scan tables, unused indexes and redundant indexes from the sys schema. A size or count the server does not expose is blank, never 0: index sizes are InnoDB only, and each `IndexSummary` count is blank with a reason when the account cannot read its sys view or performance_schema table I/O is off.

  Targets created at GA have the groups from creation. Reading them uses the certified grant; the account must be able to read `information_schema`, `sys` and `mysql.innodb_index_stats` (`SELECT ON *.*` covers all three). On a server with very many tables the hourly read of `information_schema` is the cost to know about; MySQL 8 serves it from its statistics cache.
- **DR Promotion Ready does not fire on "not assessed".** `ClusterSetHealth.dr_promotion_ready` is CRITICAL on `EQ 0`
  only, and a ClusterSet target created at GA carries that condition from creation. A ClusterSet monitored without MySQL
  Shell, or where MySQL Shell could not be used, reports -1 (not assessed) and `health_status` `UNKNOWN` instead of a false 0.
  One consequence: a 0 to -1 transition clears a real DR CRITICAL. If readiness was failing (0) and MySQL Shell then becomes
  unusable, the incident clears although nothing was fixed. The clear message says only that no failure is being reported:
  check `health_status`. The `fallback_reason` WARNING (below) is what tells you MySQL Shell has broken.
- **New WARNING on `ClusterSetHealth.fallback_reason`.** New ClusterSet targets carry it from creation. It raises after two
  consecutive collections when MySQL Shell could not be used for a reason an operator can fix (`AUTH_FAILED`, `TIMEOUT`,
  `UNREACHABLE`, `MEMBER_UNREACHABLE`, `KERBEROS_TICKET`, `KERBEROS_CONFIG_UNREADABLE`, `TLS_TRUSTSTORE_REQUIRED`,
  `PARSE_FAILED`). It stays quiet for reasons that describe how the target is set up (`MYSQLSH_NOT_FOUND`,
  `SOCKET_CONNECTION`, `KERBEROS_NOT_SUPPORTED`, `KERBEROS_CLIENT_UNAVAILABLE`), and a target that is not part of a
  ClusterSet (`NOT_A_CLUSTERSET`) reports no row at all. Notification rules keyed on `fallback_reason` may want it.
  When MySQL Shell succeeds, `fallback_reason` reads **`NONE`** (the Open Beta drops left it empty, which Enterprise Manager
  stores as no value, so a fired WARNING never cleared). The WARNING now clears on the first successful collection. A
  script or rule that tested for an empty `fallback_reason` should test for `NONE`.
- **An unreachable primary cluster is "not assessed", not "not ready".** When the agent host cannot reach any member of the
  primary cluster, MySQL Shell still answers through a replica-cluster member, but it reports the primary's state as
  `UNKNOWN`. The Open Beta drops counted that as an unhealthy primary and raised the DR Promotion Ready CRITICAL although
  the ClusterSet could be healthy. GA reports it as `MEMBER_UNREACHABLE`, with `dr_promotion_ready` at -1 and
  `health_status` `UNKNOWN`, and the `fallback_reason` WARNING names the cause. A replica cluster Shell cannot reach still
  reads not ready (0).
- **Console-only descriptions.** Metric descriptions appear in the console and are not passed to an AI agent by Enterprise
  Manager's MCP server (user guide [6.3](metrics-reference.md#63-naming-conventions)), which is why the meaning now sits in the label.

**Last Seen removed from the three statement groups.** `SysStatementByLatency`, `SysStatementByExecCount` and
`SysStatementByFirstSeen` no longer carry `last_seen`, and the Query Analyzer grid no longer shows a Last Seen column. It was a
microsecond-timestamp string that changed on almost every collection, and it accounted for about 98% of this target type's rows
in the repository's string-history table (`EM_METRIC_STRING_HISTORY`). `first_seen` stays. This ships with the `META_VER` bump
of the same release, so deploy to the **OMS first, restart it, then the agents**.

**Collection connections open with the default schema `performance_schema`.** The plug-in's JDBC metric collections now connect with `performance_schema` as their default schema, so the statements they run are recorded under it in the digest tables and Home's Top SQL and Query Analyzer hide them by default (user guide [5.1](monitoring-pages.md#51-mysql-database-pages); a checkbox shows them again). The certified grant (`SELECT, PROCESS, REPLICATION CLIENT ON *.*`, [Prerequisites](prerequisites.md#24-the-monitoring-user) section 3) already covers it, so no grant changes. If the monitoring account cannot use the `performance_schema` database (a grant that does not reach it) or the server has no such database, the plug-in connects with no default schema instead and its own statements stay visible on both pages.

It tries the schema again an hour later, and the agent's plug-in log warns once per target per process and again at each hourly re-probe (more often while collections overlap). Sessions the plug-in opens now show `performance_schema` as their schema in Database Processes. Statements the plug-in ran before this release were recorded with no schema and stay visible until the digest table is reset (`TRUNCATE TABLE performance_schema.events_statements_summary_by_digest`) or MySQL restarts. Query Analytics Trends counts every statement, as before.

## Open Beta drop 10 (2026-09-16)

The second Open Beta drop. No customer received drop 9, so this is the first drop anyone installs: a first install
follows [chapter 3](install-and-upgrade.md#installing-the-plug-in) of the user guide, and the one entry below that applies to it is the Connector/J step. The rest
matters when you move to this drop from an earlier build.

**MySQL Database target metadata moves in this drop (`META_VER` 2.6 to 2.7).** Two default thresholds are added on the wait
metrics (user guide [7.1](alerts-and-thresholds.md#71-default-thresholds)): `WaitProfile.avg_wait_us` and `WaitProfileSummary.top_wait_class`. Because this is a collection-metadata
change, deploy to the **OMS first, restart it, then the agents** — an agent-only deploy leaves the previously activated collection
in place, and EM will report success while the new conditions never activate. Verify with
`emcli get_threshold -target_name=<target> -target_type=ip_mysql_database -metric_name=WaitProfileSummary` after the cycle.
Existing targets keep any thresholds an operator has already edited; the new ones apply to targets created after the upgrade.

*Known behavior, by design:* `avg_wait_us` is a threshold on a keyed metric, so Enterprise Manager evaluates it per wait event
and can open one incident per event name. That is deliberate — the incident names the event that is stuck, which is the
actionable detail — but on a host with several slow devices it means several incidents rather than one.

### MySQL Connector/J is no longer bundled: place it on every agent host before deploying this drop to agents

The plug-in no longer carries the MySQL JDBC driver. Each agent host that monitors a MySQL target needs exactly one
`mysql-connector-j-*.jar` in `<agentStateDir>/ip_plugin/xmys/lib/` (user guide [2.9](prerequisites.md#29-mysql-connectorj-on-agent-hosts): `emctl status agent` prints
`<agentStateDir>` as **Agent Home**; 8.4.0 is the tested version, SHA-256 in the guide). The directory is outside the
plug-in's own directories, so it survives upgrades and undeploys.

- **Order matters:** place the jar, then deploy this drop to the agent. An agent upgraded without it stops every MySQL
  collection it runs with `MySQL Connector/J not found: no mysql-connector-j-*.jar in ... Place exactly one Connector/J
  jar there.` until the jar is in place; collection resumes on the next cycle, nothing needs restarting.
- **Run EXPLAIN** (job type `MySQL - Run Explain Plan`, now version 1.4) runs through the same launcher and reads the same
  directory. Its Host Preferred Credential must run as a user that can read the jar and the plug-in's scripts directory,
  and when it switches user through `sudo` it must keep the agent's environment: `env_reset` without `env_keep` fails the
  job with `EMSTATE is not set in the job step`. Upgrade the agents in the same window as the OMS: the job type is
  OMS-side metadata, so with the OMS upgraded and an agent still on an earlier drop, Run EXPLAIN against that agent's
  targets fails with Perl's "Can't open perl script" until the agent is upgraded.
- The job step never creates the driver directory; the agent's collections do, as the agent owner, or you create it as
  in the guide.

### Socket targets no longer need a human login after a mysqld restart

A socket target used to be able to go Down after every `mysqld` restart (or `FLUSH PRIVILEGES`) and stay Down until something else logged into the monitoring account by another path — MySQL treats a Unix-socket connection as already secure and expects a cleartext password during `caching_sha2_password` full authentication, but the driver only sent the password that way inside TLS, so it sent an RSA-encrypted form that the server rejected on a socket every time.

Now, a socket connection loads a socket-aware `caching_sha2_password` client plug-in (`authenticationPlugins`, replacing the driver's built-in one for socket connections only) that sends the cleartext password over the socket the same way the driver already does inside TLS. Full authentication completes on its own after a restart — no TLS involved, no operator action, and TLS Mode's meaning is unchanged (user guide 2.5/2.6). **No operator action** — with one exception: a socket target whose Unix Socket Path is a proxy listener (MySQL Router `socket=`, ProxySQL) rather than `mysqld`'s own socket must be repointed at the proxy's TCP port, because the server does not treat a proxied socket as a secure transport (user guide [2.6](prerequisites.md#26-unix-socket-connections)).

### Cluster and ClusterSet targets accept endpoint lists

`(Router) Host` and `(Router) Port` on both container types now accept comma-separated lists (user guide [4.1](targets-and-properties.md#41-target-properties)). No target metadata changed, so an agent-side deploy is sufficient and existing single-endpoint targets are unaffected. **No operator action.**

### ClusterSet health names an unreachable member: new `fallback_reason` value `MEMBER_UNREACHABLE`

A ClusterSet target whose agent host could reach one listed endpoint but not another member that Group Replication still
considered online used to fall back with `fallback_reason` `PARSE_FAILED` (or `TIMEOUT` once several members were
unreachable), which pointed at the wrong remedy. It now reports **`MEMBER_UNREACHABLE`**, with the remedy in user guide [2.2](prerequisites.md#22-mysql-shell-for-cluster-and-clusterset-targets):
open a path from the agent host to every member of every cluster on its MySQL port, not only to the members listed on the
target. Two related changes ship in the same fix: a listed endpoint that is not part of a ClusterSet no longer stops the
endpoint loop (the next endpoint is tried, and `NOT_A_CLUSTERSET` is reported only when every endpoint says so), and the
MySQL Shell process budget now reserves time for the AdminAPI's status fan-out to every member, so a single-endpoint health
check can take up to 60 seconds rather than 30 before it reports (user guide [4.1](targets-and-properties.md#41-target-properties)). No target metadata changed; an agent-side
deploy is sufficient. **Operator action only if you match on `fallback_reason`:** an incident rule, notification or script
that keyed on `PARSE_FAILED` or `TIMEOUT` to catch an unreachable member should add `MEMBER_UNREACHABLE`.

### Compliance results change: the privilege rules now see role-granted privileges

The `SecurityAccounts` configuration snapshot now reports **effective** privileges. Every `has_*` privilege flag counts the
account's own grants plus every role it can reach (roles granted to it, at any nesting depth, and the server's
`mandatory_roles`), and `has_mysql_schema_write` honors partial revokes on the `mysql` schema. The seven account-privilege
rules in the MySQL Security Standard (Over-Privileged Accounts, Accounts With Grant Option, Accounts With File Privilege,
Accounts With Process Privilege, Accounts With Shutdown Privilege, Accounts With Super Privilege, Accounts With MySQL Schema
Write Access) evaluate those flags, so after the first configuration snapshot on this drop (24-hour schedule, user guide [9.2](compliance-rules.md#92-associating-standards-and-reading-results))
they can report violations for accounts that hold a privilege only through a role, and a target's Security Standard score
can drop without anything having changed on the server. The rules' advice now includes the role path (`SHOW GRANTS FOR ...
USING ...`; revoke the role, or strip the privilege from the role). MySQL 5.7 has no roles and keeps a direct-only result of
the same shape. No new columns and no target metadata change, so an agent-side deploy is sufficient. **Operator action:**
review new Security Standard violations after the first snapshot as findings rather than regressions. Roles are still listed
as accounts in the snapshot, as before.

### JDBC URL injection remediation (security)

The plug-in built its JDBC connection URL by concatenating the target's `Host`
and `Port` properties as it received them. Those values are controlled by the
target definition, so a `?`, `/` or `#` in one of them ended the host part of
the URL early and let the rest of the value be read as driver properties: the
`sslMode` and timeouts the plug-in sets could be dropped (a TLS downgrade), and
driver options such as `allowLoadLocalInfile` or `autoDeserialize` could be
switched on. Every `Host` entry must now be a hostname, an IPv4 address or a
bracketed IPv6 literal; every `Port` entry a number from 1 to 65535; a list may
hold at most 16 entries. An entry that fails the rule stops the connection with
a message that does not echo the value.

- No operator action beyond upgrading. A target whose `Host` or `Port` already
  carried such a character was never connecting to the server it named; it now
  reports the rejection instead of connecting somewhere else.
- Redirecting a target to another server was always available to anyone allowed
  to edit its properties. This fix removes what a crafted value could add on
  top: the TLS downgrade and the driver options.
- The two DEBUG lines introduced with endpoint lists pass through the same
  control-character sanitizer as the process arguments (previous entry below).

## Open Beta drop 9 (2026-09-01)

The first drop of the Open Beta. If this is your first install there is nothing
to do on this page — follow [chapter 3](install-and-upgrade.md#installing-the-plug-in) of the user guide instead. What follows
matters when you move to this drop from an earlier one.

### License enforcement: a MySQL Database target without an Active license stops collecting

From this drop every MySQL Database target needs a valid license key in
its **License Key** property (guide [4.1](targets-and-properties.md#41-target-properties)). While the `License` metric's status
is anything but `Active`, **every other metric group on that target reports a
collection error** (`Collection stopped by license status: …`) — each group at
its own interval, so an unkeyed target shows roughly a hundred metric
collection errors within a day, not one — and the target raises a CRITICAL
incident. Availability (`Response`) keeps reporting, so the target stays Up.
Configuration snapshots stop with the rest, so configuration history and
compliance scoring reflect the last snapshot taken while licensed (or nothing,
for a new target) until a key is accepted. Collections resume at their next
interval once a key is accepted. Cluster and ClusterSet targets are not
licensed targets and are unaffected. **Action: have the license keys to hand
and enter them on every MySQL Database target as soon as its agent is
upgraded** — keys can be set before the upgrade (the property is ignored by
older drops), which avoids the error burst entirely.

### This drop moves the MySQL Database target metadata

Licensing adds the `License` metric group, its collection item and two default
thresholds to the MySQL Database target type, and the license check adds its
properties to every instance metric. Enterprise Manager activates target-type
metadata on the OMS side, so this drop needs the full cycle — **deploy to the
OMS → let the OMS restart → deploy to agents** — rather than an agent-only
deploy. Skipping the restart does not fail the deploy: every step can report
Success while Enterprise Manager keeps the previous metadata active.

An agent left on the previous drop carries no `License` metric at all: the group
shows no data and its `licensed` / `days_remaining` incidents never raise. Deploy
the agent side in the same maintenance window as the OMS side (guide [3.4](install-and-upgrade.md#34-upgrading)).

Verify afterwards, against the beta target type:

```
emcli get_threshold -target_name="<database target>" -target_type=ip_mysql_database_beta
```

The `License` conditions — `licensed` and `days_remaining` — must be listed. If
they are not, the metadata was stored but not activated: repeat the OMS deploy,
let the restart finish, and redeploy to the agents.

The MySQL Cluster and MySQL ClusterSet target types are unchanged in this drop.
Chapter [3.4](install-and-upgrade.md#34-upgrading) of the user guide remains the authoritative upgrade procedure.

### Log injection remediation (security)

The plug-in logged its process arguments as it received them. Those arguments
carry target-property values that the target definition controls — host, socket
path, Kerberos configuration file — so a carriage return or line feed in one of
them could forge whole log lines, and an escape character could inject terminal
escape sequences into anything reading the agent log. Every ISO control character
is now replaced with `_`, width-preserving, so the substitution is visible rather
than silent.

- No operator action beyond upgrading.
- Credentials were never among those arguments: they travel by environment
  variable on the metric path and by stdin on the job path.
- Bundled third-party libraries are updated to their current patch levels.
