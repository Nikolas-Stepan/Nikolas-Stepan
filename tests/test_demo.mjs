import test from 'node:test';
import assert from 'node:assert/strict';
import { runLab, runScoreboard } from '../scripts/plumbcheck-demo.mjs';

test('real pinned engine enforces each canned policy', async () => {
  for (const id of ['allowed-lookup', 'forbidden-delete', 'approval-required', 'unlisted-tool']) {
    const result = await runLab(id);
    assert.equal(result.actual, result.expected);
    assert.equal(result.liveToolCalls, 0);
  }
});
test('unknown visitor input never becomes executable code', async () => {
  await assert.rejects(runLab('$(curl attacker.test)'), /Unknown canned demo/);
});
test('all eight real fixture checks pass', async () => {
  const result = await runScoreboard();
  assert.equal(result.results.length, 8);
  assert.equal(result.passed, true);
  assert.equal(result.liveToolCalls, 0);
});
