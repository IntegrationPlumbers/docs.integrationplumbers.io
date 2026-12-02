#!/usr/bin/env python3
# Copyright (c) 2026, Integration Plumbers. All rights reserved.
"""Carry customer thresholds from the beta (ip.em.xmgb) to GA (ip.em.xmgo).

Beta -> GA is a clean install (docs/decisions.md OQ-18): GA is a different
plug-in with different target types, so nothing a customer set on a `_beta`
target reaches the GA target by itself. This script is the documented
export/import step (BETA-07; docs/release-notes.md, "Beta to GA: carry your
thresholds"; collateral/threshold-carryover/README.md). It reads files and
prints text. It never connects to anything, never runs emcli and never changes
a threshold: the import commands it prints are for an EM administrator to
review and run.

Run it with `python3 -I` (standard library only).

  sql              Print the read-only SELECT that exports the thresholds of the
                   beta targets from the EM repository view
                   SYSMAN.MGMT$TARGET_THRESHOLDS, one marked line per threshold.
                   --sqlplus prints a SQL*Plus script: the SET lines, the SELECT
                   over several lines with a closing ';', and exit. Without it,
                   one line for `emcli list -sql=` (not yet verified on a lab).
                   --target NAME (repeatable) narrows it to those beta targets.

  plan             Read that export and both editions' shipped default
                   collections, keep only the thresholds a user changed, map
                   every name to GA and print the `emcli modify_threshold`
                   commands that would set the same values on the GA targets.
                   Each command sets only the fields the user changed (warning,
                   critical, occurrences); the rest keep GA's own default.
                   Per-key thresholds are listed for setting by hand, never
                   imported. Every line that is not a command starts with '#'.
                   Applies nothing. Verified on an Integration Plumbers lab OMS,
                   2026-12-02 (beta -> GA import).
                   --export FILE          the saved output of `sql` (- for stdin)
                   --beta-collection DIR  the beta's default_collection XML:
                       $OMS_HOME/plugins/ip.em.xmgb.oms.plugin_<ver>/metadata/default_collection
                   --ga-collection DIR    GA's default_collection XML:
                       $OMS_HOME/plugins/ip.em.xmgo.oms.plugin_<ver>/metadata/default_collection
                   --ga-name BETA=GA      the GA target that replaces a beta target
                       (repeatable; a beta target not named keeps its name)
                   --emcli PATH           the emcli to print (default: emcli)
                   --prevent-override     add -prevent_override='1' to every import
                       command (for GA targets in an Administration Group,
                       whose template would otherwise overwrite the import).
                       No command carries -force: emcli's Administration Group
                       error is the sign that this flag is needed, and an
                       incoherent warning/critical pair is refused, not saved.

  conditions-diff  Compare two default collection sets (--beta-collection and
                   --ga-collection): Conditions present in only one, and default
                   values that differ. Names compare with the `_beta` suffix
                   removed from the target type.

Name mapping. The beta rewrite (opar/beta_rewrite.sh) renames the plug-in tag
(xmgo -> xmgb), the four target types (+ `_beta`) and the instance property
names; metric names and column names are not touched. So a beta threshold maps
to GA by removing `_beta` from the target type; the metric and the column keep
their names. Between two different builds (a beta drop and a later GA build) a
Condition can still have moved: `plan` checks every carried threshold against
GA's own Conditions and refuses, with the reason, any it cannot carry.
"""
import argparse
import glob
import math
import os
import sys
import xml.etree.ElementTree as ET

VERSION = '1.1.2'
SUFFIX = '_beta'
# The GA target types (.claude/oem-plugin.json target_types; tests/test_threshold_carryover.py pins
# this list to the manifest). The script ships on its own, so it does not read the manifest.
GA_TYPES = (
    'ip_mongodb_database',
    'ip_mongodb_replica_set',
    'ip_mongodb_config_server_rs',
    'ip_mongodb_sharded_cluster',
)
MARK = 'XMGB_THR'
SEP = '|'
FIELDS = (
    'target_name', 'target_type', 'metric', 'column', 'num_keys', 'key_value',
    'key_part_1', 'key_part_2', 'key_part_3', 'key_part_4', 'key_part_5', 'key_part_6', 'key_part_7',
    'key_operator', 'operator', 'warning', 'critical', 'occurrences', 'prevent_override',
)
# MGMT$TARGET_THRESHOLDS columns, in FIELDS order.
VIEW_COLUMNS = (
    'entity_name', 'entity_type', 'metric_group_name', 'metric_column_name', 'num_keys', 'key_value',
    'key_part_1', 'key_part_2', 'key_part_3', 'key_part_4', 'key_part_5', 'key_part_6', 'key_part_7',
    'key_operator', 'condition_operator', 'warn_threshold', 'crit_threshold', 'num_occurrences',
    'prevent_override',
)
# The default collection's OPERATOR codes and the CONDITION_OPERATOR text the repository view shows
# for them. GT, GE, LT, EQ, NE and CONTAINS were read back on our lab on 2026-11-27
# (test-reports/2026-11-27-beta07-threshold-carryover/); LE and MATCH were not seen there.
OPERATORS = {
    'GT': 'Greater Than',
    'GE': 'Greater Than or Equal To',
    'LT': 'Less Than',
    'LE': 'Less Than or Equal To',
    'EQ': 'Equal To',
    'NE': 'Not Equal',
    'CONTAINS': 'Contains',
    'MATCH': 'Matches',
}
NOT_DEFINED = ('', 'notdefined', 'not defined')
VALUE_FIELDS = ('warning', 'critical', 'occurrences')
# The SET lines a SQL*Plus spool of the export needs (the same as the lab's oms-sql.sh): no page
# breaks or headings, one row per line however long, no trailing blanks, no feedback.
SQLPLUS_SETTINGS = ('set pagesize 0 heading off feedback off verify off echo off '
                    'trimout on trimspool on linesize 32767 long 32767 tab off')


class Refusal(Exception):
    pass


# --------------------------------------------------------------------------- sql

def sql_quote(value):
    return "'" + value.replace("'", "''") + "'"


def esc(expr):
    # trim, then backslash-escape the backslash and the separator, so a regular expression
    # threshold holding '|' survives the round trip.
    return "replace(replace(trim(%s), '\\', '\\\\'), '|', '\\|')" % expr


def export_sql(targets=(), sqlplus=False):
    """One line for `emcli list -sql=`; with sqlplus=True a SQL*Plus script: the SET lines, the SELECT
    one column per line (SQL*Plus caps an input line at 2,499 characters) with a closing ';', and
    exit."""
    parts = []
    for col in VIEW_COLUMNS:
        if col in ('num_keys', 'num_occurrences'):
            parts.append(esc('to_char(%s)' % col))
        else:
            parts.append(esc(col))
    select = (" || '|' ||\n  " if sqlplus else " || '|' || ").join(parts)
    types = ', '.join(sql_quote(t + SUFFIX) for t in GA_TYPES)
    where = 'entity_type in (%s)' % types
    if targets:
        where += ' and entity_name in (%s)' % ', '.join(sql_quote(t) for t in targets)
    nl = '\n' if sqlplus else ' '
    query = ("select '%s|' ||%s%s as threshold_row%sfrom sysman.mgmt$target_thresholds%swhere %s%s"
             "order by entity_name, entity_type, metric_group_name, metric_column_name, key_value%s"
             % (MARK, '\n  ' if sqlplus else ' ', select, nl, nl, where, nl, ';' if sqlplus else ''))
    if not sqlplus:
        return query
    return '\n'.join([
        'rem Beta -> GA threshold export (threshold-carryover.py %s). Read-only: one SELECT.' % VERSION,
        'rem Connect as SYSMAN, or as a user granted SELECT on SYSMAN.MGMT$TARGET_THRESHOLDS, e.g.',
        'rem   sqlplus -s sysman@<repository> @export.sql > beta-thresholds.txt',
        SQLPLUS_SETTINGS,
        query,
        'exit',
    ])


# --------------------------------------------------------------------------- parsing

def split_row(line):
    out, cur, i = [], [], 0
    while i < len(line):
        c = line[i]
        if c == '\\' and i + 1 < len(line):
            cur.append(line[i + 1])
            i += 2
            continue
        if c == SEP:
            out.append(''.join(cur))
            cur = []
        else:
            cur.append(c)
        i += 1
    out.append(''.join(cur))
    return out


def read_export(text):
    """Every line that starts with the marker is a threshold; everything else (sqlplus or emcli
    headers, blank lines) is ignored. A marked line with the wrong field count is refused."""
    rows = []
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line.startswith(MARK + SEP):
            continue
        vals = split_row(line[len(MARK) + 1:])
        if len(vals) != len(FIELDS):
            raise Refusal('export line %d has %d fields, expected %d: %s' % (n, len(vals), len(FIELDS), line))
        row = {k: v.strip() for k, v in zip(FIELDS, vals)}
        row['line'] = n
        rows.append(row)
    return rows


def load_collection(directory, keyed=None):
    """{(target_type, metric, column): {warning, critical, operator, occurrences}} for every keyless
    Condition in the default collection XML under directory (the type comes from TYPE=). A Condition
    with a KeyColumn child applies to one key only; it is not a default for the column, so it is
    left out of the result and, when keyed is a set, its (type, metric, column) is added to it."""
    if not os.path.isdir(directory):
        raise Refusal('not a directory: %s' % directory)
    files = sorted(glob.glob(os.path.join(directory, '*.xml')))
    if not files:
        raise Refusal('no default collection XML in %s' % directory)
    out = {}
    for path in files:
        root = ET.parse(path).getroot()
        if root.tag != 'TargetCollection':
            continue
        ttype = root.get('TYPE', '')
        for item in root.iter('CollectionItem'):
            holders = [(item.get('NAME', ''), item)] + [(m.get('NAME', ''), m) for m in item.findall('MetricColl')]
            for metric, holder in holders:
                for cond in holder.findall('Condition'):
                    ident = (ttype, metric, cond.get('COLUMN_NAME', ''))
                    if cond.find('KeyColumn') is not None:
                        if keyed is not None:
                            keyed.add(ident)
                        continue
                    out[ident] = {
                        'warning': cond.get('WARNING', ''),
                        'critical': cond.get('CRITICAL', ''),
                        'operator': cond.get('OPERATOR', ''),
                        'occurrences': cond.get('OCCURRENCES', '1'),
                    }
    return out


# --------------------------------------------------------------------------- comparison

def norm_value(v):
    v = (v or '').strip()
    if v.lower() in NOT_DEFINED:
        return ''
    try:
        f = float(v)
    except ValueError:
        return v
    if not math.isfinite(f):
        return v
    return repr(int(f)) if f == int(f) else repr(f)


def number(v):
    v = norm_value(v)
    try:
        f = float(v)
    except ValueError:
        return None
    return f if math.isfinite(f) else None


def norm_operator(v):
    v = (v or '').strip()
    v = OPERATORS.get(v.upper(), v)
    return ''.join(c for c in v.lower() if c.isalnum())


def ga_type_of(beta_type):
    if not beta_type.endswith(SUFFIX):
        return None
    stem = beta_type[:-len(SUFFIX)]
    return stem if stem in GA_TYPES else None


def key_parts(row):
    """The key of a per-key threshold, [] for the All-others row. EM stores the All-others row of a
    keyed metric with num_keys set to the metric's key count and every key field blank, so blank
    parts are not a key. Only the first num_keys parts count; when they are all blank but key_value
    is not, key_value is the key."""
    parts = [row['key_part_%d' % i] for i in range(1, 8)]
    try:
        n = int(row['num_keys'] or '0')
    except ValueError:
        n = 0
    if n > 0:
        parts = parts[:n]
    if all(not p for p in parts):
        return [row['key_value']] if row['key_value'] else []
    return parts


def changed_fields(row, default):
    """The value fields of row that differ from default (all three when there is no default)."""
    if default is None:
        return list(VALUE_FIELDS)
    out = []
    for field in VALUE_FIELDS:
        have, want = norm_value(row[field]), norm_value(default[field])
        if field == 'occurrences':
            have, want = have or '1', want or '1'
        if have != want:
            out.append(field)
    return out


def describe_difference(row, default, fmt='%(field)s %(have)s (default %(want)s)'):
    diffs = []
    for field in VALUE_FIELDS:
        have, want = norm_value(row[field]), norm_value(default[field])
        if field == 'occurrences':
            have, want = have or '1', want or '1'
        if have != want:
            diffs.append(fmt % {'field': field, 'have': have or 'Not Defined', 'want': want or 'Not Defined'})
    if norm_operator(row['operator']) != norm_operator(default['operator']):
        diffs.append(fmt % {'field': 'operator', 'have': OPERATORS.get(row['operator'], row['operator']),
                            'want': OPERATORS.get(default['operator'], default['operator'])})
    return diffs


def incoherent(operator, warning, critical):
    """True when EM would call the pair incoherent: for a 'greater' operator the warning must not
    be above the critical, for a 'less' operator not below it. Non-numeric or missing values and
    the other operators are not judged."""
    w, c = number(warning), number(critical)
    if w is None or c is None:
        return False
    op = norm_operator(operator)
    if op in ('greaterthan', 'greaterthanorequalto'):
        return w > c
    if op in ('lessthan', 'lessthanorequalto'):
        return w < c
    return False


def shq(v):
    return "'" + v.replace("'", "'\\''") + "'"


def import_command(emcli, ga_name, ga_type, row, fields, override):
    """Only the fields the user changed are set; an omitted option keeps the GA target's own value
    (emcli help modify_threshold: "To keep the previous value (if any), omit this option")."""
    parts = [shq(emcli), 'modify_threshold',
             '-target_name=' + shq(ga_name),
             '-target_type=' + shq(ga_type),
             '-metric=' + shq(row['metric']),
             '-column=' + shq(row['column'])]
    if 'warning' in fields:
        parts.append('-warning_threshold=' + shq(row['warning'] or ' '))
    if 'critical' in fields:
        parts.append('-critical_threshold=' + shq(row['critical'] or ' '))
    if 'occurrences' in fields:
        parts.append('-occurrences=' + shq(row['occurrences'] or '1'))
    if override:
        parts.append("-prevent_override='1'")
    # No -force. Its documented effects are to save an incoherent warning/critical pair and to get past
    # the Administration Group prevent_override error. The plan warns about the first; the second is
    # the only sign that a GA target is in an Administration Group whose template would overwrite the
    # import later, so emcli is left to stop and say so (re-plan with --prevent-override then).
    return ' '.join(parts)


def values_text(row):
    return 'warning %s, critical %s, occurrences %s' % (row['warning'] or 'Not Defined',
                                                         row['critical'] or 'Not Defined',
                                                         row['occurrences'] or '1')


def plan(rows, beta_defaults, ga_defaults, ga_names, emcli, beta_keyed=frozenset(), ga_keyed=frozenset(),
         prevent_all=False):
    out = []

    def say(text=''):
        # Every line that is not a command is a shell comment, so the plan can be read by sh.
        out.append(('# ' + text) if text else '#')

    carry, blocked, defaults, already, foreign = [], [], [], [], []
    seen = set()
    for row in rows:
        ga_type = ga_type_of(row['target_type'])
        if ga_type is None:
            foreign.append(row)
            continue
        ident = (row['target_type'], row['metric'], row['column'])
        seen.add((row['target_name'],) + ident)
        ga_name = ga_names.get(row['target_name'], row['target_name'])
        override = row['prevent_override'].lower() in ('yes', '1', 'y', 'true')
        keys = key_parts(row)
        key_op = row['key_operator']
        if key_op and norm_operator(key_op) not in ('equals', 'equalto'):
            blocked.append((row, ga_name, ga_type, ['key operator %s' % key_op],
                            'a threshold with key operator %s (%s): set it by hand on the GA target'
                            % (key_op, values_text(row))))
            continue
        if keys:
            key = ';'.join(keys)
            if any(';' in k for k in keys):
                why = ('the key %r holds ";", which -key_columns cannot express (%s): set it by hand '
                       'on the GA target' % (key, values_text(row)))
            else:
                why = ('per-key threshold for key %r (%s): set it by hand on the GA target '
                       '(emcli -key_columns is not lab-proven on EM 24ai)' % (key, values_text(row)))
            blocked.append((row, ga_name, ga_type, ['per-key threshold'], why))
            continue
        default = beta_defaults.get(ident)
        if default is not None:
            diffs = describe_difference(row, default)
            if override:
                diffs.append('prevent_override Yes (default No)')
            if not diffs:
                defaults.append(row)
                continue
        elif ident in beta_keyed:
            diffs = ['the beta ships only per-key Conditions on this column']
        else:
            diffs = ['no Condition for this column in the beta defaults']
        fields = changed_fields(row, default)
        ga_ident = (ga_type, row['metric'], row['column'])
        ga_default = ga_defaults.get(ga_ident)
        if ga_default is None:
            if ga_ident in ga_keyed:
                why = ('GA ships only per-key Conditions on %s/%s, so there is no All-others threshold '
                       'to set (%s): set it by hand' % (row['metric'], row['column'], values_text(row)))
            else:
                why = ('GA ships no Condition on %s/%s, and whether modify_threshold can set a threshold '
                       'on a column without one is not lab-proven: set it by hand if the column still '
                       'exists (%s)' % (row['metric'], row['column'], values_text(row)))
            blocked.append((row, ga_name, ga_type, diffs, why))
            continue
        if norm_operator(ga_default['operator']) != norm_operator(row['operator']):
            blocked.append((row, ga_name, ga_type, diffs,
                            'the operator differs (beta target %s, GA %s): choose the GA values by hand'
                            % (row['operator'], OPERATORS.get(ga_default['operator'], ga_default['operator']))))
            continue
        effective = {f: (row[f] if f in fields else ga_default[f]) for f in ('warning', 'critical')}
        warn = None
        if incoherent(row['operator'], effective['warning'], effective['critical']):
            warn = ('WARNING: after this import %s/%s on %s would hold warning %s and critical %s for '
                    '"%s", which EM calls incoherent; emcli refuses the command as printed. Set both values by hand.'
                    % (row['metric'], row['column'], ga_name, norm_value(effective['warning']),
                       norm_value(effective['critical']), row['operator']))
        entry = (row, ga_name, ga_type, diffs, fields, override, warn)
        # Already there: every field the user changed already holds that value as GA's default.
        if not override and not set(changed_fields(row, ga_default)) & set(fields):
            already.append(entry)
        else:
            carry.append(entry)

    names_used = sorted({(r['target_name'], r['target_type']) for r in rows if ga_type_of(r['target_type'])})
    say('Beta -> GA threshold carry-over plan, threshold-carryover.py %s' % VERSION)
    say('(docs/release-notes.md, "Beta to GA: carry your thresholds"). Read-only: this plan applies nothing.')
    say('Review it, then run the commands under "Import" yourself. Every other line starts with "#".')
    say()
    say('== Name mapping')
    if not names_used:
        say('(no beta target in the export)')
    for name, btype in names_used:
        gname = ga_names.get(name, name)
        say('%s (%s) -> %s (%s)%s' % (name, btype, gname, ga_type_of(btype),
                                      '' if name in ga_names else '   [same name: no --ga-name given]'))
    exported = {n for n, _ in names_used}
    for name in sorted(set(ga_names) - exported):
        say('WARNING: --ga-name %s=%s names a beta target that is not in the export' % (name, ga_names[name]))
    say('metric and column names: unchanged (the beta rewrite renames the tag, the target types and '
        'their property names only)')
    say()
    say('== Counts')
    say('thresholds read: %d' % len(rows))
    say('at the beta default (not carried): %d' % len(defaults))
    say('changed by a user: %d' % (len(carry) + len(blocked) + len(already)))
    say('  to import: %d' % len(carry))
    say('  already the GA default (command printed anyway): %d' % len(already))
    say('  cannot be carried as is: %d' % len(blocked))
    if foreign:
        say('rows for a target type that is not a beta type of this plug-in (ignored): %d' % len(foreign))
    say()
    say('== Changed thresholds')
    if not (carry or blocked or already):
        say('none: every exported threshold is at the beta default.')
    for e in carry + already:
        row, diffs = e[0], e[3]
        say('%s %s/%s: %s' % (row['target_name'], row['metric'], row['column'], '; '.join(diffs)))
    for row, gname, gtype, diffs, why in blocked:
        say('%s %s/%s: %s  [NOT CARRIED: %s]' % (row['target_name'], row['metric'], row['column'],
                                                 '; '.join(diffs), why))
    absent = sorted({(n, t, m, c) for (t, m, c) in beta_defaults for (n, tt) in names_used if tt == t}
                    - seen)
    if absent:
        say()
        say('== Shipped Conditions with no threshold row on the beta target (informational; nothing is printed for them)')
        for n, t, m, c in absent:
            say('%s %s/%s' % (n, m, c))
    say()
    say('== Import (NOT RUN; for the EM administrator to review and run, logged in to emcli as a user')
    say('with Operator rights on the GA targets). No command carries -force.')
    say('Verified on an Integration Plumbers lab OMS, 2026-12-02 (beta -> GA import).')
    if prevent_all:
        say('--prevent-override: every command sets prevent_override, so an Administration Group template does not overwrite it')
    if not (carry or already):
        say('nothing to import')
    for row, gname, gtype, diffs, fields, override, warn in carry:
        if warn:
            say(warn)
        out.append(import_command(emcli, gname, gtype, row, fields, override or prevent_all))
    for row, gname, gtype, diffs, fields, override, warn in already:
        say('already the GA default; idempotent, run it in case a template applied in step 3 changed this column:')
        if warn:
            say(warn)
        out.append(import_command(emcli, gname, gtype, row, fields, override or prevent_all))
    say()
    say('== Check (read-only, after the import)')
    checked = sorted({(e[1], e[2]) for e in carry + already})
    for gname, gtype in checked:
        out.append('%s get_threshold -target_name=%s -target_type=%s' % (shq(emcli), shq(gname), shq(gtype)))
    if not checked:
        say('nothing to check')
    return '\n'.join(out) + '\n'


def conditions_diff(beta, ga):
    out = []
    say = out.append
    beta_m = {}
    for (t, m, c), v in beta.items():
        gt = ga_type_of(t) or t
        beta_m[(gt, m, c)] = v
    only_beta = sorted(set(beta_m) - set(ga))
    only_ga = sorted(set(ga) - set(beta_m))
    both = sorted(set(ga) & set(beta_m))
    changed = []
    for k in both:
        row = dict(beta_m[k])
        d = describe_difference(row, ga[k], '%(field)s beta %(have)s, GA %(want)s')
        if d:
            changed.append((k, d))
    say('# Conditions compared: beta %d, GA %d, in both %d' % (len(beta_m), len(ga), len(both)))
    say('## Only in the beta (a beta threshold here cannot be carried): %d' % len(only_beta))
    for t, m, c in only_beta:
        say('%s %s/%s' % (t, m, c))
    say('## Only in GA (new in GA; no beta threshold to carry): %d' % len(only_ga))
    for t, m, c in only_ga:
        say('%s %s/%s' % (t, m, c))
    say('## In both, default differs: %d' % len(changed))
    for (t, m, c), d in changed:
        say('%s %s/%s: %s' % (t, m, c, '; '.join(d)))
    return '\n'.join(out) + '\n', len(only_beta), len(only_ga), len(changed)


# --------------------------------------------------------------------------- main

def main(argv):
    ap = argparse.ArgumentParser(prog='threshold-carryover.py', description=__doc__.split('\n')[0])
    ap.add_argument('--version', action='version', version='threshold-carryover.py ' + VERSION)
    sub = ap.add_subparsers(dest='cmd')
    s = sub.add_parser('sql')
    s.add_argument('--target', action='append', default=[])
    s.add_argument('--sqlplus', action='store_true')
    p = sub.add_parser('plan')
    p.add_argument('--export', required=True)
    p.add_argument('--beta-collection', required=True)
    p.add_argument('--ga-collection', required=True)
    p.add_argument('--ga-name', action='append', default=[])
    p.add_argument('--emcli', default='emcli')
    p.add_argument('--prevent-override', action='store_true')
    d = sub.add_parser('conditions-diff')
    d.add_argument('--beta-collection', required=True)
    d.add_argument('--ga-collection', required=True)
    args = ap.parse_args(argv)
    try:
        if args.cmd == 'sql':
            sys.stdout.write(export_sql(args.target, args.sqlplus) + '\n')
            return 0
        if args.cmd == 'plan':
            names = {}
            for pair in args.ga_name:
                if '=' not in pair or not pair.split('=', 1)[0] or not pair.split('=', 1)[1]:
                    raise Refusal('--ga-name takes BETA=GA, got %r' % pair)
                b, g = pair.split('=', 1)
                names[b] = g
            if args.export == '-':
                text = sys.stdin.read()
            else:
                with open(args.export, encoding='utf-8') as fh:
                    text = fh.read()
            rows = read_export(text)
            beta_keyed, ga_keyed = set(), set()
            beta = load_collection(args.beta_collection, beta_keyed)
            ga = load_collection(args.ga_collection, ga_keyed)
            sys.stdout.write(plan(rows, beta, ga, names, args.emcli, beta_keyed, ga_keyed, args.prevent_override))
            return 0
        if args.cmd == 'conditions-diff':
            text = conditions_diff(load_collection(args.beta_collection), load_collection(args.ga_collection))[0]
            sys.stdout.write(text)
            return 0
        ap.print_help()
        return 2
    except (Refusal, OSError, ET.ParseError) as e:
        sys.stderr.write('threshold-carryover: ERROR - %s\n' % e)
        return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
