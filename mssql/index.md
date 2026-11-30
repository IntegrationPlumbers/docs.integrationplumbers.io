---
title: SQL Server Plug-in
nav_order: 0
---

# Microsoft SQL Server Plug-in

## Integration Plumbers

### Oracle Enterprise Manager Plug-in for Microsoft SQL Server User Guide

*General Availability, Update 1 · `24.1.2.0.0` for Enterprise Manager 24ai · `13.5.2.0.0` for Enterprise Manager 13.5*
*December 2026*

This release ships as two plug-in builds with the same features: one for Enterprise Manager 24ai and one for Enterprise Manager 13.5. Enterprise Manager decides whether it will accept a plug-in from the toolkit it was built with, not from its version number, so the two are not interchangeable — install the build that matches your Enterprise Manager. Everything in this guide applies to both.

<details>
<summary>Legal Notice</summary>

Information in this document is subject to change without notice. Complying with all applicable copyright laws is the responsibility of the user. No part of this document may be reproduced or transmitted in any form without the express written permission of Integration Plumbers.

© 2026 Integration Plumbers. All rights reserved.

Microsoft, SQL Server and Windows are trademarks of the Microsoft group of companies. Oracle and Enterprise Manager are trademarks of Oracle Corporation and/or its affiliates.

</details>

## What this plug-in does

It monitors Microsoft SQL Server from Oracle Enterprise Manager: availability, configuration, performance, queries, deadlocks, indexes, space and AlwaysOn availability groups — with console pages, alert thresholds, compliance rules and jobs that act on what you find.

One plug-in and one target type cover every supported version and both agent platforms. There is no separate build per SQL Server release, and no separate story for Windows.

![The Indexes page, showing index fragmentation and index usage for a monitored instance](images/indexes-page.png)

## Where to start

| If you want to | Go to |
| :--- | :--- |
| Know what this release covers, and where its boundaries are | [What's new](whats-new.md#update-1) |
| Install it and see a target, quickly | [Getting started](getting-started.md) |
| See whether your estate is ready | [Prerequisites](prerequisites.md) |
| Add your first instance | [Targets and properties](targets-and-properties.md) |
| Understand what a page is telling you | [Monitoring pages](monitoring-pages.md) |
| Know what changed | [What's new](whats-new.md) |
| Tune what alerts you | [Alerts and thresholds](alerts-and-thresholds.md) |
| Fix something that is wrong | [Troubleshooting](troubleshooting.md) |

## Supported versions

| Component | Supported |
| :--- | :--- |
| Oracle Enterprise Manager | Cloud Control 13.5, 24ai (24.1) |
| Microsoft SQL Server | 2016, 2017, 2019, 2022, 2025 |
| Management Agent platforms | Linux x86-64, Windows x86-64 |
| SQL Server host platforms | Windows and Linux, monitored remotely or locally |

SQL Server 2016 and 2017 collect every metric family, with two families returning less detail than on 2019 and later. [Prerequisites](prerequisites.md) has the specifics.

## Release status

This is GA Update 1, builds `24.1.2.0.0` and `13.5.2.0.0`, the first update to the generally available plug-in. It upgrades in place from `24.1.1.0.0` / `13.5.1.0.0` with targets, credentials, history and tuned thresholds kept; see [Upgrading](install-and-upgrade.md#upgrading). It covers the target type, its 79 metric groups and 15 console pages, the 21 shipped thresholds, the 14 compliance rules, the 11 job types and the connection options, every one of them deployed and exercised against live SQL Server instances before shipping. Everything we know to be incomplete or unproven is in the boundaries list in [What's new](whats-new.md#update-1) rather than left for you to discover.

The Open Beta has ended. Its plug-in (`ip.em.xmsb`) is separate from this one, so moving to the general release is a fresh install, not an upgrade, and beta licence keys stop working on 2026-10-31. See [Moving from the Open Beta](install-and-upgrade.md#from-beta).

Send findings - bugs, metrics that look wrong, thresholds that fire when they should not, unclear documentation - to **helpdesk@integrationplumbers.io**. Every email opens a ticket you can follow in the [customer portal](https://integrationplumbers.zohodesk.com/portal/en/home), or open the ticket there directly. [Troubleshooting](troubleshooting.md#reporting) says what to include.
