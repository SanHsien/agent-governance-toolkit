// Copyright (c) Microsoft Corporation.
// Licensed under the MIT License.
/**
 * Test Suite Loader
 *
 * Discovers and runs all Mocha test files in the test directory.
 */

import * as path from 'path';
import { writeFileSync } from 'node:fs';
import Mocha from 'mocha';
import { glob } from 'glob';

export async function run(): Promise<void> {
    // Create the mocha test
    const mocha = new Mocha({
        ui: 'tdd',
        color: true,
        timeout: 60000,
    });

    const testsRoot = path.resolve(__dirname, '..');

    // Find all test files recursively
    const files = await glob('**/*.test.js', { cwd: testsRoot });

    if (files.length === 0) {
        throw new Error('No extension test files found');
    }

    // Add files to the test suite
    files.forEach((f: string) => mocha.addFile(path.resolve(testsRoot, f)));

    const passed = await new Promise<number>((resolve, reject) => {
        try {
            // Run the mocha test
            const runner = mocha.run((failures: number) => {
                if (failures > 0) {
                    reject(new Error(`${failures} tests failed.`));
                } else if (!runner.stats?.passes) {
                    reject(new Error('No extension tests passed'));
                } else {
                    resolve(runner.stats.passes);
                }
            });
        } catch (runErr) {
            console.error(runErr);
            reject(runErr);
        }
    });
    if (process.env.AGENT_OS_TEST_RESULT) {
        writeFileSync(process.env.AGENT_OS_TEST_RESULT, passed + ' passed in ' + files.length + ' test files', { flag: 'wx' });
    }
}
