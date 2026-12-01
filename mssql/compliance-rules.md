---
title: Compliance rules
nav_order: 21
---

# Compliance rules

The plug-in ships fourteen compliance rules. They evaluate against data already collected, so they cost nothing extra to run against the instance.

> **Prerequisites for this page**
> - The compliance standard associated with the target. See [Where results appear](#where).
> - The monitoring login. The rules evaluate against configuration the plug-in already collects, and need no additional grants.

**In this page:** The rules · Where results appear · How they evaluate · A note on xp_cmdshell

## The rules {#the-rules}

| Rule | Flags | Severity |
| :--- | :--- | :--- |
| SQL Server Version Nearing or Past End of Support | An instance on SQL Server 2016 or earlier, a release at or past Microsoft's end of support | Warning |
| Database AUTO_SHRINK Enabled | A database set to shrink itself automatically | Warning |
| Max Server Memory Not Configured | Max server memory left at its default of 2147483647, which is unlimited | Minor Warning |
| Max Degree of Parallelism At Default | Max degree of parallelism left at 0, the default | Minor Warning |
| Max Worker Threads Manually Overridden | Max worker threads set to anything other than 0, a setting best left automatic | Minor Warning |
| CLR Integration Enabled | CLR turned on | Warning |
| xp_cmdshell Enabled | Shell execution from SQL turned on | Critical |
| File Autogrowth Set To Percentage | A file set to grow by a percentage, which grows unpredictably as the file gets larger | Minor Warning |
| Database Has Multiple Transaction Log Files | More than one log file, which gains nothing | Minor Warning |
| Database Backup Is Stale | Most recent backup more than 7 days old | Warning |
| Full-Recovery Database Without Log Backup | FULL or BULK_LOGGED recovery model with no log backup ever taken, so the log grows without bound | Warning |
| Index Fragmentation - Reorganize Recommended | Fragmentation from 5% up to 30%, where a reorganise is the fix | Minor Warning |
| Index Fragmentation - Rebuild Recommended | Fragmentation of 30% or more, where a rebuild is the fix | Warning |
| SQL Server Agent Not Set To Automatic Start | The Agent service not set to start automatically | Warning |

Each rule carries a recommendation describing what to do about it, not just what is wrong. Where the fix is a statement, the recommendation gives it:

- **AUTO_SHRINK:** `ALTER DATABASE [name] SET AUTO_SHRINK OFF`.
- **CLR:** `EXEC sp_configure 'clr enabled', 0; RECONFIGURE`. Where CLR is needed, keep `clr strict security` on and sign the assemblies.
- **xp_cmdshell:** `EXEC sp_configure 'xp_cmdshell', 0; RECONFIGURE`.
- **Percentage autogrowth:** `ALTER DATABASE [name] MODIFY FILE (NAME = ..., FILEGROWTH = <fixed size>MB)`.
- **Reorganize:** `ALTER INDEX [name] ON [schema].[table] REORGANIZE`.
- **Rebuild:** `ALTER INDEX [name] ON [schema].[table] REBUILD`, online on Enterprise edition to shorten the maintenance window.

The others are settings to choose: max server memory set to leave room for the operating system, max degree of parallelism bounded to the cores of one NUMA node and at most 8 for general workloads, max worker threads back to 0, the Agent service set to Automatic, a single log file per database, a backup schedule, and an upgrade to SQL Server 2019, 2022 or 2025.

## Where results appear {#where}

On the target's **Compliance** → **Results** page in Enterprise Manager. Compliance results are per target, so an estate view comes from Enterprise Manager's own compliance dashboards rather than from the plug-in.

The version end-of-support rule is the one most estates should look at first — it is the rule that finds the instances nobody remembered were still running.

## How they evaluate {#how}

Rules read values from collected metrics rather than querying the instance themselves. Two consequences worth knowing:

- A rule cannot produce a result before the metric it depends on has collected. On a newly added target, configuration-derived rules stay unevaluated until the first configuration collection — up to 24 hours. See [Targets and properties](targets-and-properties.md#new-target).
- Turning off a collection turns off the rules that depend on it.

Not every rule waits a day for its data. The Agent start-mode rule reads a metric collected every 5 minutes, the two backup rules one collected hourly, and the two fragmentation rules one collected every six hours. The version, AUTO_SHRINK, server-setting and file rules read data collected once a day.

The end-of-support rule fires on SQL Server 2016 and earlier. Releases still inside their support lifecycle do not trigger it, so a clean result on a 2019 instance is a correct result rather than a rule that failed to run.

## A note on xp_cmdshell {#xp-cmdshell}

The plug-in flags `xp_cmdshell` as a finding, and it does not ask you to enable it. Its own backup and restore jobs use native T-SQL.

This is worth stating plainly because some monitoring tools require the very setting they warn you about. This one does not.

## Related

- [Monitoring pages](monitoring-pages.md#capacity) - the Capacity page, which covers adjacent ground
- [Alerts and thresholds](alerts-and-thresholds.md) - metric thresholds, which are a separate mechanism
- [Credentials](credentials.md#why-not-sysadmin) - the least-privilege position the rules assume
- [Prerequisites](prerequisites.md#supported-versions) - the versions the end-of-support rule checks against
