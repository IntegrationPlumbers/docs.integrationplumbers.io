---
title: Compliance standards
nav_order: 9
---

# Compliance standards

What each rule checks, and what the beta leaves out, is listed in the [Open Beta notice, section 5](beta-pre-release.md#5-what-the-beta-covers-and-known-limitations).

## Associate the compliance standards {#associate}

The plug-in ships three compliance standards. They are **not enabled automatically**: a target has no compliance result until you associate a standard with it.

| Standard | Console name | Target type |
|---|---|---|
| `xmgb_security_standard` | MongoDB Security (Beta) | `ip_mongodb_database_beta` |
| `xmgb_administration_standard` | MongoDB Administration (Beta) | `ip_mongodb_database_beta` |
| `xmgb_replication_ha_standard` | MongoDB Replication and High Availability (Beta) | `ip_mongodb_replica_set_beta` |

```
emcli associate_cs_targets -name=xmgb_security_standard -version=1 -author=INTEGRATION_PLUMBERS -target_list="<target>"
```

Associated together with the target add, both database standards were evaluated 67 seconds after the credentials were set in our lab. Rule 6 needs `ipMonitorCompliance` ([The opt-in roles](prerequisites.md#opt-in-roles)).
