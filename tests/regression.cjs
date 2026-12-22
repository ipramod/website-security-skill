"use strict";

const checks = require("../skills/website-security/scripts/regression.js");
const demo = require("../examples/demo/fixtures.js");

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
  const original = await demo(checks, false);
  const corrected = await demo(checks, true);
  const outcomes = rows => rows.map(row => Number(row.passed)).join("");
  expect(outcomes(original.orders) === "101", "Bob should receive the wrong cached row in the original example.");
  expect(outcomes(original.enquiries) === "1100", "A second email should stay in the original queue.");
  expectFailure(original.orders, "The original order test should fail.");
  expectFailure(original.enquiries, "The original retry test should fail.");
  expect(corrected.orders.length === 3 && corrected.enquiries.length === 4, "A demo case was dropped.");
  checks.assertPassed(corrected.orders);
  checks.assertPassed(corrected.enquiries);
  expectFailure([], "An empty run cannot pass.");

  const a = { session: "a", id: 1 };
  const b = { session: "b", id: 2 };
  const idFor = session => session === "a" ? 1 : 2;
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
  console.log("Order isolation, booking retries and demo expectations passed.");
}

test().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
