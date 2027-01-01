// Copyright (c) Microsoft Corporation.
// Licensed under the MIT License.
import * as assert from 'assert';
import { focusIndex, nextSlot, shouldScan, SCAN_INTERVAL_MS, IDLE_RESUME_MS } from '../../webviews/sidebar/scanController';

suite('ScanController', () => {
    test('manual focus enters at the correct end and moves between sibling regions', () => {
        assert.strictEqual(focusIndex(-1, 1, 3), 0);
        assert.strictEqual(focusIndex(-1, -1, 3), 2);
        assert.strictEqual(focusIndex(0, 1, 3), 1);
        assert.strictEqual(focusIndex(2, -1, 3), 1);
    });

    test('manual focus stops at the edges and tolerates an empty stack', () => {
        assert.strictEqual(focusIndex(0, -1, 3), -1);
        assert.strictEqual(focusIndex(2, 1, 3), -1);
        assert.strictEqual(focusIndex(-1, 1, 0), -1);
        assert.strictEqual(focusIndex(-1, -1, 0), -1);
    });

    test('nextSlot rotates A → B', () => {
        assert.strictEqual(nextSlot('slotA'), 'slotB');
    });

    test('nextSlot rotates B → C', () => {
        assert.strictEqual(nextSlot('slotB'), 'slotC');
    });

    test('nextSlot wraps C → A', () => {
        assert.strictEqual(nextSlot('slotC'), 'slotA');
    });

    test('shouldScan returns true for auto mode without reduced motion', () => {
        assert.strictEqual(shouldScan('auto', false), true);
    });

    test('shouldScan returns false for manual mode', () => {
        assert.strictEqual(shouldScan('manual', false), false);
    });

    test('shouldScan returns false for auto mode with reduced motion', () => {
        assert.strictEqual(shouldScan('auto', true), false);
    });

    test('SCAN_INTERVAL_MS is 4000', () => {
        assert.strictEqual(SCAN_INTERVAL_MS, 4000);
    });

    test('IDLE_RESUME_MS is 2000', () => {
        assert.strictEqual(IDLE_RESUME_MS, 2000);
    });
});
