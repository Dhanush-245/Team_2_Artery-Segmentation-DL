import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import ts from 'typescript';

const source = fs.readFileSync(new URL('../src/api.ts', import.meta.url), 'utf8');
const compiled = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020 } }).outputText;
const sandbox = { exports: {}, window: undefined, import: undefined };
vm.runInNewContext(compiled.replace(/import\.meta\.env\.DEV/g, 'false'), sandbox);
const { ApiError, sessionIsRejected } = sandbox.exports;

test('only a rejected credential ends the session', () => {
  assert.equal(sessionIsRejected(new ApiError('Invalid token', 401)), true);
  assert.equal(sessionIsRejected(new ApiError('Inactive', 403)), true);
  assert.equal(sessionIsRejected(new ApiError('Network request failed', 0)), false);
  assert.equal(sessionIsRejected(new ApiError('Server error', 503)), false);
  assert.equal(sessionIsRejected(new Error('boom')), false);
});
