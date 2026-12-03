---
title: Changelog
nav_order: 13
---

# Changelog

This page lists each drop of the MongoDB plug-in's Open Beta, most recent first. Two identities ship from the same source: the beta line (`ip.em.xmgb`, target types suffixed `_beta`, versions `24.1.9.<n>.0` for Enterprise Manager 24ai and `13.5.9.<n>.0` for Enterprise Manager 13.5) this guide covers, and the general-availability line (`ip.em.xmgo`). Beta → beta upgrades in place; beta → GA is a clean install: see [Beta to GA: carry your thresholds](install-and-upgrade.md#beta-to-ga).

## 24.1.9.4.0 (Enterprise Manager 24ai) / 13.5.9.2.0 (Enterprise Manager 13.5) — Open Beta, 2026-12-02 {#24-1-9-4-0}

The Open Beta drop this guide describes. One drop, two builds with the same content: 24.1.9.4.0 installs on Enterprise Manager 24ai, 13.5.9.2.0 on Enterprise Manager 13.5 (Release Update 22 or later). A 13.5 OMS refuses the 24ai OPAR: install the build for your line. The beta period runs from 2 December 2026 until general availability; beta licence keys expire on 2 March 2027 ([Open Beta notice](beta-pre-release.md)).

- What the beta covers, what it does not, the tested configurations and the known limitations: [Open Beta notice, section 5](beta-pre-release.md#5-what-the-beta-covers-and-known-limitations).
- What an operator needs to know before and after an upgrade: [What's new](whats-new.md#this-drop).
- The release files and how to verify them: [Install and upgrade](install-and-upgrade.md#beta-kit).

**Release files and SHA-256 checksums**

| Enterprise Manager | File | SHA-256 |
| :--- | :--- | :--- |
| 24ai | `24.1.9.4.0_ip.em.xmgb_2000_0.opar` | `90f2f1e187f916628f588367e00f7b5e904d41454d23cca9462108ccebda8cb4` |
| 13.5 | `13.5.9.2.0_ip.em.xmgb_2000_0.opar` | `6680db5ab5fd2ec670f1a004ef007df09f1fccdbcc6e3106b4a0797b34273dbc` |

The same checksums are in the signed `SHA256SUMS` file delivered with the download, beside each file's signature, the build information and `cosign.pub`: verify the signature before you trust either, see [Verify the download](install-and-upgrade.md#verify).
