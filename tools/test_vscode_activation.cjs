// Test only the initial sidebar registration. No VS Code session or network access.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const out = path.resolve(__dirname, '../agent-governance-typescript/agent-os-vscode/out');

test('activation wires the audit logger without starting obsolete tree refresh loops', async () => {
    const intervals = [];
    const registered = new Error('stop before connecting live providers');
    const audit = {};
    let sidebar;
    class Fake {
        async init() {}
        getAllRoles() { return []; }
    }
    const vscode = {
        EventEmitter: Fake,
        TreeItem: Fake,
        workspace: { getConfiguration: () => ({ get: (_, fallback) => fallback }) },
        window: {
            registerWebviewViewProvider(_id, view) {
                sidebar = view;
                throw registered;
            },
            showErrorMessage(message) {
                assert.match(message, /stop before connecting live providers/);
            },
        },
    };
    const mocks = {
        AuditLogger: class { constructor() { return audit; } },
        GovernanceStore: class { constructor(providers) { this.audit = providers.audit; } },
        SidebarProvider: class { constructor(_uri, _context, store) { this.store = store; } },
    };
    function load(name) {
        if (name === 'vscode') { return vscode; }
        if (name !== 'extension' && !['./views/auditLogView', './views/statsView'].includes(name)) {
            return new Proxy(mocks, { get: (obj, key) => obj[key] ?? Fake });
        }
        const exports = {};
        const file = path.join(out, name + '.js');
        vm.runInNewContext(fs.readFileSync(file, 'utf8'), {
            exports, require: load, console: { log() {}, error() {} },
            setInterval: (_refresh, ms) => intervals.push(ms),
        }, { filename: file });
        return exports;
    }
    try {
        await load('extension').activate({ subscriptions: [] });
    } catch (error) {
        assert.equal(error, registered);
    }
    assert.equal(sidebar?.store?.audit, audit);
    assert.deepEqual(intervals, []);
});
