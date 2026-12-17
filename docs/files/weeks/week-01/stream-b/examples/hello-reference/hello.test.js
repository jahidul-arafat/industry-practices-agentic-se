// Tests for hello.js. Run: node --test hello/hello.test.js

const test = require("node:test");
const assert = require("node:assert");
const { isSupported } = require("./hello.js");

test("old version is rejected", () => {
  assert.strictEqual(isSupported(18), false);
});

test("minimum version is accepted", () => {
  assert.strictEqual(isSupported(20), true);
});

test("newer version is accepted", () => {
  assert.strictEqual(isSupported(26), true);
});
