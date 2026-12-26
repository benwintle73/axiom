import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import { make } from '../tools/unreal/small_hlsl.mjs';
test('rats and pigeons run the same in Unreal: look/small.json is made from src/level/small.js as it stands', () => assert.equal(fs.readFileSync(new URL('../tools/unreal/look/small.json', import.meta.url), 'utf8'), make()));
