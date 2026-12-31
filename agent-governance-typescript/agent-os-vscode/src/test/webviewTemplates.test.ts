// Licensed under the MIT License.
import * as assert from 'node:assert/strict';
import { Script } from 'node:vm';
import { buildClientScript } from '../server/browserScripts';
import { MetricsDashboardPanel } from '../webviews/metricsDashboard/MetricsDashboardPanel';
import { OnboardingPanel } from '../webviews/onboarding/OnboardingPanel';
import { PolicyEditorPanel } from '../webviews/policyEditor/PolicyEditorPanel';

suite('Webview template rendering', () => {
    test('browser dashboard generates a complete script', () => {
        const source = buildClientScript(1, 'fixture');
        assert.match(source, /badge-unknown/);
        assert.doesNotThrow(() => new Script(source));
    });

    for (const panel of [MetricsDashboardPanel, OnboardingPanel, PolicyEditorPanel]) {
        test(panel.name + ' renders an intact nonce-bearing script', () => {
            // Exercise the real template without opening a VS Code panel or executing its script.
            const webview = { cspSource: 'https://fixture.invalid' };
            const instance = Object.assign(Object.create(panel.prototype), {
                _panel: { webview },
                _steps: [{ id: 'example', completed: false }],
            });
            const html: string = instance._getHtmlForWebview(webview);
            const script = html.match(/<script nonce="([^"]+)">([\s\S]*?)<\/script>/);
            assert.ok(script, 'missing inline script');
            assert.ok(html.includes("script-src 'nonce-" + script[1] + "'"));
            assert.match(script[2], /data-action/);
            assert.doesNotThrow(() => new Script(script[2]));
        });
    }
});
