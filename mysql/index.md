---
title: MySQL Plug-in
nav_order: 0
---

# MySQL Plug-in

## Integration Plumbers

### Oracle Enterprise Manager Plug-in for MySQL User Guide

*General Availability · `24.1.12.0.0` for Enterprise Manager 24ai · `13.5.12.0.0` for Enterprise Manager 13.5*
*December 2026*

This release ships as two plug-in builds with the same features: one for Enterprise Manager 24ai and one for Enterprise Manager 13.5. Enterprise Manager decides whether it will accept a plug-in from the toolkit it was built with, not from its version number, so the two are not interchangeable. Install the build that matches your Enterprise Manager. Everything in this guide applies to both.

<details>
<summary>Legal Notice</summary>

Information in this document is subject to change without notice. Complying with all applicable copyright laws is the responsibility of the user. No part of this document may be reproduced or transmitted in any form without the express written permission of Integration Plumbers.

© 2026 Integration Plumbers. All rights reserved.

MySQL is a trademark of Oracle Corporation and/or its affiliates. Oracle and Enterprise Manager are trademarks of Oracle Corporation.

</details>

## Where to start

| If you want to | Go to |
| :--- | :--- |
| Install it and see a target, quickly | [Getting started](getting-started.md) |
| Check your estate is ready | [Prerequisites](prerequisites.md) |
| Add your first instance | [Targets and properties](targets-and-properties.md) |
| Understand what a page is telling you | [Monitoring pages](monitoring-pages.md) |
| Look up a metric | [Metrics reference](metrics-reference.md) |
| Tune what alerts you | [Alerts and thresholds](alerts-and-thresholds.md) |
| Fix something that is wrong | [Troubleshooting](troubleshooting.md) |
| Know what changed | [What's new](whats-new.md) |

## Introduction

This chapter describes what the plug-in monitors, the platforms it supports and its security posture.
**Topics:** 1.1 What the plug-in monitors · 1.2 Target types · 1.3 Supported MySQL versions and platforms · 1.4 Release status · 1.5 Security
## 1.1 What the plug-in monitors
The plug-in makes MySQL a first-class Enterprise Manager target. MySQL servers, InnoDB Clusters, InnoDB ClusterSets and MySQL Routers appear in the same console, the same target navigation, the same incident and notification rules, and the same compliance results as the Oracle Database, host and middleware targets you already run. Collections run from a management agent over JDBC using an ordinary read-only MySQL account (a MySQL Router target is read over the Router's REST API instead, with a REST user), so there is nothing to install on the database host and no second monitoring tool to operate.

What you get once a target is up:

- availability, and the reason a server is down;
- server and workload performance: InnoDB buffer pool, row lock waits, memory, file I/O, connections, and per-table and per-user activity;
- statement performance from the Performance Schema digest tables, with Query Analyzer and its trends;
- replication health, from asynchronous replica lag through Group Replication consensus, messaging and certification, to ClusterSet disaster-recovery readiness;
- backup visibility built from what MySQL Enterprise Backup and Percona XtraBackup record in the server itself;
- daily configuration snapshots that feed Enterprise Manager's configuration history and comparison;
- a security and administration posture scored by the MySQL compliance framework the plug-in ships.

Forty-three thresholds arrive already set ([7.1](alerts-and-thresholds.md#71-default-thresholds)), so a freshly added target raises real incidents without any tuning.

## 1.2 Target types
The plug-in adds four target types. Which ones you use depends on how your MySQL estate is built. A standalone estate needs only the first.

| Target type | What it represents | How many you add |
|---|---|---|
| **MySQL Database** (`ip_mysql_database`) | One MySQL server instance, standalone or a member of a cluster | One per server instance you want to monitor |
| **MySQL InnoDB Cluster** (`ip_mysql_cluster`) | One InnoDB Cluster, or the Group Replication group behind it, as a whole: membership, consensus, certification and backup source | One per cluster, pointed at a MySQL Router endpoint or at any member |
| **MySQL InnoDB ClusterSet** (`ip_mysql_clusterset`) | One InnoDB ClusterSet: a primary cluster, its replica clusters and the replication between them | One per ClusterSet, pointed at a MySQL Router endpoint or at the primary cluster |
| **MySQL Router** (`ip_mysql_router`) | One MySQL Router process, read through the Router's own REST API: whether it is running, whether its view of the cluster is current, and whether its routes are alive | One per Router process, reached on the Router's REST port |

The four types are independent of each other. A cluster or ClusterSet target does not create database targets for its members, and it does not need them: add whichever types match the questions you need answered. Most estates run database targets for every instance and one cluster or ClusterSet target above them, so that instance-level detail and group-level health both have somewhere to live.

A MySQL Router target is a different thing from the Router endpoint that a Cluster or ClusterSet target can connect through. The `(Router) Host` and `(Router) Port` of a Cluster or ClusterSet target ([4.1](targets-and-properties.md#41-target-properties)) send that target's own MySQL connection through a Router's client port, and that connection does not monitor the Router. A MySQL Router target monitors the Router itself: it connects to the Router's REST port with a REST user, never logs in to MySQL, and needs no MySQL monitoring account.

You can use either, or both. When a Router target exists for a Router that serves a cluster or ClusterSet you monitor, associate the two ([4.3](targets-and-properties.md#43-add-a-target-with-em-cli)) so that the ClusterSet Overview can show the Router target against its registration ([5.3](monitoring-pages.md#53-mysql-innodb-clusterset-pages)).

A MySQL Router target is not licensed. The licensed unit is the MySQL Database instance. Cluster and ClusterSet targets carry no license either, and a Router sits in front of the licensed instances. The Router type has no license key, no `License` metric and no license gate on its collections.

> **Note:** Each target carries its own monitoring properties and credentials, including its own TLS Mode. Nothing is inherited from another target. See [4.1](targets-and-properties.md#41-target-properties).

## 1.3 Supported MySQL versions and platforms
**The plug-in does not block MySQL versions it has not seen.** MySQL releases are, in our experience, backward compatible for monitoring purposes, so a server newer than the matrix below is expected to work: add it, and the plug-in attempts full monitoring. We certify versions in this documentation as we validate them, prioritizing LTS releases, the series MySQL publishes dedicated release repositories for. If an uncertified version misbehaves, the metric groups it affects degrade to collection errors on those groups; they do not take monitoring of the target down as a whole.

Certification as of this build:

| Target | Tier | Status |
|---|---|---|
| MySQL 8.4 LTS | Comprehensive | **Certified** (primary reference platform) |
| MySQL 9.7 LTS | Comprehensive | **Certified** (2026-07-28) |
| MySQL 8.0 | Basic | Supported and continuously exercised in our lab. Note 8.0 reached end of life in April 2026; plan your upgrade |
| MySQL 9.5 commercial (standalone) | Comprehensive | **Certified** (2026-10-24, MySQL 9.5.0-commercial: every metric group collecting with zero collection errors over seven days) |
| MySQL 26.10 innovation | Comprehensive | **Certified** (2026-10-24, MySQL 26.10.0 Community: the same 51 metric groups as the 9.7 LTS reference target on the same OMS, zero collection errors) |
| MySQL 9.6 / 26.7 innovation releases | | Expected to work; not yet certified |
| InnoDB Cluster (Group Replication, 8.4 and 9.7) | Comprehensive | **Certified** on MySQL 8.4 (cluster target with member stats) and on MySQL 9.7 LTS (2026-12-11, MySQL 9.7.4: a three-member cluster monitored by member list and through MySQL Router 9.7.1, every metric group collecting with zero collection errors over 49 hours) |
| InnoDB ClusterSet | Comprehensive | **Certified** on MySQL 8.4 (2026-10-25, MySQL 8.4.13: a primary cluster of three members and one replica cluster, DR Promotion Ready assessed by the MySQL Shell AdminAPI from the first collection, zero collection errors over the soak); validated on MySQL 9.5 commercial since 2026-07-29 |
| MySQL Router 8.4 LTS and 9.x (REST API) | Comprehensive | **Certified** on Router 9.5.0 and Router 8.4.10 (2026-11-16, EM 24ai and EM 13.5: Router restart and loss-of-every-destination tests, then a 48-hour soak with zero collection errors) |
| MySQL Router 8.0 | | **Not offered.** Router 8.0 is past its end of life; the Router target covers Router 8.4 LTS and 9.x |
| Amazon RDS for MySQL 8.4 | Comprehensive | **Certified** (2026-09-09, RDS MySQL 8.4.11), added manually, see [4.4](targets-and-properties.md#44-autodiscovery); managed-service notes there |
| Amazon Aurora MySQL 8.4 | Comprehensive | **Certified** (2026-10-24, Aurora MySQL 8.4.8 Serverless v2: the same metric groups as the RDS MySQL 8.4 reference with zero collection errors), added manually, see [4.4](targets-and-properties.md#44-autodiscovery); managed-service notes there |
| OCI MySQL HeatWave 8.4 | Comprehensive | **Certified** (2026-10-25, HeatWave MySQL 8.4.13, one standalone DB System reached through a Network Load Balancer: every metric group the Aurora MySQL 8.4 reference holds, plus the audit-log group, with zero collection errors), added manually, see [4.4](targets-and-properties.md#44-autodiscovery); managed-service notes there |
| Google Cloud SQL for MySQL 8.4 | Comprehensive | **Certified** (2026-11-18, Cloud SQL for MySQL 8.4.11, one standalone Enterprise edition instance reached on its public IP: every metric group the self-managed 8.4 reference holds except the backup-history and replica groups a standalone managed instance cannot have, with zero collection errors), added manually, see [4.4](targets-and-properties.md#44-autodiscovery); managed-service notes there |
| MySQL 8.4 LTS on a cloud virtual machine | Comprehensive | **Validated** on Google Compute Engine (2026-11-18, MySQL Community 8.4.11 on a Compute Engine VM, monitored by a remote agent over TLS: every metric group the 9.7 LTS reference target holds, with zero collection errors). A self-managed server on a cloud VM is an ordinary MySQL target: add it manually ([4.2](targets-and-properties.md#42-add-a-target-manually) or 4.3) when no agent runs on the VM, or let an agent on the VM discover it |
| Azure Database for MySQL | | Supported, added manually, see [4.4](targets-and-properties.md#44-autodiscovery); not yet certified |
| MariaDB | | **Supported.** Create the monitoring account with the MariaDB grant set in [2.4](prerequisites.md#24-the-monitoring-user). MariaDB has diverged from MySQL's `performance_schema` and InnoDB status output, so a few metric groups are not collected or stay empty on MariaDB, see [4.4](targets-and-properties.md#44-autodiscovery) |
| EM 24ai (24.1) | | **Certified**, including the UI |
| EM 13.5 | | **Certified**, the MySQL Database, MySQL InnoDB Cluster and MySQL InnoDB ClusterSet target types with the same features as on 24ai; console pages checked as in the note below. Supported in GA and GA Update 1; not built for releases after that |
| Enterprise Manager MCP Server (24ai RU12 and later) | | **Validated** 2026-12-08 on EM 24ai Release Update 15 with release 24.1.12.0.0: the database, cluster and ClusterSet target types, their metric groups, units and incidents project to an AI client. A MySQL Router target is listed and its 7 metric groups return rows (checked 2026-12-04). First validated 2026-09-30 on 24.1.0.12 with a pre-release build. See [chapter 11](mcp-server.md#the-plug-in-and-the-enterprise-manager-mcp-server) |

**Enterprise Manager platform.** This release is certified on Enterprise Manager 24ai (24.1), including its console pages, and on Enterprise Manager 13.5 as the note below describes. Enterprise Manager 24ai is the reference platform.

> **Note:** The Enterprise Manager 13.5 edition is built from the same source as the 24ai edition and ships with this release. On 13.5, collection and compliance are certified in our lab. All 28 console pages of the three target types, including the MySQL InnoDB Cluster and MySQL InnoDB ClusterSet pages, were walked on the GA 13.5.10.0.0 build on 2026-10-25 (and on a pre-release build on 2026-10-08 and 09), and none raised an Enterprise Manager error dialog. On 13.5, some tables keep the column widths that Enterprise Manager's own table component gives them, rather than being sized to their content as on 24ai. Treat 24ai as the reference platform and report any 13.5 rendering difference you see.

> **Note:** **Enterprise Manager 13.5 support ends after GA Update 1.** The 13.5 edition is supported in GA and in GA Update 1 (2026-12-01), and it is not built for releases after that, because Oracle's Extended Support for Enterprise Manager 13.5 ends on 2026-12-31. Releases after Update 1 are built for Enterprise Manager 24ai only. Plan the move of your Enterprise Manager to 24ai before then.

## 1.4 Release status
This is GA Update 1 (24.1.12.0.0 for Enterprise Manager 24ai, 13.5.12.0.0 for Enterprise Manager 13.5) of the plug-in, the update to the generally available (GA) release 24.1.10.0.0 / 13.5.10.0.0. It covers the three target types, their metric groups and pages, the shipped thresholds, the compliance framework, the Run EXPLAIN job and the connection options ([10.5](whats-new.md#105-update-1-2026-12-01) lists what Update 1 adds to GA, and 10.4 what GA added to the earlier builds). Every one of those has been deployed and exercised against live MySQL targets in our lab before shipping. Everything we know to be incomplete or unproven is in the boundaries lists in [10.5](whats-new.md#105-update-1-2026-12-01) and 10.4 rather than left for you to discover.

A GA installation (24.1.10.0.0 or 13.5.10.0.0) upgrades in place to Update 1 with its targets kept ([3.4](install-and-upgrade.md#34-upgrading), 10.5). Open Beta and earlier pre-GA builds do not upgrade in place: install fresh and create the targets new, and the onboarding script moves an existing estate across ([4.7](targets-and-properties.md#47-bulk-onboarding-and-migration)).

**Give us feedback.** Send findings (bugs, confusing metrics, missing thresholds, unclear documentation) to support; the troubleshooting page says where and what to include. Include the plug-in version (`emcli list_plugins_on_server`), the MySQL version, and the metric group or console page involved. If you hit something that is not in the boundaries lists in [10.5](whats-new.md#105-update-1-2026-12-01) and 10.4, we especially want to hear about it.

> **Note:** [Chapter 6](metrics-reference.md#metrics-reference) points to the generated metrics reference, which is produced from the plug-in's own metadata for this exact build. Where this guide and the reference differ on a column, a unit or a threshold, the reference is authoritative.

## 1.5 Security
This section states what the plug-in connects to, how it handles credentials, and how to report a vulnerability.

**Connections the plug-in opens.** Every connection starts on the agent host and goes to a system you named in a target's properties:

- A JDBC connection to the monitored MySQL server ([2.3](prerequisites.md#23-network-and-ports)).
- MySQL Shell, run on the agent host, to the members of a Cluster or ClusterSet target ([2.2](prerequisites.md#22-mysql-shell-for-cluster-and-clusterset-targets)).
- HTTPS to the MySQL Router REST API, for a target that has one configured ([2.10](prerequisites.md#210-mysql-router-rest-api)).
- A TCP connection test to each endpoint a target lists, for the Monitoring Readiness page.

The plug-in opens no other connection. It does not contact Integration Plumbers or any other outside host, and it sends no usage data.

**Credentials.** Monitoring credentials stay in Enterprise Manager's credential store. The agent hands them to the collector on standard input for each collection. MySQL Shell receives its password in an environment variable of the process the plug-in starts. A password is never placed on a command line, where other users of the host could read it.

**License check.** The license key is validated on the agent host, with no network call.

**Hardening in this release.**

- The plug-in's on-disk cache accepts only a fixed list of data types when it is read back, which closes deserialization of untrusted data (CWE-502).
- Values that come from a monitored server or from target properties have line breaks removed before they are written to the plug-in log, which closes log forging (CWE-117).
- Connector/J features that can read local files or run several statements in one call are turned off on every connection.

**Dependencies.** The components shipped inside the plug-in are scanned for known vulnerabilities on every pull request, and a finding of high or critical severity fails the check. A software bill of materials (SBOM, CycloneDX format) is produced for each release and is available on request.

**Reporting a vulnerability.** Write to `helpdesk@integrationplumbers.io` with the plug-in version and a description of the issue. Do not include passwords or license keys.
