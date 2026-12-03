---
title: Targets and properties
nav_order: 6
---

# Targets and properties

The credentials each target needs, and how to add a standalone server, a replica set, a sharded cluster and, experimentally, MongoDB Atlas.

## Credentials {#credentials}

Every target type has a **monitoring credential** and a **licence credential**; the database type has three more for optional features. You set them right after adding each target ([Add the targets](#add-targets)).

| Credential set | Console name (database type) | Holds | Target types |
|---|---|---|---|
| `MongoDBCredsMonitoring` (type `MongoDBCreds`) | MongoDB Database Monitoring Credentials | `MongoDBUserName`, `MongoDBPassword`, `MongoDBAuthSource` (default `admin`) | all four |
| `MongoDBLicenseCredsMonitoring` (type `MongoDBLicenseCreds`) | MongoDB Database Plug-in Licence | `MongoDBLicenseKey` | all four |
| `MongoDBOmsCredsMonitoring` (type `MongoDBOmsCreds`) | MongoDB Database Plug-in OMS Credentials | `MongoDBOmsUserName`, `MongoDBOmsPassword`: an Enterprise Manager user, to count targets for a limited licence | database |
| `MongoDBClientKeyCredsMonitoring` (type `MongoDBClientKeyCreds`) | MongoDB Database TLS Client Key | `MongoDBClientKeyPassword`: the PKCS#12 client key's password, for x.509 | database |
| `MongoDBHostCreds` (preferred credential) | MongoDB Host Credentials (explain job) | a named host credential: the run-as of the Explain job | database |

### The monitoring credential {#monitoring-credential}

Pass the password on standard input, so that it never appears on a command line, in the OMS host's process list or in your shell history. The tag `PWTAG` in `-attributes` stands for the value `-input_file` reads. Use `printf '%s'`, not `echo`: the value must reach emcli with no trailing newline.

```
read -rs PW; echo
printf '%s' "$PW" | emcli set_monitoring_credential -set_name=MongoDBCredsMonitoring \
  -target_name="<target>" -target_type=ip_mongodb_database_beta -cred_type=MongoDBCreds \
  -attributes="MongoDBUserName:oem_monitor;MongoDBPassword:PWTAG;MongoDBAuthSource:admin" -input_file="PWTAG:/dev/stdin"
unset PW
```

Put your monitoring user's name in place of `oem_monitor` if you chose another ([Run the role script](prerequisites.md#run-the-role-script)). Use the same command with `-target_type=ip_mongodb_replica_set_beta`, `ip_mongodb_config_server_rs_beta` or `ip_mongodb_sharded_cluster_beta` for the other types.

### TLS and x.509 {#tls}

TLS is set with target properties; the property names below are the database type's, and the three set and cluster types carry the same TLS properties under their own type prefix.

| Property (beta name) | Meaning |
|---|---|
| `ip_mongodb_database_beta_tls` | `1` turns TLS on. Default off. A database target connects by host and port, never by URI. On the replica set, config server and cluster types, whose seed URI can be `mongodb+srv://`, TLS is always on for such a URI |
| `ip_mongodb_database_beta_tls_ca_file` | Path on the agent host to the PEM CA bundle. Empty means the JVM's default trust |
| `ip_mongodb_database_beta_tls_allow_invalid_hostnames` | `1` skips the hostname check. Default off; the self-check reports it as an insecure option |
| `ip_mongodb_database_beta_auth_mechanism` | `SCRAM-SHA-256` (default), `SCRAM-SHA-1`, `MONGODB-X509` or `GSSAPI` (Kerberos, from the agent user's ticket cache; [Kerberos](#kerberos)) |
| `ip_mongodb_database_beta_tls_client_key_file` | Path on the agent host to the PKCS#12 client key, for x.509 (database type only) |

What our lab showed:

- **Give the host as the DNS name in the server certificate,** not an IP address: the name is checked against the certificate.
- **Without the CA bundle,** the target reports a collection error naming `tls_ca_file`, not a Down status.
- **A plaintext connection to a server that requires TLS** reads Down, with a hint that the server may require TLS.
- **For x.509,** create the certificate's subject as a user in `$external` with `ipMonitor`, set the auth mechanism to `MONGODB-X509`, put the PKCS#12 path in `tls_client_key_file` (readable by the agent user), its password in the TLS Client Key credential, and set the monitoring credential's user to the subject with authentication database `$external`. The plug-in does not use the monitoring credential's password with `MONGODB-X509`: the client certificate authenticates. Enter any value, for example `none`; it is never sent to MongoDB.
- **The replica set, config server and cluster types cannot use x.509 in the beta.** They have no client key property and no TLS Client Key credential, so they have no certificate to present. Give those targets a SCRAM user.
- **A SCRAM-SHA-1-only user** needs the auth mechanism set to `SCRAM-SHA-1`; the self-check reports it as insecure.

### Licence key {#licence-key}

```
read -rs KEY; echo
printf '%s' "$KEY" | emcli set_monitoring_credential -set_name=MongoDBLicenseCredsMonitoring \
  -target_name="<target>" -target_type=ip_mongodb_database_beta -cred_type=MongoDBLicenseCreds \
  -attributes="MongoDBLicenseKey:LICKEY" -input_file="LICKEY:/dev/stdin"
unset KEY
```

Database targets check the key and stop collecting without a valid one; the [Open Beta notice, section 7](beta-pre-release.md#7-licensing-during-the-beta) explains each status. The other three types carry the same credential set but do not check it in the beta. Setting it on them anyway, as our lab did, does no harm. Integration Plumbers issues one beta key per customer, and it covers all of your targets: set the same key on each of them.

**For a key limited to a number of targets,** each database target also needs:

- `ip_mongodb_database_beta_oms_host` and `ip_mongodb_database_beta_oms_port` (the console's HTTPS port, usually 7803 or 4903);
- `ip_mongodb_database_beta_license_verification_mode`: how the plug-in connects to the OMS to count the targets. Our lab, whose OMS certificate is self-signed, used `SECURE`:
  - `STRICT`, the default (also used when the property is empty or holds any other value): HTTPS, with the OMS certificate and host name verified against the agent JVM's truststore;
  - `SECURE`: HTTPS without checking the certificate or the host name, for an OMS that still presents its self-signed certificate. It never falls back to plain HTTP;
  - `INSECURE`: as `SECURE`, then a retry over plain HTTP when HTTPS fails, which sends the OMS user's password Base64-encoded, not encrypted. For a lab only;
- the `MongoDBOmsCredsMonitoring` credential, an Enterprise Manager user that can list the plug-in's targets.

In every mode, a check that the OMS rejects (HTTP 401 or 403) stops there: no plain-HTTP retry and no cached count. The License metric reports the error, and the next licence check, 15 minutes later, asks again. The mode governs only this count; the key itself is checked on the agent host.

### The Explain host credential (optional) {#explain-host-credential}

Explain runs as an Enterprise Manager job (`xmgb_explain`), and the job runs on the agent as the `MongoDBHostCreds` preferred credential: a named host credential whose user can read the plug-in on the agent, usually the agent owner. Create it once, as an Enterprise Manager administrator:

1. Open **Setup > Security > Named Credentials** and click **Create**.
2. Give it a name, choose **Host** as the authenticating target type and **Host Credentials** as the credential type, with global scope.
3. Enter the agent's operating-system user (usually the agent owner) and its password, and save.

Then make it the target's `MongoDBHostCreds` preferred credential with emcli, **not** on the console's preferred-credential page, which did not save it in our lab:

```
emcli set_preferred_credential -set_name=MongoDBHostCreds -target_name=<target> -target_type=ip_mongodb_database_beta -credential_name=<named host credential> -credential_owner=<owner>
```

`<owner>` is the Enterprise Manager user who owns the named credential. A preferred credential belongs to one Enterprise Manager user, and the job resolves it for the user who submits it. So each Enterprise Manager user who will run Explain runs the command logged in as themselves, or the credential's owner grants them the named credential and they set their own preference. Only SYSMAN has been tested.

Explain also needs `ipMonitorExplain` ([The opt-in roles](prerequisites.md#opt-in-roles)).

### Kerberos (GSSAPI) {#kerberos}

Kerberos works from the agent user's ticket cache; there is no keytab property and no Kerberos credential type in the beta.

1. Create the monitoring principal as a user in `$external` with `ipMonitor` (on a server that supports GSSAPI: MongoDB Enterprise or Percona Server).
2. On the agent host, install the Kerberos client (`krb5-workstation` on Oracle Linux, `krb5-user` on Ubuntu), configure `/etc/krb5.conf` for your realm, and put the principal's keytab where only the agent user can read it.
3. Keep a ticket in the agent user's cache with an unattended refresh, for example `k5start -K 10 -f <keytab> -U -L` as a service, or a cron line such as `0 */6 * * * <agent user> /usr/bin/kinit -kt <keytab> <principal>`. The collector reads the cache at `FILE:/tmp/krb5cc_<uid>`, so `/etc/krb5.conf` must pin it there.
4. Add the target with `ip_mongodb_database_beta_auth_mechanism` set to `GSSAPI`, and set the monitoring credential's user to the principal and its authentication database to `$external`. Our lab entered `none` as the password.

Without a valid ticket the target reports a collection error that begins `Kerberos login failed`, and names the ticket cache and `/etc/krb5.conf`. Kerberos has been proven from a lab host's ticket cache, but not yet from an Enterprise Manager agent host. **Kerberos is tested on database targets only in the beta;** use SCRAM for the replica set, config server and sharded cluster types.

## Add the targets {#add-targets}

The beta has no automatic discovery: you add each target. Add **one database target per `mongod`**, whatever its role (primary, secondary, hidden member, arbiter, shard member or config server member), and **one container target** for each replica set, config server replica set and sharded cluster.

**How members link to their container.** Enterprise Manager links each container to its members from a topology collection, matching each member by the host and port of its database target, so give database targets the host names the replica set itself uses. The topology collection runs when the container target is added and then once a day. **Add the member database targets first**, then the container: a member added later can take up to 24 hours to appear under it, unless you run the collection now on the agent host, as the agent user:

```
emctl control agent runCollection <set target>:ip_mongodb_replica_set_beta MongoReplicaSetTopology
```

(`MongoConfigServerTopology` on a config server target, `MongoClusterTopology` on a cluster target.)

### The properties of each type {#properties}

| Target type | Required | Optional |
|---|---|---|
| `ip_mongodb_database_beta` | `_host`: the `mongod`'s own address, never a load balancer | `_port` (default 27017), `_auth_mechanism`, the TLS properties, `_query_timeout` (milliseconds, default 20000), `_collection_cap` (default 200), `_ns_include_regex` (default `.*`), `_ns_exclude_regex` (default `^(admin|config|local)\.`), `_profiler_show_literals` (default 0), the limited-licence properties ([Licence key](#licence-key)) |
| `ip_mongodb_replica_set_beta`, `ip_mongodb_config_server_rs_beta` | `_seed_uri`: `mongodb://host1:port,host2:port/?replicaSet=<name>` or `mongodb+srv://…` | `_auth_mechanism`, the TLS properties, `_query_timeout` |
| `ip_mongodb_sharded_cluster_beta` | `_seed_uri`: a `mongos`, for example `mongodb://<mongos host>:<port>/` | `_auth_mechanism`, the TLS properties, `_query_timeout`, `_show_literals` (default 0) |

Each property name is the type name followed by the suffix shown, for example `ip_mongodb_replica_set_beta_seed_uri`.

`_profiler_show_literals` and `_show_literals` apply to the target, not to an Enterprise Manager user: set to 1, they show query values to everyone who can view the target ([Open Beta notice, known limitation 13](beta-pre-release.md#known-limitations)). Changing them needs Operator rights on the target; for the change to reach the agent (`emcli modify_target ... -on_agent`), the user also needs, by our inference and not yet tested, at least View rights on the target's monitoring agent. Without it, the change lands in the repository only and values stay hidden.

### A standalone server {#standalone}

One database target. `-host` is the **agent** host that will monitor it, not the MongoDB host:

```
emcli add_target -name="<target>" -type=ip_mongodb_database_beta -host="<agent host>" \
  -properties="ip_mongodb_database_beta_host~<mongod host>||ip_mongodb_database_beta_port~27017" \
  -separator=properties='||' -subseparator=properties='~'
```

Then set its monitoring credential ([The monitoring credential](#monitoring-credential)) and licence key ([Licence key](#licence-key)) straight away. Include "beta" in the target name so beta and GA targets never share a name.

### A replica set {#replica-set}

1. Add one database target per member, as in [A standalone server](#standalone), each with its own host and port, and set the credentials on each.
2. Add the replica set target with a seed list of at least two members and the set name. The plug-in finds hidden members and arbiters itself from the set's configuration:

```
emcli add_target -name="<set target>" -type=ip_mongodb_replica_set_beta -host="<agent host>" \
  -properties="ip_mongodb_replica_set_beta_seed_uri~mongodb://<host1>:<port1>,<host2>:<port2>/?replicaSet=<set name>" \
  -separator=properties='||' -subseparator=properties='~'
```

3. Set the replica set target's monitoring credential and licence key with `-target_type=ip_mongodb_replica_set_beta`.

Replica-set metrics are read on the current primary. While a set has no primary, the metrics that depend on one (lag, flow control, the primary member, the term) are blank rather than 0. The No primary alert waits two polls, and the replication lag, headroom and flow-control alerts are held for at least 120 seconds after an election. In our lab's step-down drill, a routine failover raised one Primary changed alert and no No primary alert.

### A sharded cluster {#sharded-cluster}

A sharded cluster is several targets: a database target per member, one replica set per shard, its config server replica set, and the cluster itself (read through a `mongos`). Create the monitoring user on every set first ([Run the role script](prerequisites.md#run-the-role-script)), and add the targets in this order, so that each container finds its members:

1. **One database target per member** of every shard and of the config server replica set, as in [A standalone server](#standalone), using the shard-local monitoring user. This is the minimum: every member of every shard and of the config server replica set has its own database target. Plan the agent host for it: in our lab, each database target costs about 0.15 of a CPU core on the agent host, measured with the collector CPU fix included in this beta, down from about 0.36 before it. The figure is an estimate from launch counts and the measured CPU per launch: 7.9 collector launches a minute per database target × 1.170 CPU-seconds per launch ÷ 60 = 0.154 cores.
2. **One replica set target per shard** (`ip_mongodb_replica_set_beta`), as in [A replica set](#replica-set). Enterprise Manager links each one to the cluster by its set name and a member.
3. **The config server replica set target** (`ip_mongodb_config_server_rs_beta`), with its members and its set name in `ip_mongodb_config_server_rs_beta_seed_uri`, as in [A replica set](#replica-set).
4. **The cluster target,** with a `mongos` as its seed:

   ```
   emcli add_target -name="<cluster target>" -type=ip_mongodb_sharded_cluster_beta -host="<agent host>" \
     -properties="ip_mongodb_sharded_cluster_beta_seed_uri~mongodb://<mongos host>:<port>/" \
     -separator=properties='||' -subseparator=properties='~'
   ```

5. Set the monitoring credential and licence key on every target, each with its own `-target_type`.

On MongoDB 8.0 and later, the database targets on shard members do not collect per-database, per-collection or per-index statistics, and their self-check says why: MongoDB refuses those reads on a shard member without a maintenance-only role the plug-in never asks for. From 24.1.9.5.0 and 13.5.9.3.0 they send the member no command that MongoDB refuses there, so they report no collection error and do not raise its `unauthorizedDirectShardOps` counter; 24.1.9.4.0 and 13.5.9.2.0 reported an error every 5 minutes, which the upgrade clears. On MongoDB 7.0.11 to 7.x the counter still grows, because a 7.x shard member counts the per-database reads without refusing them, and Explain run against an 8.0+ shard member is still refused ([Open Beta notice, known limitation 14](beta-pre-release.md#known-limitations)). Until the shard members have database targets, the cluster's Monitoring Readiness and License Info pages say that Enterprise Manager holds no database target for its members.

### MongoDB Atlas (experimental) {#atlas}

Atlas Dedicated clusters (M10 and above) are an experimental part of the beta, reached by connection string, and are **untested in the beta**: no Atlas connection has been made in our lab. What the plug-in accepts is a `mongodb+srv://` URI in the seed URI properties, with TLS always on for one. Atlas testing, and the step-by-step Atlas instructions it will produce, are part of the general-availability work; this guide gives no Atlas steps for the beta.

### In the console {#console}

Targets can also be added in the console, from **Setup > Add Target > Add Targets Manually**: choose the type, for example **MongoDB Database (Beta)**, and the agent that will monitor it, fill in its properties, monitoring credentials and licence key, and use **Test Connection** before saving.

### Check the first collection {#first-collection}

```
emcli get_targets -targets="<target>:ip_mongodb_database_beta"
```

The target should read **Up**. In our lab, every node, replica-set and cluster metric group that had data stored its first row within 97 seconds of the credentials being set, and the per-database, per-collection and per-index groups within 129 seconds. Then, in the console:

- the target's **Overview** page fills in;
- on a database target, **License Info** reads `Active` (the other types show their members' licences);
- **Monitoring Readiness** shows every required privilege present ([Check the privileges](prerequisites.md#check-the-privileges)).

The configuration snapshots that compliance reads are collected once a day. To collect one now, run on the agent host, as the agent user:

```
emctl control agent runCollection <target>:ip_mongodb_database_beta MongoDatabaseConfiguration
```

(`MongoReplicaSetConfiguration` on a replica set target, `MongoConfigServerConfiguration` on a config server target.)
