import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import test from 'node:test';

test('guide embeds shell and replacement syntax literally', () => {
  const scratch = mkdtempSync(join(tmpdir(), 'guidance-report-test-'));
  try {
    const literal = "literal $& $` $' $$ $VAR";
    const proposal = {
      repository: 'Fixture', revision: 'HEAD', patterns: [],
      layout: { current: [], proposed: [] },
      testingCi: { status: 'fixture', sharedSetup: literal },
      guidanceChecks: [{ title: literal, status: 'fixture' }],
    };
    const input = join(scratch, 'proposal.json');
    const output = join(scratch, 'report.html');
    writeFileSync(input, JSON.stringify(proposal));
    const script = fileURLToPath(new URL('../scripts/proposal-report.mjs', import.meta.url));
    execFileSync(process.execPath, [script, input, output, resolve('.'), '--offline']);
    const html = readFileSync(output, 'utf8');
    const guide = html.slice(html.indexOf('<aside class="docs-panel"'));
    const escaped = "literal $&amp; $` $&#39; $$ $VAR";
    assert.ok(guide.includes(escaped), 'shell syntax survives HTML rendering');
    assert.ok(!guide.includes('<!-- REPO_TESTING_OVERVIEW -->'), 'testing placeholder is replaced');
    assert.ok(!guide.includes('<!-- GUIDANCE_CHECKS_OVERVIEW -->'), 'checks placeholder is replaced');
  } finally {
    rmSync(scratch, { recursive: true, force: true });
  }
});
