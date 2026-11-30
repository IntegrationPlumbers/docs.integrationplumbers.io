# MySQL plug-in for Oracle Enterprise Manager: AI troubleshooting guide

This file is written to be loaded into an AI assistant, and to be read by a database administrator. It is self-contained: the assistant needs no other document to use it.

## How to use this file

**What the plug-in is.** The MySQL plug-in for Oracle Enterprise Manager, made by Integration Plumbers, monitors MySQL from an Enterprise Manager management agent. The agent connects to MySQL over JDBC with an ordinary read-only account and runs every collection. Nothing is installed on the database host.

**The three target types.**

| Target type | What it represents |
|---|---|
| MySQL Database | One MySQL server instance, standalone or a member of a cluster |
| MySQL InnoDB Cluster | One InnoDB Cluster, or the Group Replication group behind it, as a whole |
| MySQL InnoDB ClusterSet | One InnoDB ClusterSet: a primary cluster, its replica clusters and the replication between them |

**The Monitoring Readiness page.** The console has a Monitoring Readiness page for MySQL Database, MySQL InnoDB Cluster and MySQL InnoDB ClusterSet targets. It runs read-only checks under the target's monitoring credentials when it opens and each time you choose Refresh. For each check it shows a status, the current value, the required value and a detail text. The detail text can include a SQL statement to run. The page never runs a statement itself.

**To use this file with the page.**

1. Open the target's Monitoring Readiness page and choose Refresh.
2. Copy every check that is not OK: its panel name, label, status, current value, required value and detail text.
3. Give this file and those results to your assistant, with the MySQL server version and the Enterprise Manager version.
4. Find each check below by its section id and item id, which are in the headings.

**Every statement in this file is for an administrator to review and run.** The plug-in changes nothing on the server. The monitoring account has no write privilege, so a fix statement fails if you run it as that account. Run it as an account with the privilege the statement needs, after checking it against your own change process.

**Remove secrets before you share anything.** Passwords and license keys must not appear in text you send to an assistant or to support. The plug-in removes passwords it knows about from the page text, but check the text yourself.

## Status words

The collector emits one of four statuses per check. The page shows them with these words.

| Collector status | Page word | Meaning |
|---|---|---|
| `ok` | OK | The check ran and the requirement is met. |
| `warn` | Attention | The feature works but something is missing or limited, or an optional check is not met. |
| `fail` | Not functional | A required check ran and failed. The pages that depend on it are empty or wrong. |
| `unknown` | Unknown | The check did not run or could not decide. Unknown means not checked. It is never a pass. |

Each check is either required or optional. An optional check that fails counts as Attention, never Not functional. A panel shows the worst status of its checks, in the order Not functional, Attention, Unknown, OK. The line above the panels says all features are ready only when every panel is OK.

## When the page shows nothing was verified

The page shows one of three Unknown states for the whole page when it has no check results. In each, nothing was verified, and no check is reported as ready.

| What the page says | Meaning | What to do |
|---|---|---|
| "The readiness check could not be read, so nothing was verified. Check that the target is up and its agent is reachable, then press Refresh." | The read failed. | Check that the target is Up and that its agent is running and reachable from the OMS (`emctl status agent` on the agent host). Choose Refresh. |
| "The readiness check did not answer within 60 seconds, so nothing was verified. The agent may be busy or unreachable. Press Refresh to try again." | The read timed out after 60 seconds. | Check that the agent is not overloaded. See the sizing rule in the Prerequisites chapter of the user guide. Choose Refresh. |
| "The readiness check returned no results, so nothing was verified. The usual cause is that the MySQL Connector/J driver is not installed on the agent host; see User Guide §2.9. Press Refresh to try again." | The check ran and returned no rows. | Check that exactly one `mysql-connector-j-*.jar` is in the agent's plug-in driver directory. See "MySQL Connector/J not found" below. |

## Readiness checks

The checks below are the complete set the collector emits. A MySQL Database target emits sections `connection`, `performance_schema`, `sys_schema`, `backup` and `license`. A MySQL InnoDB ClusterSet target and a MySQL InnoDB Cluster target emit sections `connection`, `mysql_shell` and `mysql_router`. On a Cluster target the MySQL Shell checks are about Cluster Health, which reports `NOT_ASSESSED` without a usable MySQL Shell; a Cluster target has no repository rollup to fall back to.

Each check is a row with a section id and an item id. The privilege checks are in section `connection`, shown in the panel Connection and privileges.

| Panel (section id) | Check label (item id) | Required | Applies to |
|---|---|---|---|
| Connection and privileges (`connection`) | Database connection (`database_connection`) | yes | Database, Cluster, ClusterSet |
| Connection and privileges (`connection`) | PROCESS privilege (`process_priv`) | yes | Database |
| Connection and privileges (`connection`) | REPLICATION CLIENT privilege (`replication_client_priv`) | yes | Database |
| Connection and privileges (`connection`) | Read access to performance_schema (`select_perf_schema`) | yes | Database |
| performance_schema (`performance_schema`) | performance_schema enabled (`enabled`) | yes | Database |
| performance_schema (`performance_schema`) | Statement digest consumers (`statements_digest_consumer`) | yes | Database |
| performance_schema (`performance_schema`) | Statement instruments (`statement_instruments`) | yes | Database |
| performance_schema (`performance_schema`) | Wait instruments (`wait_instruments`) | optional | Database |
| performance_schema (`performance_schema`) | Memory instruments (`memory_instruments`) | optional | Database |
| sys schema (`sys_schema`) | sys schema installed (`installed`) | yes | Database |
| Backup tool (`backup`) | Backup tool history (`backup_tool`) | optional | Database |
| Plug-in license (`license`) | Plug-in license (`license_active`) | yes | Database |
| MySQL Shell (`mysql_shell`) | MySQL Shell (mysqlsh) on the agent host (`mysqlsh_installed`) | optional | Cluster, ClusterSet |
| MySQL Shell (`mysql_shell`) | MySQL Shell version (`mysqlsh_version`) | optional | Cluster, ClusterSet |
| MySQL Shell (`mysql_shell`) | ClusterSet AdminAPI connection shape (`adminapi_connection_shape`) | optional | Cluster, ClusterSet |
| Registered MySQL Routers (`mysql_router`) | Registered MySQL Router versions (`router_versions`) | optional | Cluster, ClusterSet |

### How to read an Unknown reason

An Unknown check puts its reason in the Current column. These are the reasons the collector uses.

| Current value | Meaning |
|---|---|
| `not checked: connection failed` | The database connection failed, so every check that needs it was not run. Fix the connection first. |
| `not checked: performance_schema is OFF` | `performance_schema` is off, so the consumer and instrument checks cannot be read. Fix `performance_schema enabled` first. |
| `not checked: probe did not run` | The collector did not run that probe. Choose Refresh. If it repeats, send the page results to support. |
| `not checked: <reason>` | A privilege probe was not run and gave its reason. |
| `undetermined: <message>` | The probe ran and failed for a reason other than a missing privilege or object. The message is the server's, on one line, cut to 200 characters. Read it as the evidence. |
| `undetermined: ...` followed by a fixed sentence | The probe ran and returned something the check cannot decide on. Each such sentence is listed under the check it belongs to. |

### Section `connection`, item `database_connection`: Database connection

- **Required value:** connect with the monitoring credentials.
- **Status rules:** `ok` when the connection succeeds; `fail` when it does not.
- **Symptom, OK:** the Current column reads `connected as <account>, MySQL <version>, <transport>`. The transport reads like `TCP, TLS required`, `TCP, TLS off`, `Unix socket, TLS off` or `TCP, Kerberos, TLS off`.
- **Symptom, Not functional:** the Current column holds the connection error, or `not connected`. An error that starts `TLS_` is a failed certificate check and has its own entry under "TLS certificate verification failures" below. The detail says the live checks could not run. Every other check on a MySQL Database target is then Unknown with `not checked: connection failed`.
- **Likely causes:** the server is down; no network path from the agent host to the server's port; the monitoring account is wrong or its host clause does not match the agent's address as MySQL sees it; TLS Mode `required` against a server that cannot encrypt; an anonymous account shadowing the monitoring account; Connector/J missing; for a ClusterSet target, the Router or member endpoint is wrong.
- **How to confirm:** from the agent host, as the agent's operating-system user, try the same account with the `mysql` client over the same transport. Then list anonymous accounts:

```sql
SELECT user, host FROM mysql.user ORDER BY user, host;
```

- **Fix:** open the network path on the server's port (default 3306); create the monitoring account for the right host clause (see "Connection failures" below); remove or avoid an anonymous account that shadows it; install Connector/J.
- **What it affects:** everything. No collection runs without a connection.

### Section `connection`, item `endpoint_`: Endpoint N

One check per entry of an endpoint list, named `endpoint_1`, `endpoint_2` and so on in the order of the list. A target with one endpoint has none. They appear on the Monitoring Readiness page of a Cluster or ClusterSet target.

- **Required value:** accepts a TCP connection from the agent host.
- **Status rules:** `ok` when the endpoint accepts the connection; `warn` when it does not. The check is never mandatory, because the target is monitored through any endpoint that answers.
- **Symptom, OK:** the Current column reads `reachable`, or `reachable, in use by this check` for the endpoint the connection went through. The Database connection check names the same endpoint after `through`.
- **Symptom, Needs attention:** `refused (ConnectException)`: the host answered and nothing listens on that port. `timed out (SocketTimeoutException)`: no answer within the connect timeout. `unreachable (<class>)`: the host name did not resolve, or there is no route to it.
- **Likely causes:** the member or Router is stopped; a firewall drops the agent host's packets; the entry names the wrong host or port; with 11 or more endpoints the connect timeout is 3 seconds or less, which a slow path can exceed.
- **How to confirm:** from the agent host, open a TCP connection to the host and port, for example `nc -vz <host> <port>`.
- **Fix:** start the member or Router, open the path from the agent host, or correct the entry in the target's (Router) Host and (Router) Port.
- **What the check does not show:** it makes no login, so a reachable endpoint can still refuse the monitoring account. The Database connection check covers the login.

### Section `connection`, item `process_priv`: PROCESS privilege

- **Required value:** `PROCESS`.
- **Status rules:** `ok` and Current `granted` when the privilege probe succeeds; `fail` and Current `missing` when the server denies it; `unknown` for any other outcome.
- **What it affects:** the InnoDB and Sessions pages (InnoDB engine state and other sessions).
- **Fix:** the detail text carries the statement, written for the monitoring account as the server reports it. Run it as an administrator.

```sql
GRANT PROCESS ON *.* TO '<monitoring user>'@'<host>';
```

### Section `connection`, item `replication_client_priv`: REPLICATION CLIENT privilege

- **Required value:** `REPLICATION CLIENT`.
- **Status rules:** same as `process_priv`.
- **What it affects:** the Replication and binary log pages (binary log and replication status).
- **Fix:**

```sql
GRANT REPLICATION CLIENT ON *.* TO '<monitoring user>'@'<host>';
```

- **Version note:** the plug-in reads binary log status with `SHOW BINARY LOG STATUS` on MySQL 8.4.0 and later, and with the older `SHOW MASTER STATUS` before 8.4.0. The privilege is the same for both. You do not choose the statement; the plug-in does.

### Section `connection`, item `select_perf_schema`: Read access to performance_schema

- **Required value:** the SELECT privilege on `performance_schema`.
- **Status rules:** same as `process_priv`.
- **What it affects:** most pages read `performance_schema`.
- **Fix:**

```sql
GRANT SELECT ON performance_schema.* TO '<monitoring user>'@'<host>';
```

The documented monitoring user has a global `SELECT, PROCESS, REPLICATION CLIENT` grant on `*.*`, which covers all three privilege checks. A missing privilege here usually means the account was created with a narrower grant than the documented one:

```sql
CREATE USER 'em_monitoring'@'%' IDENTIFIED BY '<strong password>';
GRANT SELECT, PROCESS, REPLICATION CLIENT ON *.* TO 'em_monitoring'@'%';
```

No `SUPER` and no write privilege is needed. The account's host clause has to match the agent's address as MySQL sees it. A socket connection arrives as `localhost`.

In every grant above, `<monitoring user>` and `<host>` stand for the account shown in the Current column of the connection row. The plug-in writes the account into the statement for you, so copy the statement from the page when you can.

### Section `performance_schema`, item `enabled`: performance_schema enabled

- **Required value:** `ON at startup`.
- **Status rules:** `ok` and Current `ON` when the server reports it on; `fail` and Current `OFF` when it reports it off; `unknown` when the probe fails or returns no value (`undetermined: the server returned no value`).
- **Likely cause of OFF:** `performance_schema` is a startup option. It cannot be switched on while the server runs.
- **How to confirm:**

```sql
SHOW VARIABLES LIKE 'performance_schema';
```

- **Fix:** set `performance_schema=ON` in the server configuration file and restart the server. On a managed service such as Amazon RDS, set it in the parameter group; the change takes effect at the next reboot.
- **What it affects:** Query Analyzer, Top Waits, Memory, File I/O and the lock pages. While it is OFF, the consumer and instrument checks show `not checked: performance_schema is OFF`.

### Section `performance_schema`, item `statements_digest_consumer`: Statement digest consumers

- **Required value:** `global_instrumentation=YES, statements_digest=YES`.
- **Status rules:** `ok` when both consumers are `YES`; `fail` when either is not; `unknown` when `setup_consumers` does not list both (`undetermined: setup_consumers did not list both consumers`).
- **Current value reads like:** `global_instrumentation=YES, statements_digest=NO`.
- **How to confirm:**

```sql
SELECT NAME, ENABLED FROM performance_schema.setup_consumers
WHERE NAME IN ('global_instrumentation', 'statements_digest');
```

- **Fix:**

```sql
UPDATE performance_schema.setup_consumers SET ENABLED = 'YES' WHERE NAME IN ('global_instrumentation', 'statements_digest');
```

This change is lost at restart. To keep it, put the matching `performance_schema_consumer_*` option in the server configuration. On a managed service, put it in the parameter group.
- **What it affects:** Query Analyzer and the statement history, which read the digest summary table that the `statements_digest` consumer feeds.

### Section `performance_schema`, item `statement_instruments`: Statement instruments

- **Required value:** all `statement/%` instruments enabled and timed.
- **Status rules:** `ok` when every statement instrument is on; `fail` when none is; `warn` when some are on and some are off. Current reads `<on> of <total> on`. `unknown` when no statement instruments are listed (`undetermined: no statement instruments were listed`).
- **How to confirm:**

```sql
SELECT COUNT(*) AS total, SUM(ENABLED = 'YES' AND TIMED = 'YES') AS on_and_timed
FROM performance_schema.setup_instruments WHERE NAME LIKE 'statement/%';
```

- **Fix:**

```sql
UPDATE performance_schema.setup_instruments SET ENABLED = 'YES', TIMED = 'YES' WHERE NAME LIKE 'statement/%';
```

This change is lost at restart. To keep it, put the matching `performance_schema_instrument` option in the server configuration. On a managed service, put it in the parameter group.
- **What it affects:** Query Analyzer and the digest tables count only the statements these instruments see.

### Section `performance_schema`, item `wait_instruments`: Wait instruments

- **Required value:** file and table I/O wait instruments enabled and timed. Optional.
- **Status rules:** `ok` when, for each of file I/O and table I/O that has instruments listed, at least one is on; `warn` otherwise. Current reads `file I/O <on> of <total> on, table I/O <on> of <total> on`. `unknown` when no wait instruments are listed (`undetermined: no wait instruments were listed`).
- **Fix:**

```sql
UPDATE performance_schema.setup_instruments SET ENABLED = 'YES', TIMED = 'YES' WHERE NAME LIKE 'wait/io/file/%' OR NAME LIKE 'wait/io/table/%';
```

It is lost at restart; the persistence note under `statement_instruments` applies.
- **What it affects:** Top Waits and the File I/O pages are empty without it. Nothing else.

### Section `performance_schema`, item `memory_instruments`: Memory instruments

- **Required value:** `memory/%` instruments enabled. Optional.
- **Status rules:** `ok` when at least one memory instrument is on; `warn` when none is. Current reads `<on> of <total> on`. `unknown` when no memory instruments are listed (`undetermined: no memory instruments were listed`).
- **Fix:**

```sql
UPDATE performance_schema.setup_instruments SET ENABLED = 'YES' WHERE NAME LIKE 'memory/%';
```

It is lost at restart; the persistence note under `statement_instruments` applies.
- **What it affects:** the Memory Usage page is empty without it. Nothing else.

### Section `sys_schema`, item `installed`: sys schema installed

- **Required value:** `>= 1.5.1`.
- **Status rules:**
  - `ok`, Current `sys <version>`: the version is 1.5.1 or later.
  - `fail`, Current `sys <version> (too old)`: older than 1.5.1.
  - `fail`, Current `not installed`: the `sys` schema does not exist.
  - `fail`, Current `no SELECT on sys`: the account cannot read it.
  - `unknown`: `undetermined: no version returned`, `undetermined: unrecognised sys version '<value>'`, or any other probe failure.
- **How to confirm:**

```sql
SELECT sys_version FROM sys.version;
```

- **Fix:** install or upgrade the `sys` schema to 1.5.1 or later; it ships with MySQL 5.7 and later. If the account cannot read it:

```sql
GRANT SELECT ON sys.* TO '<monitoring user>'@'<host>';
```

- **What it affects:** the Sys pages (sessions, I/O, statements, locks, memory).

### Section `backup`, item `backup_tool`: Backup tool history

- **Required value:** a backup history table the monitoring user can read. Optional.
- **Status rules:**
  - `ok`, Current `MEB history visible` or `Percona XtraBackup history visible`: `mysql.backup_history` or `PERCONA_SCHEMA.xtrabackup_history` exists and can be read.
  - `warn`, Current `<table> is visible but not readable`: the table exists and the account cannot read it. The detail carries a `GRANT SELECT ON <table> TO <account>` statement.
  - `unknown`, Current `no backup history table found (mysql.backup_history, PERCONA_SCHEMA.xtrabackup_history)`: neither table exists. This is not a fault and not a pass.
  - `unknown` for any other probe failure.
- **Likely causes of "not found":** the server has no MySQL Enterprise Backup or Percona XtraBackup history; it is a managed service whose backups are not visible to the server; XtraBackup ran without `--history`; the estate is backed up with logical dumps or snapshots, which leave no server-side record.
- **How to confirm:**

```sql
SELECT COUNT(*) FROM mysql.backup_history;
SELECT COUNT(*) FROM PERCONA_SCHEMA.xtrabackup_history;
```

- **Fix:** none is needed when you do not use either tool. MySQL Enterprise Backup writes history by default; `--no-history-logging` turns it off. XtraBackup writes history only when the backup command includes `--history`. The documented monitoring user has a global `SELECT` grant, which already covers both tables.
- **What it affects:** the Backup page and backup thresholds only. On Amazon RDS, backups are not visible to the server, so Unknown here is expected.

### Section `license`, item `license_active`: Plug-in license

- **Required value:** `Active`.
- **Status rules:**
  - `ok`, Current `Active`: the license is Active, and it has no expiry or more than 30 days left.
  - `warn`, Current `Active, <n> days left` (or `1 day`): the license is Active and expires in 30 days or fewer. On the last valid day, the printed expiration date, `<n>` is 0.
  - `fail`, Current is the status word: `License Required`, `Invalid Signature`, `Wrong Plug-in` or `Expired`.
  - `unknown`: `undetermined: license status not available` (the status is missing or is not one of the five known words) or `undetermined: days remaining not understood`.
- **What each failing status means:**

| Status | Meaning | Fix |
|---|---|---|
| `License Required` | No key has been entered. | Enter the key in the target's License Key property. |
| `Invalid Signature` | The key text was altered. | Paste the key exactly as issued, as one line, with no wrapping and no trailing spaces. |
| `Wrong Plug-in` | The key was issued for a different plug-in, for example a key from a pre-release build. | Use the key issued for the plug-in you installed. |
| `Expired` | The expiry date has passed. A key is valid through its printed date and is Expired from the next day, by the agent host's local date. | Request a new key. |

- **Fix:** set the key in the target's License Key property. The key is checked on the agent host every 15 minutes, and again when the property changes. Collections resume at their next interval; nothing needs a restart. The License metric's Status column names the reason.
- **What it affects:** every collection on that target stops while the status is anything but Active. The target stays Up, because availability keeps reporting. The signal is a critical incident on the License metric and the collection error `Collection stopped by license status: <status>`. MySQL InnoDB Cluster and MySQL InnoDB ClusterSet targets are not licensed and are never gated.

### Section `mysql_shell`, item `mysqlsh_installed`: MySQL Shell (mysqlsh) on the agent host

- **Required value:** `mysqlsh` on the agent user's PATH. Optional. Cluster and ClusterSet targets.
- **Status rules:** `ok`, Current is the first line of `mysqlsh --version`; `warn`, Current `not found`, when the program cannot be started; `unknown` when it started but hung for 10 seconds or exited with a non-zero code (`undetermined: mysqlsh --version timed out after 10s`, or `undetermined: mysqlsh --version exit <code>: <first line>`).
- **How to confirm:** as the agent's operating-system user on the agent host, not as `root`:

```bash
mysqlsh --version
```

- **Fix:** install MySQL Shell on the agent host and put `mysqlsh` on that user's PATH. The MySQL Shell package ships the Kerberos client plug-in; `mysqlsh --version` alone does not prove the plug-in is present.
- **What it affects:** on a Cluster target, Cluster Health reads `NOT_ASSESSED`, with no rollup to fall back to. Without it the ClusterSet target falls back to a repository rollup (`fallback_reason MYSQLSH_NOT_FOUND`). The rollup cannot assess disaster-recovery promotion readiness: `health_status` reads `UNKNOWN` and `dr_promotion_ready` reads -1. This is a missing prerequisite, not a fault, and it raises no alert of its own.

### Section `mysql_shell`, item `mysqlsh_version`: MySQL Shell version

- **Required value:** MySQL Shell 8.4 or later, of the server's release series or a newer one. A release series is the first two numbers of a version: 8.4, 9.5, 26.10. Optional. Cluster and ClusterSet targets.
- **Status rules:** the check compares the version after `Ver` on the first line of `mysqlsh --version` with the version of the server the target is connected to.

| Status | Current value | Cause |
|---|---|---|
| `ok` | `MySQL Shell <version>, MySQL Server <version>` | The MySQL Shell is 8.4 or later and its release series is the server's or a newer one. A lower patch level inside the same series is in range. |
| `warn` | `MySQL Shell <version> is older than MySQL Server <version>` | The MySQL Shell is of an older release series than the server, for example MySQL Shell 8.4 with MySQL Server 9.5. |
| `warn` | `MySQL Shell <version> is older than MySQL Shell 8.4` | The MySQL Shell is older than the oldest release the plug-in is tested with. |
| `unknown` | `MySQL Shell <version>; the server version was not read` | The database connection failed, so there is no server version to compare with. |
| `unknown` | `not checked: MySQL Shell was not found` | See `mysqlsh_installed`. |
| `unknown` | `not checked: the MySQL Shell version was not read` | `mysqlsh --version` hung or exited with a non-zero code. See `mysqlsh_installed`. |
| `unknown` | `version not recognized: <first line>` | The first line of `mysqlsh --version` has no `Ver <number>.<number>`. |

- **How to confirm:** run `mysqlsh --version` as the agent's operating-system user on the agent host, and `SELECT VERSION();` on the server.
- **Fix:** install the release the row's detail names on the agent host: the server's release series or a newer one, and at least 8.4. MySQL renumbered its releases after 9.6, so the releases after 9.x are 26.7 and 26.10. The agent uses the new MySQL Shell on its next ClusterSet collection, with no restart.
- **What it affects:** the rule is MySQL's own. Its documentation asks for a MySQL Shell version that is the same as or higher than the MySQL Server release, because an older MySQL Shell cannot manage features of a newer server. The check does not stop a collection: the plug-in still runs the MySQL Shell it finds, and ClusterSet Health reports what that MySQL Shell returns.

### Section `mysql_shell`, item `adminapi_connection_shape`: ClusterSet AdminAPI connection shape

- **Required value:** TCP, a usable CA Certificate File when the TLS Mode is `verify_ca` or `verify_identity`, and a readable Kerberos configuration file. Optional. Cluster and ClusterSet targets.
- **Status rules:** `ok`, Current `usable by mysqlsh`, when none of the three problems applies; `warn` when one or more does. Current lists them separated by `; `.

| Current value | Cause | Fix |
|---|---|---|
| `Unix socket connection` | A socket target cannot use the AdminAPI, which needs direct TCP sessions to every member. | Configure the target with TCP endpoints. |
| `TLS mode verify_ca, TLS_CA_FILE: <reason>` or `TLS mode verify_identity, TLS_CA_FILE: <reason>` | `mysqlsh` is given the target's CA Certificate File for these modes. The property is empty, or the file is not a readable PEM file of certificates, so the plug-in does not run `mysqlsh`. The collection reports `TLS_TRUSTSTORE_REQUIRED`. | Set the target's CA Certificate File to a PEM file of CA certificates that the agent's operating-system user can read. |
| `Kerberos configuration file not readable: <path>` | The agent's operating-system user cannot read the file. `mysqlsh` would silently use `/etc/krb5.conf`, so the plug-in refuses to run it. | Check the path in the target's Kerberos Configuration File property and the file's permissions. |

- **What it affects:** on a ClusterSet target each problem makes the plug-in fall back to the repository rollup, with the same consequences as `mysqlsh_installed`. On a Cluster target, Cluster Health reads `NOT_ASSESSED`. The row label on a Cluster target is "Cluster AdminAPI connection shape".

### Section `mysql_router`, item `router_versions`: Registered MySQL Router versions

- **Required value:** every registered Router of the server's release series or a newer one. Optional. Cluster and ClusterSet targets.
- **Status rules:** the check reads the label (`address::name`) and the version of every row of `mysql_innodb_cluster_metadata.v2_routers` and compares each version with the version of the server the target is connected to.

| Status | Current value | Cause |
|---|---|---|
| `ok` | `<n> registered: <versions>` | Every registered Router is of the server's release series or a newer one. The distinct versions are listed. |
| `ok` | `no Router is registered in the metadata` | The metadata holds no Router. |
| `ok` | `not applicable: this server has no InnoDB Cluster metadata, so no Router is registered` | Cluster target only. The schema `mysql_innodb_cluster_metadata` does not exist (MySQL error 1049), as on a plain Group Replication group. Routers register in that metadata, so none can be registered. No action is needed. The summary then counts the `mysql_router` section as ready. A schema that exists without the view `v2_routers` (MySQL error 1146, metadata older than 2.0) reads `unknown`. On a ClusterSet target error 1049 also reads `unknown`, because a ClusterSet cannot exist without the metadata. |
| `warn` | `<m> of <n> older than MySQL Server <series>: <label> (<version>), ...` | The Routers named are of an older release series than the server. A Router whose registration holds no version is named with `(no version recorded)`. The row names up to three Routers and counts the rest as `and <k> more`. |
| `unknown` | `<n> registered; the server version was not read` | The server version could not be parsed. |
| `unknown` | `undetermined: <server message>` | The statement failed, for example because the monitoring account cannot read the metadata schema. |
| `unknown` | `not checked: connection failed` | The database connection failed. |

- **How to confirm:**

```sql
SELECT address, router_name, version, last_check_in FROM mysql_innodb_cluster_metadata.v2_routers;
```

- **Fix:** upgrade each Router the row names to the server's release series or a newer one. When a named Router no longer exists, its registration is left over and a cluster administrator can remove it. The AdminAPI operation for this is `removeRouterMetadata()`, on a Cluster object. An old `last_check_in` is the sign of a leftover registration.
- **What it affects:** a MySQL Router supports MySQL Server versions equal to or below its own version, and does not support a server of a newer release series. The check covers every Router in the metadata, with or without a MySQL Router target. It does not change the status of any Router target and raises no incident.

## Collection failures

These are failures that are not on the readiness page, or that stop the page from running.

### MySQL Connector/J not found

The driver is not inside the plug-in. Every collection of every MySQL target on an agent host, and every Run EXPLAIN job, stops with one message until the driver is in place. The target does not show a MySQL problem. When it is missing, the Monitoring Readiness page returns no results.

- **Message:** `MySQL Connector/J not found: no mysql-connector-j-*.jar in <directory>; files present: ...`
- **Cause and fix:** the directory is `<agentStateDir>/ip_plugin/xmys/lib`. `<agentStateDir>` is the agent's instance directory, which `emctl status agent` prints as **Agent Home**. Put exactly one `mysql-connector-j-*.jar` there, readable by the agent's operating-system user. Connector/J 8.4.0 is the tested version. The next collection uses it; nothing needs a restart.
- **Message:** `MySQL Connector/J: N mysql-connector-j-*.jar files in <directory> (...); keep exactly one.` Two or more jars are present, usually after an upgrade. Remove all but one.
- **Message:** `MySQL Connector/J: <jar> is not usable by this plug-in - it lacks <class> ...` The file is not a Connector/J release the plug-in can link against: a renamed legacy `mysql-connector-java` build, a corrupt download, or a release outside the tested range. Replace it with `mysql-connector-j-8.4.0.jar`.
- **Message:** `MySQL Connector/J: cannot locate <agentStateDir>/ip_plugin/xmys/lib - agentStateDir did not resolve on this agent` The agent did not hand the plug-in its instance directory. Check that `emctl status agent` shows an Agent Home, and that the plug-in was deployed to the agent after the agent was last upgraded.
- **Collections stop after a newer driver:** later 8.4.x and 9.x releases are expected to work but are not certified. Go back to 8.4.0 and report the version that failed.
- **Windows agents** are not supported. The agent must be Linux. The MySQL server can be anywhere the agent can reach.

### Connection failures

- **The target is Down: read the Reason first.** The Response metric reports a Reason beside its Status, and the Database connection check on Monitoring Readiness leads with the same name. A Router target has no Reason column.
  - `AUTH_FAILED`: the server answered and refused the user name, password or client host.
  - `ACCOUNT_LOCKED`: the monitoring account is locked.
  - `PASSWORD_EXPIRED`: the account's password has expired.
  - `KERBEROS_TICKET`: Kerberos failed on the agent host before the login completed.
  - `TLS`: the handshake or the certificate check failed.
  - `TLS_REQUIRED_BY_SERVER`: the server has `require_secure_transport=ON` (error 3159) and the target's TLS Mode is empty or `disabled`. Set TLS Mode to `required`. Amazon RDS for MariaDB 11.8.9 defaults to this setting.
  - `NETWORK`: no login was attempted, because the connection was refused or dropped, or the host was not found.
  - `TIMEOUT`: the server did not answer in time.
  - `OTHER`: anything else.
- **A failed login raises its own incident.** `AUTH_FAILED`, `ACCOUNT_LOCKED`, `PASSWORD_EXPIRED` and `KERBEROS_TICKET` raise a CRITICAL incident, "Monitoring cannot authenticate to MySQL", beside the target-down event.
- **The target stays Down, or `Access denied` for an account you just created.** The agent connects over TCP, so the account's host clause must match the agent's address as MySQL sees it, not `localhost`. An account created as `'em_monitoring'@'localhost'` does not authenticate a remote agent.
- **`Access denied` although the account exists with the right host clause.** MySQL matches the most specific host entry first. An anonymous account (`''@'localhost'`) is more specific than `'em_monitoring'@'%'` for a connection that arrives as localhost, so the anonymous entry wins and fails. List anonymous accounts, then drop the ones you do not need:

```sql
SELECT user, host FROM mysql.user WHERE user = '';
```

- **Socket targets.** A local agent can connect over the Unix socket. The account must exist as `'<user>'@'localhost'`, the Unix Socket Path must be `mysqld`'s own socket, and Host must be empty. A target with both a host and a socket path connects over TCP.
- **TLS.** An empty TLS Mode means plaintext, the same as `disabled`. The exception is the MySQL Shell session behind ClusterSet health: with TLS Mode empty it passes no ssl-mode, so MySQL Shell uses its own default, which encrypts the session without verifying the server certificate. With `required`, the connection fails if the server cannot encrypt it, and the target goes Down. A value the plug-in does not recognize is treated as `required`.
- **Kerberos on the JDBC path fails while the `mysql` client works.** The collections use the Java runtime's Kerberos libraries, not the system ones, so they read the credential cache and `krb5.conf` that the agent's Java sees. Set the target's Kerberos Configuration File to a file the agent user can read, keep the ticket refreshed for the agent's operating-system user, and check that the agent's Java trusts the realm's encryption types.

### TLS certificate verification failures

These apply when a target's TLS Mode is `verify_ca` or `verify_identity`. The target is Down, the Database connection check on Monitoring Readiness holds the reason, and every metric group reports the same text as its collection error. The server was reached in every case except `TLS_CA_FILE`, so the network path and the credentials are not the cause.

| Message starts with | Meaning | Fix |
|---|---|---|
| `TLS_CA_FILE:` | The target's CA Certificate File property is empty, or the file is missing, not readable by the agent's operating-system user, larger than 1 MB, or holds no PEM certificate. | Set the property to the absolute path of a PEM file of CA certificates on the agent host. |
| `TLS_CA_NOT_TRUSTED:` | No certificate in the CA Certificate File signed the server's certificate. | Put the certificate of the CA that issued the server's certificate in the file. On the server, `SHOW VARIABLES LIKE 'ssl_ca'` names it. |
| `TLS_HOST_MISMATCH:` | `verify_identity` only. The certificate is signed by a trusted CA and does not name the host the target connects to. The certificates MySQL generates at first start name no host. | Set the target's Host to a name in the certificate, issue a certificate with that host as a subject alternative name, or use `verify_ca`. |
| `TLS_CERTIFICATE_EXPIRED:` | A certificate the server presented is outside its validity period. | Renew the server's certificate or the CA certificate that signed it, and check the clock of the agent host. |

- **How to confirm:** from the agent host, as the agent's operating-system user, connect with the `mysql` client using `--ssl-mode=VERIFY_CA` (or `VERIFY_IDENTITY`) and `--ssl-ca=<the CA Certificate File>`. The client fails for the same reasons.
- **The agent's Java trust store is not used.** Adding the CA to `cacerts` does not help. The CA Certificate File is the only trust.
- **A JKS or PKCS12 trust store is not read.** Export its certificates with `keytool -exportcert -rfc` into one PEM file.

### A collection query hit the time limit

- **Message:** `QUERY_TIMEOUT: a collection query of <group> was stopped at the 50-second limit` (or `the 55-second limit`).
- **Meaning:** one statement of that metric group ran longer than the plug-in allows. The server stopped a `SELECT` at 50 seconds, or the driver canceled another statement, such as `SHOW REPLICA STATUS`, at 55 seconds. The group has no data for that collection. Other groups and the next collection are not affected.
- **Cause and fix:** the server did not answer that statement in time. Check its load at the time of the error: CPU, I/O, and long-running sessions on the Sessions page. An error on one collection during a load peak needs no action. When the same group fails on every collection, contact support with the group name and the plug-in log.
- **The limit cannot be raised.** It is below the 60-second network timeout of a collection connection, which would end the collection in any case.

### ClusterSet health

The ClusterSet Health metric reports `health_status` and `fallback_reason`. When MySQL Shell cannot be used, `health_status` reads `UNKNOWN` and `dr_promotion_ready` reads -1: promotion readiness was not assessed. The DR Promotion Ready alert fires only on 0.

| `fallback_reason` or status | Meaning | Fix |
|---|---|---|
| `MYSQLSH_NOT_FOUND` | `mysqlsh` is not on the agent user's PATH. A missing prerequisite, not a sick cluster. | See check `mysqlsh_installed`. |
| `TLS_TRUSTSTORE_REQUIRED` | The target's TLS Mode is `verify_ca` or `verify_identity` and its CA Certificate File is empty or not a readable PEM file. The plug-in did not start `mysqlsh`. | Set the CA Certificate File property. See check `adminapi_connection_shape`. |
| `TLS_VERIFY_FAILED` | `mysqlsh` was given the CA Certificate File and rejected a member's certificate: no CA in the file signed it, or, with `verify_identity`, it does not name the member's host. `mysqlsh` reports both with the same text. | Read the Database connection check on Monitoring Readiness, which names the reason for the endpoint the collections use. Then check that the file holds the CA of every member. |
| `MEMBER_UNREACHABLE` | `mysqlsh` connected through one listed endpoint, then could not reach a different member. The AdminAPI opens its own session to every member that Group Replication considers online. Also reported when `mysqlsh` answered but could not reach any member of the primary cluster (Shell reports the primary's state as `UNKNOWN`); readiness is then not assessed, never "not ready". | Open a network path from the agent host, on the MySQL port, to every member of every cluster. The agent host must also resolve each member's host name. |
| `KERBEROS_TICKET` | The Kerberos exchange failed before any member saw a credential. `mysqlsh` reports every such failure as `Unknown MySQL error`. | As the agent's operating-system user, run `klist`. If there is no ticket or it is expired, restore the unattended refresh (`k5start`, or a scheduled `kinit -kt <keytab> <principal>`). Other causes: an unreachable KDC, clock skew, a member without a `mysql/<host>` service principal. |
| `KERBEROS_CLIENT_UNAVAILABLE` | `mysqlsh` could not load `authentication_kerberos_client`. | Install the MySQL Shell package that ships its client plug-ins and the Kerberos client libraries. |
| `KERBEROS_CONFIG_UNREADABLE` | The target's Kerberos Configuration File is not readable by the agent's operating-system user. | See check `adminapi_connection_shape`. |
| `KERBEROS_NOT_SUPPORTED` | The endpoint refused the Kerberos client plug-in. A MySQL Router port does this: MySQL Shell cannot log in with Kerberos through a Router (the JDBC collections can, so only the health source falls back). | Configure the target with member endpoints instead of a Router port, or use password authentication. |
| `dr_promotion_ready` = 0, `health_status` `NOT_READY` | `mysqlsh` assessed the ClusterSet and a readiness check failed. A ClusterSet with no replica clusters also reads 0. | The ClusterSet DR Health page shows which check failed. |
| `replica_clusters_complete` = 0 | `mysqlsh` reports a replica cluster with a member that is not ONLINE (`cluster_status` `OK_PARTIAL` or `OK_NO_TOLERANCE_PARTIAL` on that cluster's ClusterSet Clusters row). The cluster's global status stays OK. This closes DR Promotion Ready. | Bring the member back with `cluster.rejoinInstance()`, or remove it with `cluster.removeInstance()` if it is gone for good. |

### Cluster fault tolerance

The Cluster Health metric of a Cluster target, and each row of ClusterSet Clusters on a ClusterSet target, report `cluster_status` (the status word from `mysqlsh`), `cluster_status_text`, `member_count`, `online_member_count` and `fault_tolerance`. The plug-in groups the status word and applies no quorum rule of its own. The alert needs two collections in a row.

| `fault_tolerance` | `cluster_status` from `mysqlsh` | Severity | Meaning |
|---|---|---|---|
| `OK` | `OK` | none | Every configured member is ONLINE and the cluster tolerates at least one failure. |
| `PARTIAL` | `OK_PARTIAL` | Warning | The cluster tolerates a failure, and a configured member is not ONLINE. |
| `NO_TOLERANCE` | `OK_NO_TOLERANCE`, `OK_NO_TOLERANCE_PARTIAL` | Warning | The cluster is serving and cannot lose another member. A cluster built with one or two members reads this permanently. |
| `NO_QUORUM` | `NO_QUORUM` | Critical | The cluster has lost its majority. |
| `OFFLINE` | `OFFLINE` | Critical | Group Replication is not running on the cluster. |
| `ERROR` | `ERROR` | Critical | `mysqlsh` reports the cluster in error. |
| `UNREACHABLE` | `UNREACHABLE`, `UNKNOWN` | Warning | `mysqlsh` could not reach the cluster. |
| `INVALIDATED`, `FENCED_WRITES` | the same word | Warning | Invalidated by a ClusterSet failover, or writes fenced. |
| `OTHER` | any other word | Warning | A status this release does not know. Read `cluster_status`. |
| `NOT_ASSESSED` | none | none | `mysqlsh` is not installed or does not apply to the target. On a Cluster target, read `fallback_reason`. |
| `ASSESSMENT_FAILED` | none | Warning | Cluster target only. `mysqlsh` is installed and failed for a reason an operator can fix. Nothing was checked; read `fallback_reason`. An incident already open steps down to Warning and stays open. |

On a Cluster target `fallback_reason` takes the ClusterSet values above and two more:

| `fallback_reason` | Meaning | Fix |
|---|---|---|
| `NOT_A_CLUSTER` | No listed member is part of an InnoDB Cluster (for example a plain Group Replication group). No alert. | None needed. The other Cluster groups keep collecting. |
| `GROUP_REPLICATION_INACTIVE` | Every listed member that answered belongs to an InnoDB Cluster and has Group Replication stopped, so none can report the cluster's state. WARNING. | Start Group Replication on the member, or list every member on the target so that `mysqlsh` can ask one that is serving. |

A member that is stopped cleanly leaves the group, so Group Summary reads N of N with nothing missing. Cluster Health counts the members configured in the cluster's metadata, so it still shows the member as not ONLINE.

### Run EXPLAIN job failures

- **`Unable to get credentials for defaultHostCred`.** The job needs two credentials: the target's monitoring credential, and a Host Preferred Credential on the target, a named host credential that runs as the agent's operating-system user. Set it under Setup, Security, Preferred Credentials, for the MySQL Database target type.
- **`MySQL Connector/J not found ...` or `cannot locate <agentStateDir>/ip_plugin/xmys/lib - EMSTATE is not set in the job step`.** The first means the driver is missing or unreadable by the credential's user. The second means the credential switched user without keeping the agent's environment, usually a `sudo` rule with `env_reset` and no `env_keep`.
- **`the job step's javaHome=... does not name a JVM`.** The Java runtime that Enterprise Manager resolved for the job is not there. Check the agent installation with `emctl status agent`.
- **A syntax error on a statement copied from Query Analyzer.** Query Analyzer shows normalized digests with `?` in place of literals. Replace the placeholders with real values first.
- **`No complete query reached the job, so nothing was explained`.** The plug-in refused the job's input rather than explain part of a statement. The job ends Failed, and an `ERROR` line names the reason: in the plug-in log (`logging/mysql_oem.log` in the plug-in's agent directory) when the job's Host Preferred Credential runs as the agent user, otherwise just above the message in the job output. The reasons are: the input did not finish arriving within 10 seconds (a heavily loaded agent host; run the job again), or the Database Name contains a line break. A multi-line query is not a cause; it is explained as typed.
- **`… This query starts with something else, so it was not run`.** Run EXPLAIN explains only a `SELECT`, `WITH`, `TABLE`, `INSERT`, `REPLACE`, `UPDATE` or `DELETE` statement, or one opening with `(`, so that it never runs the statement. Remove anything before the statement other than comments, such as `ANALYZE` (which would make it `EXPLAIN ANALYZE` and run the query), a `FORMAT=` option or a `/*!` comment.
- **`QUERY_TIMEOUT: the EXPLAIN was stopped at the 50-second limit`.** The server had not produced the plan after 50 seconds. `EXPLAIN` does not execute the statement, but planning one that joins many tables takes time, and the job's connection has the same time limit as a collection. Explain a smaller part of the statement, or run `EXPLAIN` from a MySQL client, which has no such limit.
- **`MISSING_PRIVILEGE: the monitoring account … does not hold the … privilege on …`.** The statement is an `INSERT`, `REPLACE`, `UPDATE` or `DELETE`. MySQL checks a statement's privileges before it plans it, so it refuses the `EXPLAIN` for an account that could not run the statement. Nothing was run. The message names the privilege, the account as the server identified it, and the table or column. Grant that privilege on that table to the monitoring account, or explain the `SELECT` that reads the same rows with the same `WHERE` clause.

- **`A connection property contains a comma, which the job cannot pass`.** The target's Host, Port, Unix Socket Path, TLS Mode, CA Certificate File or Kerberos config contains a comma, usually an endpoint list. Run EXPLAIN connects to one server; give it a single host and port.

### Metrics that look wrong

- **Query Analytics look stale on an idle server.** Keyed metrics keep their last rows when a window sees no new activity. The `active_digest_count` column is the freshness signal.
- **Backup failures are not detected.** MySQL Enterprise Backup records failed runs. Percona XtraBackup does not, so for an XtraBackup-only estate the backup-age threshold is the failure signal.
- **One metric group errors on an uncertified MySQL version.** The plug-in does not block versions it has not seen. The affected group degrades to a collection error on that group alone. Report the group and the version.
- **Collections stop reaching the repository.** The 24 Hours window stops advancing, Week and Month stay empty, and `emctl status oms -details` says "PBS may not be up" while the console works. The agent that hosts the MySQL targets usually shares a host with the Management Service or the repository database, or carries more targets than its cores allow. Plan two MySQL Database targets per vCPU on dedicated agent hosts. See the sizing section of the user guide.

### An empty metric group: read Collector Status first

When a metric group has no rows, do not conclude that the feature is broken or that the value is 0. An empty number reads as 0 over MCP. Read the group's row in the same target's `CollectorStatus` group, found by its `MetricGroup` key. The group has one row per metric group, collects every 5 minutes, and has a `_Vocabulary` row that lists the words. Read `Status` first, then `Reason`.

- **`OK`:** the last collection returned rows.
- **`NOT_CONFIGURED`:** the collection ran, and the server does not have the feature or setting the group reads. The reason names it, for example `no replication channel is configured`, `binary logging is off` or `performance_schema is off`. This is correct for many servers and raises no alert. Change the server only if the feature is wanted.
- **`NOT_COLLECTED_YET`:** no finished collection backs the status. Reasons: the group has not run yet, a delta group is taking its baseline, its last entry is older than three of its default intervals (never less than 15 minutes), or the target did not answer (`the target did not answer, see Response`).
- **`NO_DATA`:** the feature is there, the collection succeeded, and there was nothing to report in the window.
- **`COLLECTION_ERROR`:** the collection failed. The reason names the error class, the MySQL error number, the SQLSTATE and a fixed phrase such as `privilege denied`, never the server's message. A CRITICAL alert names the group after two collections in a row. For `privilege denied`, compare the monitoring account's grants with the privilege checks above. For `MySQL Shell could not be used: <REASON>`, read the ClusterSet health reasons in the user guide's troubleshooting page.
- **`DISABLED`:** the plug-in does not collect the group on this target by design: the license gate stopped collection, the target connects over a Unix socket, or the group does not apply to this MariaDB release.

The status is recorded by each group's own collection. The reason never contains a user name, host or table name. The full error is in the plug-in log on the agent host.

## Versions and platforms

- The fix statements the page shows are the same text on every MySQL version. The one version difference this file documents, which the plug-in handles itself, is the binary log status statement: `SHOW BINARY LOG STATUS` on MySQL 8.4.0 and later, `SHOW MASTER STATUS` before.
- Certified MySQL versions are 8.4 LTS and 9.7 LTS. MySQL 8.0 is supported at a basic tier. Other versions are expected to work; the plug-in does not block a version it has not seen.
- **MariaDB.** MariaDB is a supported platform. Its monitoring account needs `SELECT`, `PROCESS`, `BINLOG MONITOR` and `REPLICA MONITOR`: on MariaDB, `REPLICATION CLIENT` is an alias of `BINLOG MONITOR` only and does not cover `SHOW SLAVE STATUS`. In `CollectorStatus` on MariaDB, `ReplicationByWorker` and `SysInnodbLockWaits` read `DISABLED`, the two replication connection groups read `DISABLED` before MariaDB 11.6, and the four InnoDB status groups stay empty. These are expected on MariaDB and are not faults.
- **Managed services such as Amazon RDS.** `UPDATE` statements against `performance_schema` are lost at a restart. To keep them, put the matching option in the service's parameter group. To turn `performance_schema` on, set `performance_schema=ON` in the parameter group and reboot the instance. Managed services have no host process for an agent to see, so add them as targets manually, using the service endpoint as the host. Backups are not visible to the server there, so `backup_tool` reads Unknown.

## Where to look

The plug-in's own log is on the agent host that monitors the target. The plug-in writes its warnings and errors there. The file is `mysql_oem.log`, in the `logging` folder of the plug-in's directory under the agent's `plugins` directory:

```
plugins/ip.em.xmys.agent.plugin_<version>/logging/mysql_oem.log
```

`<version>` is the deployed plug-in version. `emctl status agent` on the agent host prints Agent Home. If you cannot find the `plugins` directory from there, search for the file by name:

```bash
find <agent base directory> -name mysql_oem.log
```

The log rolls over at 15 MB into files named `mysql_oem-<date>-<n>.log` in the same folder, and the plug-in keeps up to 10 of them. One log serves every MySQL target that the agent monitors, and a line does not always name its target, so match lines to a target by time.

Other places that the user guide names:

- The collection-error text on the target's metric groups.
- The `License` metric's Status column, for the license state.
- The deploy log and the agent log, for install and deploy problems. `emcli get_plugin_deployment_status -plugin=<plug-in id>` shows deployment progress.
- The WebLogic server log and the repository's wait profile, for the repository-overload pattern above.

## What to send support

Send these, with passwords and license keys removed:

- The Monitoring Readiness page results: every check, with its panel, label, status, current value, required value and detail text.
- The plug-in version (`emcli list_plugins_on_server`).
- The Enterprise Manager version (24ai or 13.5).
- The MySQL version and edition.
- The metric group or console page involved.
- Any deploy log, agent log or collection-error text.

Do not send passwords, license keys, keytabs or Kerberos tickets. If a statement or log line contains one, replace it with `<removed>` first.

## More help

The human-oriented version of this guide is the published troubleshooting page: https://docs.integrationplumbers.io/mysql/troubleshooting.html

Prerequisites, including the monitoring user, TLS, Unix sockets and Connector/J: https://docs.integrationplumbers.io/mysql/prerequisites.html

The monitoring pages, including the Monitoring Readiness page: https://docs.integrationplumbers.io/mysql/monitoring-pages.html
