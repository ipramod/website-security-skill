"use strict";

const checks = require("../skills/website-security/scripts/regression.js");

function expect(condition, description) {
  if (!condition) throw new Error(description);
}

function expectFailure(results, description) {
  try {
    checks.assertPassed(results);
  } catch {
    return;
  }
  throw new Error(description);
}

async function test() {
  const outcomes = rows => rows.map(row => Number(row.passed)).join("");
  expectFailure([], "An empty run cannot pass.");

  const a = { session: "a", id: 1 };
  const b = { session: "b", id: 2 };
  const idFor = session => session === "a" ? 1 : 2;
  const scoped = await checks.orders(session => [{ id: idFor(session) }], a, b);
  expect(outcomes(scoped) === "111", "Each session should see its own order.");
  checks.assertPassed(scoped);

  const shared = await checks.orders(() => [{ id: a.id }], a, b);
  expect(outcomes(shared) === "101", "A cached response must not cross accounts.");
  expectFailure(shared, "A shared cache entry must fail the access check.");

  for (const list of [
    () => [],
    () => [{ id: 1 }, { id: 2 }],
    session => [{ id: idFor(session), privateField: "test marker" }],
    session => [{ id: idFor(session) }, { id: idFor(session) }],
  ]) {
    const results = await checks.orders(list, a, b);
    expectFailure(results, "Unexpected fields, missing or extra rows must fail.");
    expect(!JSON.stringify(results).includes("test marker"), "Results must not reproduce private fields.");
  }

  let calls = 0;
  try {
    await checks.orders(() => { calls++; return []; }, a, a);
    throw new Error("Accepted duplicate fixtures.");
  } catch (error) {
    expect(error.message.includes("different test sessions") && calls === 0, "Reject identical fixtures before reading.");
  }

  const ids = new Set();
  const queue = [];
  const counts = () => ({ saved: ids.size, queued: queue.length });
  const once = await checks.enquiries(({ requestId }) => {
    if (!ids.has(requestId)) queue.push(requestId);
    ids.add(requestId);
  }, counts);
  expect(outcomes(once) === "1111", "A retry should leave the queue unchanged.");
  checks.assertPassed(once);

  ids.clear();
  queue.length = 0;
  const repeated = await checks.enquiries(({ requestId }) => {
    ids.add(requestId);
    queue.push(requestId);
  }, counts);
  expect(outcomes(repeated) === "1100", "Saving once can still queue two emails.");
  expectFailure(repeated, "A duplicate notification must fail the retry check.");

  let saved = 0;
  const duplicateEmail = await checks.enquiries(async () => { saved = 1; },
    async () => ({ saved, queued: saved }));
  expect(outcomes(duplicateEmail) === "1110", "Two bookings from the same address must be allowed.");

  const offline = new Error("Test store unavailable");
  try {
    await checks.orders(async () => { throw offline; }, a, b);
    throw new Error("The setup failure was swallowed.");
  } catch (error) {
    expect(error === offline, "Preserve errors from the test client.");
  }
  console.log("Order isolation and booking retry checks passed.");
}

test().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
