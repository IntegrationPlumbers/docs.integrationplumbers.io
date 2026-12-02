---
title: Getting started
nav_order: 2
---

# Getting started

Adding a new kind of database to Enterprise Manager usually means an afternoon of reading before the first chart appears. This guide is written so that an Enterprise Manager administrator who has never seen the plug-in can get there in one sitting, with a MongoDB administrator on hand for one step.

**The short version:** import the OPAR, deploy it to the OMS and then to each agent, run one role script on each MongoDB deployment, then add one target per `mongod` plus one per replica set or cluster, each with the monitoring credential and the licence key. Nothing is installed on the MongoDB hosts, and the monitoring account only reads.

Before you start, read the [Open Beta notice](beta-pre-release.md): installing the beta means you accept its terms. Check that you have everything in [What you need](prerequisites.md#what-you-need).

## The steps {#steps}

1. Import the OPAR, then deploy it to the Oracle Management Service (OMS) and to each agent that will monitor MongoDB. See [Install and upgrade](install-and-upgrade.md#import-and-deploy).
2. Create the `ipMonitor` role and the monitoring user on each deployment. See [The monitoring roles and user](prerequisites.md#monitoring-roles).
3. Add the targets, with the monitoring credential and the licence key. See [Credentials](targets-and-properties.md#credentials) and [Add the targets](targets-and-properties.md#add-targets).
4. Optionally import and apply the Production monitoring templates, and associate the compliance standards. See [Alerts and templates](alerts-and-templates.md) and [Compliance standards](compliance-standards.md).
5. Check that each target reads Up, and that each database target's License metric reads `Active`. See [Check the first collection](targets-and-properties.md#first-collection).

## Where to go next {#next}

- [What's new](whats-new.md): what each drop changes, and what to do before or after an upgrade.
- [Beta to GA: carry your thresholds](install-and-upgrade.md#beta-to-ga): the threshold export and import for the move to GA.
- [Troubleshooting](troubleshooting.md): symptoms, causes and fixes.
- [Open Beta notice](beta-pre-release.md): scope, tested configurations, known limitations, support and data handling.

That is the whole path: a plug-in on the OMS and its agents, one read-only role on each MongoDB deployment, and targets that report Up, with each database target's licence reading `Active`. From there, your MongoDB estate sits in the same Enterprise Manager as the rest of your databases, watched by the same people and the same incident rules. If any step here did not match what you saw, tell us ([Open Beta notice, section 6](beta-pre-release.md#6-feedback-and-support-during-the-beta)): this guide improves with every install.
