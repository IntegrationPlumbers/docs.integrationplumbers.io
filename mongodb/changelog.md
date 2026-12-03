---
title: Changelog
nav_order: 13
---

# Changelog

This page lists each drop of the MongoDB plug-in's Open Beta, most recent first. Two identities ship from the same source: the beta line (`ip.em.xmgb`, target types suffixed `_beta`, versions `24.1.9.<n>.0` for Enterprise Manager 24ai and `13.5.9.<n>.0` for Enterprise Manager 13.5) this guide covers, and the general-availability line (`ip.em.xmgo`). Beta → beta upgrades in place; beta → GA is a clean install: see [Beta to GA: carry your thresholds](install-and-upgrade.md#beta-to-ga).

## 24.1.9.5.0 (Enterprise Manager 24ai) / 13.5.9.3.0 (Enterprise Manager 13.5) — Open Beta, 2026-12-03 {#24-1-9-5-0}

The second Open Beta drop of `ip.em.xmgb`, in both editions, and the one this guide describes: 24.1.9.5.0 installs on Enterprise Manager 24ai, 13.5.9.3.0 on Enterprise Manager 13.5 (Release Update 22 or later). It replaces 24.1.9.4.0 and 13.5.9.2.0 and upgrades them in place: import it and deploy it to the OMS and to every agent, and your targets, their credentials and their history are kept ([Moving to a later drop](install-and-upgrade.md#upgrade)). A 13.5 OMS refuses the 24ai OPAR: install the build for your line. Two fixes; the database type moves to META_VER 3.8, so restart the OMS once after the upgrade.

- **A shard member of an 8.0+ cluster added as a database target no longer raises a collection error every 5 minutes**, and no longer adds 1 to the member's `shardingStatistics.unauthorizedDirectShardOps` with each one. No metadata change for this fix; the first collection after the agent upgrade clears the error. On such a member `unattributed_bytes` is now blank rather than a figure. Two cases remain open: [Open Beta notice, known limitation 14](beta-pre-release.md#known-limitations).
- **Fixed: the Log ring overflow alert no longer raises when no line was lost.** It now raises when a profiler read found the ring wrapped past the read before it, which is when slow-operation lines are really lost. The column keeps its name (`ring_overflow`) and 0/1 meaning, so a threshold you set carries over.
- **The database type moves to META_VER 3.8** (`ip_mongodb_database_beta`); the replica set, config server set and cluster types are unchanged (2.4, 2.4 and 1.6). The self-check gains one column, `log_ring_wrapped`, which reads blank, and `ring_overflow` with it, until you restart the OMS once after the upgrade ([Moving to a later drop, and the OMS restart](install-and-upgrade.md#upgrade)).
- What an operator needs to know before and after this upgrade: [What's new](whats-new.md#this-drop).

**Release files and SHA-256 checksums**

| Enterprise Manager | File | SHA-256 |
| :--- | :--- | :--- |
| 24ai | `24.1.9.5.0_ip.em.xmgb_2000_0.opar` | `a85ebb8b606b01f7dba8442460f2dba4c9f41ac3ad12672fd93ced7f2739e644` |
| 13.5 | `13.5.9.3.0_ip.em.xmgb_2000_0.opar` | `cca5ede9ce0d5f381075137bf496812aca6da63f31ffaa68d9b9fb4fe7d1f3c0` |

The same checksums are in the signed `SHA256SUMS` file delivered with the download, beside each file's signature, the build information and `cosign.pub`: verify the signature before you trust either, see [Verify the download](install-and-upgrade.md#verify).

## 24.1.9.4.0 (Enterprise Manager 24ai) / 13.5.9.2.0 (Enterprise Manager 13.5) — Open Beta, 2026-12-02 {#24-1-9-4-0}

**Superseded:** replaced by 24.1.9.5.0 / 13.5.9.3.0, which upgrades it in place. Do not install it new; install [24.1.9.5.0 / 13.5.9.3.0](#24-1-9-5-0) instead.

The first Open Beta drop. One drop, two builds with the same content: 24.1.9.4.0 installs on Enterprise Manager 24ai, 13.5.9.2.0 on Enterprise Manager 13.5 (Release Update 22 or later). A 13.5 OMS refuses the 24ai OPAR: install the build for your line. The beta period runs from 2 December 2026 until general availability; beta licence keys expire on 2 March 2027 ([Open Beta notice](beta-pre-release.md)).

- What the beta covers, what it does not, the tested configurations and the known limitations: [Open Beta notice, section 5](beta-pre-release.md#5-what-the-beta-covers-and-known-limitations).
- What an operator needs to know before and after an upgrade: [What's new](whats-new.md#drop-24-1-9-4-0).
- The release files and how to verify them: [Install and upgrade](install-and-upgrade.md#beta-kit).

**Release files and SHA-256 checksums**

| Enterprise Manager | File | SHA-256 |
| :--- | :--- | :--- |
| 24ai | `24.1.9.4.0_ip.em.xmgb_2000_0.opar` | `90f2f1e187f916628f588367e00f7b5e904d41454d23cca9462108ccebda8cb4` |
| 13.5 | `13.5.9.2.0_ip.em.xmgb_2000_0.opar` | `6680db5ab5fd2ec670f1a004ef007df09f1fccdbcc6e3106b4a0797b34273dbc` |

The same checksums are in the signed `SHA256SUMS` file delivered with the download, beside each file's signature, the build information and `cosign.pub`: verify the signature before you trust either, see [Verify the download](install-and-upgrade.md#verify).
