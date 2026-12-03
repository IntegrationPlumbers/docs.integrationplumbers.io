---
title: Install and upgrade
nav_order: 5
---

# Install and upgrade

The beta kit and how to verify it, importing and deploying the plug-in, moving to a later drop, uninstalling, and carrying your thresholds to general availability (GA). For what you need first, see [Prerequisites](prerequisites.md).

## The beta kit {#beta-kit}

Your Integration Plumbers contact provides the release. The plug-in is a signed pre-release, `ip.em.xmgb 24.1.9.<n>.0 (EM 24ai)`, whose files are named after the OPAR, as our other plug-ins' releases are:

- `24.1.9.<n>.0_ip.em.xmgb_2000_0.opar`: the plug-in;
- `24.1.9.<n>.0_ip.em.xmgb_2000_0.opar.build-info.txt`: the build record of that OPAR;
- `SHA256SUMS`: the SHA-256 checksum of the OPAR and of its build record;
- `24.1.9.<n>.0_ip.em.xmgb_2000_0.opar.sig`, `24.1.9.<n>.0_ip.em.xmgb_2000_0.opar.build-info.txt.sig` and `SHA256SUMS.sig`: a signature for each of the three;
- `cosign.pub`: the Integration Plumbers release public key that checks those signatures.

For Enterprise Manager 13.5 the release is `ip.em.xmgb 13.5.9.<n>.0 (EM 13.5)`, and its files carry that version, for example `13.5.9.<n>.0_ip.em.xmgb_2000_0.opar`. Wherever this guide writes `24.1.9.<n>.0`, use the 13.5 version on a 13.5 OMS. A 13.5 OMS refuses the 24ai OPAR ([Enterprise Manager 13.5](#em-13-5)).

Before you import the OPAR, verify the files as [Verify the download](#verify) shows, compare the key there with the `cosign.pub` that came with the release, and import nothing that does not verify.

The role script, `create-roles.js`, the four beta monitoring templates, `ip_mongodb_monitoring_production_<type>_beta_v1.xml`, and the threshold carry-over helper, `threshold-carryover.py` ([Beta to GA: carry your thresholds](#beta-to-ga)), are not in the release: download them from the [Prerequisites page](prerequisites.md#downloads).

## Verify the download {#verify}

Every release, beta and GA, is a GitHub Release whose files are signed with Integration Plumbers' release key. Verify the OPAR against its own signature first, then the other files through `SHA256SUMS`, with cosign 2.x or 3.x, offline:

```
cosign verify-blob --key cosign.pub --signature <opar>.sig --insecure-ignore-tlog=true <opar>
cosign verify-blob --key cosign.pub --signature SHA256SUMS.sig --insecure-ignore-tlog=true SHA256SUMS
sha256sum -c SHA256SUMS --ignore-missing
```

The OPAR's own signature does not depend on its file name; `--ignore-missing` skips a renamed file without an error, so the first command is the one that catches it. On macOS use `shasum -a 256 -c SHA256SUMS --ignore-missing`.

The release signing public key of this plug-in, generated 2026-12-01 (`cosign.pub`, ECDSA P-256, sha256 `e3b165b76ec80e01db7edcc42dbb1908f61c6c978be61825661086484c2d2375`):

```
-----BEGIN PUBLIC KEY-----
MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEJvCuLTBTgx1Tdqe/qbwQA816Uiub
Oyz2eRm9bAoWq8bvUWlKa8StGGx5zxvyl24t74TMO0QWIOQEt5V3zrUJcw==
-----END PUBLIC KEY-----
```

Compare it with the `cosign.pub` attached to a Release before you trust either: that copy arrives through the same channel as the files it verifies.

## Import and deploy the plug-in {#import-and-deploy}

A plug-in reaches Enterprise Manager in three steps: import the OPAR into Self Update, deploy it to the Oracle Management Service (OMS), then deploy it to each agent that will monitor MongoDB.

### Import {#import}

Copy the OPAR to the OMS host, then:

```
emcli login -username=<em administrator>
emcli import_update -file=/tmp/24.1.9.<n>.0_ip.em.xmgb_2000_0.opar -omslocal
```

Self Update never accepts a version string it has already imported, so each drop has its own version.

### Deploy to the OMS {#deploy-oms}

**In the console (recommended):**

1. Open **Setup > Extensibility > Plug-ins**.
2. Expand the **Databases** folder and select the row named **MongoDB (Beta)**, whose **Plug-in ID** column reads `ip.em.xmgb`. The general-availability plug-in, if you have it, is the row named **MongoDB**, with the ID `ip.em.xmgo`.
3. From the **Actions** menu, choose **Deploy On > Management Servers...**, and follow the steps on screen.

Deploying from the console keeps the SYS password off any command line. The deploy may restart the OMS. Once it is done, all four target types are registered.

**With EM CLI (alternative):**

```
emcli deploy_plugin_on_server -plugin=ip.em.xmgb:24.1.9.<n>.0 -dbUser=SYS -dbPassword=<repository SYS password>
emcli get_plugin_deployment_status -plugin=ip.em.xmgb
```

Run the status command until it reports the deployment complete. Be aware of where the password goes:

- On EM 24ai, `-dbUser=SYS -dbPassword=` is the only accepted form (`-sys_password` is refused).
- A password given as `-dbPassword=<value>` is visible in `ps` on the OMS host while emcli runs, is kept in your shell history, and, run through `sudo`, is written to the OMS host's system journal.
- If you leave out `-dbUser` and `-dbPassword`, EM 24ai asks for the repository password interactively, which keeps it out of `ps` and your shell history. The prompt needs a terminal: run from a script or over ssh without a terminal, emcli cannot ask, and the command fails.

### Deploy to each agent {#deploy-agents}

In the console, select the plug-in on the same **Setup > Extensibility > Plug-ins** page, choose **Actions > Deploy On > Management Agent...**, and select each agent that will monitor MongoDB. With EM CLI (no password needed):

```
emcli deploy_plugin_on_agent -plugin=ip.em.xmgb:24.1.9.<n>.0 -agent_names="<agent host>:<agent port>"
emcli get_plugin_deployment_status -plugin=ip.em.xmgb
```

Repeat for every agent that will monitor a MongoDB target.

### Check the deployment {#check-deployment}

```
emcli list_plugins_on_server
```

`ip.em.xmgb` must be listed at the version you deployed. A GA plug-in already on the same OMS is not affected; in our lab the beta and GA were deployed side by side.

### Moving to a later drop, and the OMS restart {#upgrade}

Import the new drop and deploy it to the OMS and to every agent, exactly as above. Targets, credentials and history are kept.

**After an upgrade that appends columns to a metric group, restart the OMS once: `emctl stop oms; emctl start oms`.** An OMS keeps each target type's column list in memory, so columns appended to a group it has already registered stay blank (a STRING column has no row at all) until it restarts, and a condition on such a column has nothing to evaluate. The deploy reports success either way. Deploy to the OMS and to every agent first; a first install needs no restart.

The [release notes](whats-new.md) say which drops append columns ([24.1.9.5.0 and 13.5.9.3.0](whats-new.md#this-drop) append one), and give the full runbook for the [one drop](whats-new.md#drop-24-1-9-4-0) whose configuration snapshot does not load at all without the restart (there, a plain `emctl stop oms` returned without stopping anything when Node Manager was not running: use `emctl stop oms -all -force` and check `emctl status oms` before the start).

## Enterprise Manager 13.5 {#em-13-5}

The beta ships for Enterprise Manager 13.5 (RU ≥ 22) while under Oracle support, as its own edition: `13.5.9.<n>.0_ip.em.xmgb_2000_0.opar`. The current 13.5 drop is 13.5.9.3.0, beside 24.1.9.5.0 for 24ai; the first was 13.5.9.2.0, beside 24.1.9.4.0. Follow the same steps, on this page and on the [Targets and properties](targets-and-properties.md), [Alerts and templates](alerts-and-templates.md) and [Compliance standards](compliance-standards.md) pages, with the 13.5 version in place of `24.1.9.<n>.0`. For example, the import is `emcli import_update -file=/tmp/13.5.9.<n>.0_ip.em.xmgb_2000_0.opar -omslocal`, and the deploys name `-plugin=ip.em.xmgb:13.5.9.<n>.0`.

- **Use the OPAR built for your line.** A 13.5 OMS refuses the 24ai OPAR; install the OPAR built for your line.
- **`deploy_plugin_on_server`:** the `-dbUser=SYS -dbPassword=` form shown in [Deploy to the OMS](#deploy-oms) is documented for 13.5 as well. Our lab's 13.5 deploy used the older `-sys_password=` form, which 13.5 also accepts. The bullet there about the interactive password prompt describes EM 24ai.
- **Tested on 13.5:** in our lab, Enterprise Manager 13.5 Release Update 35 ran the beta. That covered the import and both deploys ([Import and deploy the plug-in](#import-and-deploy)), the monitoring credential and licence key ([Credentials](targets-and-properties.md#credentials)), one target of each type added and collecting ([Add the targets](targets-and-properties.md#add-targets)), and every beta page drawn.
- **Not exercised on 13.5:** the monitoring-template verbs of [Alerts and templates](alerts-and-templates.md), which are documented in their 24ai form; the compliance checks of [Compliance standards](compliance-standards.md); and the interactive prompt of [Deploy to the OMS](#deploy-oms). The deeper testing was on 24ai.

## Uninstall {#uninstall}

**Moving to GA?** Carry the thresholds you changed first ([Beta to GA: carry your thresholds](#beta-to-ga); the import step was verified in our lab on 2 December 2026), and keep the beta targets until that is done.

1. **Before anything else, record what you will need again.** Undeploying from an agent deletes every one of the plug-in's targets on that agent, permanently, and a full undeploy deletes every named credential of a credential type the plug-in defines, without a log entry. Note each target's properties and the names of those credentials first.
2. **Undeploy from every agent, then from the OMS.** The OMS undeploy refuses while any agent still holds the plug-in.
   - **In the console (recommended):** on **Setup > Extensibility > Plug-ins**, expand **Databases** and select the **MongoDB (Beta)** row, whose **Plug-in ID** reads `ip.em.xmgb` (not the **MongoDB** row, `ip.em.xmgo`, which is the general-availability plug-in). Choose **Actions > Undeploy From > Management Agent...** for each agent, then **Actions > Undeploy From > Management Servers...**. The **Undeploy From** button on the page's toolbar offers the same two items.
   - **With EM CLI (alternative):**

     ```
     emcli undeploy_plugin_from_agent -plugin=ip.em.xmgb -agent_names="<agent host>:<agent port>" -delete_targets
     emcli undeploy_plugin_from_server -plugin=ip.em.xmgb -dbUser=SYS -dbPassword=<repository SYS password>
     ```

     The server undeploy takes the repository password the same way as the deploy, with the same exposure ([Deploy to the OMS](#deploy-oms)): it is visible in `ps` on the OMS host while emcli runs.
3. **Remove the per-target state on each agent host by hand:** `<agentStateDir>/ip_plugin/xmgb/`. Enterprise Manager does not remove anything under `agentStateDir`.
4. **Delete the monitoring templates in the console** if you no longer want them ([Alerts and templates](alerts-and-templates.md)).
5. **On the MongoDB side,** remove the monitoring user and roles if you no longer need them. Drop the user first, then each role the role script created, as the user administrator, wherever you ran the script ([Run the role script](prerequisites.md#run-the-role-script): on a sharded cluster, through a `mongos`, which also removes them from the config server replica set, and on the primary of every shard replica set):

   ```
   db.getSiblingDB("admin").dropUser("<monitoring user>")
   db.getSiblingDB("admin").dropRole("ipMonitor")
   db.getSiblingDB("admin").dropRole("ipMonitorExplain")
   db.getSiblingDB("admin").dropRole("ipMonitorCompliance")
   ```

   Dropping a role also removes it from any other user that holds it.

What a full undeploy leaves behind on the OMS: earlier plug-in homes, the plug-in's job type and derivation rules. They do no harm, but the OMS is not a clean install for those objects afterwards.

## Beta to GA: carry your thresholds {#beta-to-ga}

GA (`ip.em.xmgo`) is a different plug-in from the beta (`ip.em.xmgb`), with its own target types, so moving to GA is a clean install: the GA targets start at GA's shipped thresholds. This step copies the thresholds **you changed** on the beta targets onto the GA targets that replace them. It does not copy metric history, incidents, collection schedules, corrective actions, credentials or blackouts; those stay with the beta targets.

**What maps to what.** The beta build renames the plug-in tag, the four target types and their property names, and nothing else: every metric name and column name is the same in both editions (checked on every build).

| Beta | GA |
|---|---|
| plug-in `ip.em.xmgb` | `ip.em.xmgo` |
| `ip_mongodb_database_beta`, `ip_mongodb_replica_set_beta`, `ip_mongodb_config_server_rs_beta`, `ip_mongodb_sharded_cluster_beta` | the same without `_beta` |
| the beta target's name | the name you give the GA target (`--ga-name BETA=GA`) |
| metric and column names | unchanged |

A GA release can still differ from the beta drop you ran: a Condition can be replaced or its default can move. The plan below checks each threshold against GA's own Conditions and lists any it cannot carry, with the reason.

The helper is `threshold-carryover.py`, version 1.1.2: download it from the [Prerequisites page](prerequisites.md#downloads) ([threshold-carryover.py](downloads/threshold-carryover.py), sha256 `f86015a25f007ceb68057ef5034fb64f1e4b25792e7c24f29ceb33a9df95eb57`), check its checksum (`sha256sum threshold-carryover.py`, or `shasum -a 256` on macOS), and `python3 -I threshold-carryover.py --version` prints its version. It needs Python 3 only and reads files: it never connects to EM and never changes a threshold.

1. **Export from the beta, read-only.** Keep the beta targets until step 5 is done. The proven route is SQL\*Plus against the EM repository, connected as SYSMAN or as a user granted SELECT on `SYSMAN.MGMT$TARGET_THRESHOLDS`. `sql --sqlplus` prints the whole script: the SET lines a clean spool needs (`pagesize 0`, `linesize 32767`, `trimspool on`, no headings or feedback), the SELECT, and `exit`.

   ```sh
   python3 -I threshold-carryover.py sql --sqlplus > export.sql
   sqlplus -s sysman@<repository> @export.sql > beta-thresholds.txt
   ```

   *Not yet verified:* the same SELECT through EM CLI, which runs it as `MGMT_VIEW`: `emcli list -sql="$(python3 -I threshold-carryover.py sql)" -format="name:script" > beta-thresholds.txt`.

   Each threshold is one line starting `XMGB_THR|`; anything else in the file is ignored. `--target NAME` (repeatable) limits the export to some targets.

2. **Find both editions' shipped defaults.** On the OMS host: `$OMS_HOME/plugins/ip.em.xmgb.oms.plugin_<beta version>/metadata/default_collection` and, once GA is deployed, `$OMS_HOME/plugins/ip.em.xmgo.oms.plugin_<GA version>/metadata/default_collection`. Copy the two directories if you run the helper elsewhere.

3. **Install GA and add the GA targets** (a clean install). Apply any GA monitoring template now, before step 5: applying a template afterwards overwrites the thresholds it names. If the GA targets belong to an Administration Group, its template is re-applied on a schedule and overwrites an imported threshold unless that threshold has `prevent_override` set. For those targets, make the plan with `--prevent-override` (step 4): it adds `-prevent_override='1'` to every import command. Or put the thresholds in the group's template instead. The commands carry no `-force`, so if you miss a target in a group, emcli stops on it with an Administration Group error instead of saving a threshold the template will overwrite: re-make the plan with `--prevent-override` and run that command again.

4. **Make the plan.**

   ```sh
   python3 -I threshold-carryover.py plan --export beta-thresholds.txt \
     --beta-collection <beta default_collection> --ga-collection <GA default_collection> \
     --ga-name rs0-beta=rs0 --ga-name mongo1-27017-beta=mongo1-27017 > plan.txt
   # add --prevent-override for GA targets in an Administration Group (step 3)
   ```

   The plan keeps only thresholds that differ from the beta's shipped default, so a default the GA release changed is not overwritten with the old beta value. Every line of it that is not a command starts with `#`. Read its sections:
   - *Changed thresholds*: each one, with the beta default beside it.
   - *NOT CARRIED*, with the reason and the values to set by hand in the console (*Monitoring > Metric and Collection Settings*) if you still want them: GA ships no Condition on that column any more (whether emcli could set one there is not proven, so it is not tried); the operator differs, because GA changed it or because it was changed on the beta target; GA ships only per-key Conditions on the column; or the threshold is **per key** (for one database, index or member). Per-key thresholds are never imported: EM CLI's `-key_columns` form is not proven on EM 24ai.
   - *Import*: one `emcli modify_threshold` per carried threshold. It sets only the values you changed (warning, critical, occurrences); the others keep GA's own default. Not Defined is written `" "`, and a threshold you had locked against template changes carries `-prevent_override='1'`. A `# WARNING` line before a command means the result would pair a warning and a critical that EM calls incoherent (for example a warning above the critical for "Greater Than"); emcli refuses that command, so set both values. A threshold whose value is already GA's default still gets its command, marked as such: it changes nothing unless a template applied in step 3 changed that column.

5. **Import.** Log in to EM CLI as a user with Operator rights on the GA targets, review the *Import* commands and run them. Then run the `get_threshold` commands under *Check* and compare them with the plan.

6. **Retire the beta.** Only now remove the beta targets and undeploy `ip.em.xmgb`.

Lab record: the SQL\*Plus export and the plan ran read-only in our lab on 2026-11-27 against the four beta targets (20 thresholds, none changed from the default, so no import command). Then the whole procedure, import included, ran for one changed threshold: warning 80 / critical 95 on `connection_utilisation_pct` of a beta database target, carried from a beta build to a GA build on an Integration Plumbers lab OMS, 2026-12-02. The export read 12 thresholds and the plan printed one import command for the target's GA twin. It ran as printed, and `get_threshold` then read 80 / 95 on the GA target, with GA's own occurrences kept (5; the beta's are 3). Both targets were then set back.
