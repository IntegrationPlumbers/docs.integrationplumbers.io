// Copyright (c) 2026, Integration Plumbers. All rights reserved.
//
// The MongoDB plug-in's monitoring roles and monitoring user: the customer edition shipped in the
// kit (docs/install-guide.md, section 3). The lab's own script is lab/create-roles.js; this one
// differs on purpose:
//   - it asks for the monitoring password with mongosh's passwordPrompt(), so the password is
//     never in a command line, the environment or your shell history;
//   - it creates no test users;
//   - it creates the minimal roles of docs/spec.md section 6.1, the form the least-privilege
//     validation (docs/security/least-privilege-validation.md) runs every command against;
//   - it never revokes a role. It names any role the monitoring user holds that the plug-in does
//     not need, and leaves the decision to you.
//
// Run it once against the primary of each deployment (and, on a sharded cluster, through a mongos,
// on the primary of every shard and on the primary of the config server replica set), as a user
// with userAdminAnyDatabase. mongosh asks for that user's password itself when --password is
// left out:
//
//   mongosh "mongodb://<primary host>:<port>/admin" --username <user administrator> \
//     --authenticationDatabase admin --file create-roles.js
//
// The monitoring user is oem_monitor unless MONITOR_USER names another (a user name is not a
// secret; the plug-in reads the user from the monitoring credential, so any name works):
//
//   MONITOR_USER=<name> mongosh "mongodb://<primary host>:<port>/admin" --username <user administrator> \
//     --authenticationDatabase admin --file create-roles.js
//
//   ipMonitor            everything the beta collects: MongoDB's built-in clusterMonitor, plus
//                        listCollections, listIndexes and planCacheRead on every database
//   ipMonitorExplain     opt-in, for Explain Plan On Demand: MongoDB's built-in readAnyDatabase.
//                        It lets the monitoring user read every document in every user database
//   ipMonitorCompliance  opt-in, for compliance rule 6 and the users snapshot: viewUser, viewRole and
//                        getClusterParameter on the cluster, and viewRole on every database. It reads
//                        user and role definitions, never documents
//
// The monitoring user is granted ipMonitor only. The script creates both opt-in roles and grants
// neither (docs/install-guide.md, section 3.3).
//
// Re-runnable: it writes only what differs. A role is updated only when its privileges or inherited
// roles differ from the definition below. For an existing user, an empty answer to the password
// prompt keeps the current password; another password is set only when it does not match the one
// stored (every SCRAM mechanism the user has).
(function () {
    var admin = db.getSiblingDB('admin');
    var env = (typeof process !== 'undefined' && process.env) || {};
    var user = (env.MONITOR_USER || 'oem_monitor').trim();
    if (!/^[A-Za-z0-9._@-]+$/.test(user)) {
        throw new Error('MONITOR_USER must be a plain user name (letters, digits, . _ @ -), not "' + user + '"');
    }

    var ROLES = {
        ipMonitor: {
            privileges: [
                { resource: { db: '', collection: '' }, actions: ['listCollections', 'listIndexes', 'planCacheRead'] }
            ],
            roles: [{ role: 'clusterMonitor', db: 'admin' }]
        },
        ipMonitorExplain: {
            privileges: [],
            roles: [{ role: 'readAnyDatabase', db: 'admin' }]
        },
        ipMonitorCompliance: {
            privileges: [
                { resource: { cluster: true }, actions: ['viewUser', 'viewRole', 'getClusterParameter'] },
                { resource: { db: '', collection: '' }, actions: ['viewRole'] }
            ],
            roles: []
        }
    };
    // The roles the monitoring user may hold: ipMonitor and the two opt-in roles.
    var NEEDED = ['admin.ipMonitor', 'admin.ipMonitorExplain', 'admin.ipMonitorCompliance'];

    // Order-free text of a role's own privileges and inherited roles. Privileges on the same resource
    // are merged and duplicate actions dropped, as the server stores them.
    function canon(spec) {
        var byRes = {};
        (spec.privileges || []).forEach(function (p) {
            var r = p.resource || {};
            var res = Object.keys(r).sort().map(function (k) { return k + '=' + JSON.stringify(r[k]); }).join(',');
            byRes[res] = byRes[res] || {};
            (p.actions || []).forEach(function (a) { byRes[res][a] = true; });
        });
        var privs = Object.keys(byRes).sort().map(function (res) { return res + ':' + Object.keys(byRes[res]).sort().join(','); });
        var roles = (spec.roles || []).map(function (r) { return r.db + '.' + r.role; })
            .sort().filter(function (r, i, a) { return i === 0 || a[i - 1] !== r; });
        return JSON.stringify([privs, roles]);
    }

    function upsertRole(name, spec) {
        var cur = admin.getRole(name, { showPrivileges: true });
        if (!cur) {
            admin.createRole({ role: name, privileges: spec.privileges, roles: spec.roles });
            print('created role ' + name);
        } else if (canon(cur) !== canon(spec)) {
            admin.updateRole(name, { privileges: spec.privileges, roles: spec.roles });
            print('updated role ' + name + ' to the plug-in\'s definition');
        } else {
            print('role ' + name + ' unchanged');
        }
    }

    // Whether the user's stored SCRAM keys are the ones this password derives (RFC 5802 / 7677). Anything
    // it cannot decide (a non-ASCII password, which the server SASLpreps; no credentials shown; an error)
    // reads as "differs", so the password is set.
    function passwordMatches(u, password) {
        try {
            if (!/^[\x20-\x7e]*$/.test(password)) { return false; }
            var crypto = require('crypto');
            var Buf = require('buffer').Buffer;
            var creds = (u && u.credentials) || {};
            var mechs = [['SCRAM-SHA-256', 'sha256', 32, password],
                         ['SCRAM-SHA-1', 'sha1', 20, crypto.createHash('md5').update(u.user + ':mongo:' + password).digest('hex')]]
                .filter(function (m) { return creds[m[0]]; });
            if (!mechs.length) { return false; }
            return mechs.every(function (m) {
                var c = creds[m[0]];
                var salted = crypto.pbkdf2Sync(m[3], Buf.from(c.salt, 'base64'), c.iterationCount, m[2], m[1]);
                var clientKey = crypto.createHmac(m[1], salted).update('Client Key').digest();
                return crypto.createHash(m[1]).update(clientKey).digest('base64') === c.storedKey;
            });
        } catch (e) {
            return false;
        }
    }

    // Ask before writing anything, so a mistyped confirmation changes nothing.
    var existing = admin.getUser(user, { showCredentials: true });
    print(existing
        ? 'User ' + user + ' exists. Enter a new password for it, or press Enter to keep the current one.'
        : 'Creating the monitoring user ' + user + '. Enter its password.');
    var password = passwordPrompt();
    if (password !== '') {
        print('Enter it again to confirm.');
        var again = passwordPrompt();
        if (again !== password) {
            throw new Error('the two passwords differ: nothing was changed');
        }
    } else if (!existing) {
        throw new Error('a new user needs a password: nothing was changed');
    }

    upsertRole('ipMonitor', ROLES.ipMonitor);
    upsertRole('ipMonitorExplain', ROLES.ipMonitorExplain);
    upsertRole('ipMonitorCompliance', ROLES.ipMonitorCompliance);

    if (!existing) {
        admin.createUser({ user: user, pwd: password, roles: [{ role: 'ipMonitor', db: 'admin' }], mechanisms: ['SCRAM-SHA-256'] });
        print('created user ' + user + ' with ipMonitor');
        return;
    }
    var name = function (r) { return r.db + '.' + r.role; };
    var held = (existing.roles || []).map(name);
    var same = true;
    if (held.indexOf('admin.ipMonitor') < 0) {
        admin.grantRolesToUser(user, [{ role: 'ipMonitor', db: 'admin' }]);
        print('granted ipMonitor to ' + user);
        same = false;
    }
    if (password !== '' && !passwordMatches(existing, password)) {
        admin.updateUser(user, { pwd: password });
        print('updated the ' + user + ' password');
        same = false;
    }
    var optIn = held.filter(function (r) { return r !== 'admin.ipMonitor' && NEEDED.indexOf(r) >= 0; });
    if (optIn.length) {
        print(user + ' holds opt-in ' + optIn.join(', '));
    }
    var extra = held.filter(function (r) { return NEEDED.indexOf(r) < 0; });
    if (extra.length) {
        print('NOTE: ' + user + ' also holds ' + extra.join(', ') + ', which the plug-in does not need. '
            + 'This script never revokes a role; to revoke one: db.getSiblingDB("admin").revokeRolesFromUser("'
            + user + '", [{role: "<role>", db: "<db>"}])');
    }
    if (same) {
        print('user ' + user + ' unchanged');
    }
}());
