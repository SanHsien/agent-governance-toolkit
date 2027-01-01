// Copyright (c) Microsoft Corporation.
// Licensed under the MIT License.

import { spawn } from 'node:child_process';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import * as path from 'node:path';
import { downloadAndUnzipVSCode } from '@vscode/test-electron';

async function main() {
    const executable = process.env.VSCODE_TEST_EXECUTABLE_PATH || await downloadAndUnzipVSCode();
    const profile = await mkdtemp(path.join(tmpdir(), 'agent-os-vscode-'));
    const result = path.join(profile, 'passed.txt');
    try {
        // Keep the blank test profile independent of local AI agents and sign-ins.
        const user = path.join(profile, 'data', 'User');
        await mkdir(user, { recursive: true });
        await writeFile(path.join(user, 'settings.json'), JSON.stringify({
            'chat.disableAIFeatures': true,
            'agentOS.governance.pythonPath': path.join(profile, 'no-backend', 'python.exe'),
        }));
        // Use the official downloader, but start Code with normal sandbox and trust settings.
        const env: NodeJS.ProcessEnv = { ...process.env, AGENT_OS_TEST_RESULT: result };
        delete env.ELECTRON_RUN_AS_NODE;
        delete env.VSCODE_IPC_HOOK_CLI;
        const args = [
            '--disable-telemetry', '--disable-updates', '--skip-welcome', '--skip-release-notes',
            '--user-data-dir=' + path.join(profile, 'data'),
            '--extensions-dir=' + path.join(profile, 'extensions'),
            '--extensionDevelopmentPath=' + path.resolve(__dirname, '../..'),
            '--extensionTestsPath=' + path.resolve(__dirname, 'suite/index'),
        ];
        await new Promise<void>((resolve, reject) => {
            const child = spawn(executable, args, { env, stdio: 'inherit', windowsHide: true });
            child.once('error', reject);
            child.once('close', code => {
                if (code === 0) {
                    resolve();
                } else {
                    reject(new Error('VS Code test host exited with code ' + code));
                }
            });
        });
        // A launcher may exit successfully without starting the test extension.
        const summary = await readFile(result, 'utf8');
        console.log('VS Code extension tests passed: ' + summary);
    } finally {
        await rm(profile, { recursive: true, force: true, maxRetries: 8, retryDelay: 250 });
    }
}

main().catch(error => {
    console.error('Failed to run tests:', error);
    process.exitCode = 1;
});
