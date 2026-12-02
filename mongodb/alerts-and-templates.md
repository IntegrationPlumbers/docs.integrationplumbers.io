---
title: Alerts and templates
nav_order: 10
---

# Alerts and templates

How many default alerts the beta ships on, and which are left for you to arm, is in the [Open Beta notice, section 5](beta-pre-release.md#5-what-the-beta-covers-and-known-limitations).

## Apply the monitoring templates {#templates}

The Production monitoring templates ship **beside** the plug-in, as downloads ([Prerequisites: downloads](prerequisites.md#downloads)), one per target type. Each holds that type's on-by-default alerts at their shipped values, plus availability. Applying one to a target that still has the shipped defaults changes nothing; the templates put the Production values back where someone changed them, and apply them to many targets in one step.

Copy the four beta files to the OMS host, then:

```
emcli import_template -files="/tmp/ip_mongodb_monitoring_production_database_beta_v1.xml;/tmp/ip_mongodb_monitoring_production_replica_set_beta_v1.xml;/tmp/ip_mongodb_monitoring_production_config_server_rs_beta_v1.xml;/tmp/ip_mongodb_monitoring_production_sharded_cluster_beta_v1.xml"

emcli apply_template -name="IP_MongoDB_Production_Database_Beta_v1" \
                     -targets="<database target>:ip_mongodb_database_beta"
```

and likewise `IP_MongoDB_Production_Replica_Set_Beta_v1`, `IP_MongoDB_Production_Config_Server_RS_Beta_v1` and `IP_MongoDB_Production_Sharded_Cluster_Beta_v1` on their `_beta` types. In the console: **Enterprise → Monitoring → Monitoring Templates → Import**, then select the template and **Apply**.

- **Never pass `-replace_metrics=1`:** it clears every threshold on the metrics the template covers that the template does not name.
- **After each plug-in upgrade,** re-import the templates with `-overwrite` and apply them again: a threshold a template set does not follow a later change to the shipped default.
- **The beta templates have not been imported on an OMS yet;** the GA templates have. Use one identity per OMS.
- **A `SUCCEEDED` apply proves nothing by itself:** `apply_template` runs as a job, and the job can succeed without setting a threshold. Read the thresholds back as SYSMAN (or through `emcli list -sql=…`); on every row, the template's values must equal the target's:

```
select tt.metric_group_name, tt.metric_column_label,
       nvl(trim(tt.key_value), '-') as key_value,
       nvl(trim(tt.warn_threshold), '-') as want_warning,
       nvl(trim(tt.crit_threshold), '-') as want_critical,
       nvl(trim(x.warn_threshold), '-') as have_warning,
       nvl(trim(x.crit_threshold), '-') as have_critical
  from sysman.mgmt$template_thresholds tt
  left join sysman.mgmt$target_thresholds x
         on x.metric_column_guid = tt.metric_column_guid
        and x.entity_name = '<target name>'
        and x.entity_type = tt.target_type
        and nvl(trim(x.key_value), '-') = nvl(trim(tt.key_value), '-')
 where tt.template_name = 'IP_MongoDB_Production_Database_Beta_v1'
   and tt.target_type = 'ip_mongodb_database_beta';
```

EM CLI has no command to delete a template; delete one in the console. Deleting a template does not change the targets it was applied to.
