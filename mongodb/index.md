---
title: MongoDB Plug-in
nav_order: 0
---

# MongoDB Plug-in

## Integration Plumbers

### Oracle Enterprise Manager Plug-in for MongoDB User Guide

*Open Beta · `24.1.9.5.0` for Enterprise Manager 24ai · `13.5.9.3.0` for Enterprise Manager 13.5*  
*December 2026*

This guide covers the **Open Beta** of the MongoDB plug-in, `ip.em.xmgb`, in two editions built from one source: **24.1.9.5.0** for Enterprise Manager 24ai and **13.5.9.3.0** for Enterprise Manager 13.5 (Release Update 22 or later, while under Oracle support). This drop replaces the first drop, 24.1.9.4.0 and 13.5.9.2.0, and upgrades it in place. Each line has its own OPAR, and a 13.5 OMS refuses the 24ai OPAR: install the OPAR built for your line. Everything in this guide applies to both, except where a page says otherwise; [Install and upgrade: Enterprise Manager 13.5](install-and-upgrade.md#em-13-5) has what differs on 13.5.

<details>
<summary>Legal Notice</summary>

Information in this document, including URL and other Internet Website references, is subject to change without notice. Unless otherwise noted, the companies, organizations, products, domain names, e-mail addresses, logos, people, places, and events depicted in examples herein are fictitious. No association with any real company, organization, product, domain name, e-mail address, logo, person, place, or event is intended or should be inferred.

Complying with all applicable copyright laws is the responsibility of the user. Without limiting the rights under copyright, no part of this document may be reproduced, stored in or introduced into a retrieval system, or transmitted in any form or by any means (electronic, mechanical, photocopying, recording, or otherwise), or for any purpose, without the express written permission of Integration Plumbers.

© 2026 Integration Plumbers. All rights reserved.

MongoDB is a registered trademark of MongoDB, Inc. Oracle and Enterprise Manager are trademarks of Oracle Corporation and/or its affiliates.

</details>

## Where to start

| If you want to | Go to |
| :--- | :--- |
| Read the beta terms, what the beta covers and its known limitations | [Open Beta notice](beta-pre-release.md) |
| See what this drop changes, before or after an upgrade | [What's new](whats-new.md) |
| Install it and see a target, quickly | [Getting started](getting-started.md) |
| Check your estate is ready, and create the monitoring roles and user | [Prerequisites](prerequisites.md) |
| Import and deploy the plug-in, move to a later drop, or uninstall | [Install and upgrade](install-and-upgrade.md) |
| Set the credentials and add a standalone server, a replica set or a sharded cluster | [Targets and properties](targets-and-properties.md) |
| Apply the Production monitoring templates | [Alerts and templates](alerts-and-templates.md) |
| Turn on the compliance content | [Compliance standards](compliance-standards.md) |
| Fix something that is wrong | [Troubleshooting](troubleshooting.md) |

## What the plug-in monitors

Many of us run MongoDB beside Oracle and watch it from a second console, or not at all. This beta brings MongoDB into the Enterprise Manager you already use, so the same people, templates, incident rules and notifications cover both.

**The short version:** this is a read-only beta of the MongoDB plug-in for Enterprise Manager 24ai and 13.5. It monitors standalone servers, replica sets, config server replica sets and sharded clusters through one least-privilege monitoring account, with no host agent on the MongoDB servers. It is for evaluation outside production, it is supported on a best-effort basis, and moving from it to general availability is a clean install.

What the beta covers, what it does not, and the tested configurations are in the [Open Beta notice, section 5](beta-pre-release.md#5-what-the-beta-covers-and-known-limitations).

## Names used in this guide {#names}

This guide uses the **beta** names, because the beta is what ships today. For GA, drop `_beta` and use `xmgo` for `xmgb`.

| | Beta | GA |
|---|---|---|
| Plug-in ID | `ip.em.xmgb` | `ip.em.xmgo` |
| Plug-in name (Plug-ins page) | MongoDB (Beta) | MongoDB |
| Version line | `24.1.9.<n>.0` (Enterprise Manager 24ai), `13.5.9.<n>.0` (Enterprise Manager 13.5) | `24.1.<n>.<lab>.0` (Enterprise Manager 24ai), `13.5.<n>.<lab>.0` (Enterprise Manager 13.5) |
| OPAR file | `24.1.9.<n>.0_ip.em.xmgb_2000_0.opar` (24ai), `13.5.9.<n>.0_ip.em.xmgb_2000_0.opar` (13.5) | `24.1.<n>.<lab>.0_ip.em.xmgo_2000_0.opar`, `13.5.<n>.<lab>.0_ip.em.xmgo_2000_0.opar` |
| Target types | `ip_mongodb_database_beta`, `ip_mongodb_replica_set_beta`, `ip_mongodb_config_server_rs_beta`, `ip_mongodb_sharded_cluster_beta` | the same without `_beta` |
| Console type names | MongoDB Database (Beta), MongoDB Replica Set (Beta), MongoDB Config Server Replica Set (Beta), MongoDB Sharded Cluster (Beta) | the same without "(Beta)" |
| Target properties | `<type>_<property>`, for example `ip_mongodb_database_beta_host` | for example `ip_mongodb_database_host` |
| Compliance standards | `xmgb_security_standard`, `xmgb_administration_standard`, `xmgb_replication_ha_standard` | `xmgo_…` |
| Explain job type | `xmgb_explain` | `xmgo_explain` |

Credential set and credential type names (`MongoDBCredsMonitoring`, `MongoDBCreds` and so on) are the same in both.

## Documentation

### Start here

- **MongoDB Plug-in** (this page): what the beta is, the names this guide uses, and where every topic lives.
- [Open Beta notice](beta-pre-release.md): the terms of use, what the beta covers and its known limitations, support, licensing during the beta, and what the plug-in does with your data.
- [What's new](whats-new.md): what an operator needs to know before and after an upgrade.
- [Getting started](getting-started.md): the shortest path from the release to a collecting target.

### Set up

- [Prerequisites](prerequisites.md): what you need, the monitoring roles and user, the role script, and the least-privilege validation.
- [Install and upgrade](install-and-upgrade.md): the beta kit, verifying the download, import and deploy, moving to a later drop, Enterprise Manager 13.5, uninstall, and carrying your thresholds to GA.
- [Targets and properties](targets-and-properties.md): the credentials, TLS, x.509 and Kerberos, the licence key, and adding each target type.

### Reference

- [Alerts and templates](alerts-and-templates.md): the Production monitoring templates.
- [Compliance standards](compliance-standards.md): the three standards, and how to associate them with targets.
- [Troubleshooting](troubleshooting.md): symptoms, causes and fixes.
- [Changelog](changelog.md): each drop of the beta, most recent first.

## Support

If you need assistance with the MongoDB Plug-in for Oracle Enterprise Manager during the beta:

- **Email:** [helpdesk@integrationplumbers.io](mailto:helpdesk@integrationplumbers.io)
- **Customer portal:** [https://integrationplumbers.zohodesk.com/portal/en/home](https://integrationplumbers.zohodesk.com/portal/en/home)

Support during the beta is best effort, during business days, with no service level: see [Open Beta notice, section 6](beta-pre-release.md#6-feedback-and-support-during-the-beta) for what to include.
