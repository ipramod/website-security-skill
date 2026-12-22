/* Pass local handlers backed by test data. Never point these checks at a live service. */
const WebsiteChecks = (() => {
  function result(name, passed, expectation) {
    return { name, passed, expectation };
  }

  // Seed exactly one order per test customer. Map the authenticated session
  // in the adapter and return the original response rows, including all fields.
  async function orders(list, alice, bob) {
    if (!alice || !bob || alice.session == null || bob.session == null ||
        alice.session === bob.session || alice.id == null || bob.id == null || alice.id === bob.id) {
      throw new Error("Use two different test sessions and two different order IDs.");
    }
    const checks = [];
    for (const [name, owner] of [
      ["Alice opens her orders", alice],
      ["Bob opens the same page", bob],
      ["Alice returns after Bob", alice],
    ]) {
      const rows = await list(owner.session);
      const row = Array.isArray(rows) && rows.length === 1 ? rows[0] : null;
      const passed = row != null && row.id === owner.id &&
        Object.keys(row).length === 1 && Object.hasOwn(row, "id");
      checks.push(result(name, passed, "Return only this customer's order ID, with no staff fields."));
    }
    return checks;
  }

  // The first response is deliberately ignored. The browser retries with the
  // same ID, then makes a separate enquiry using the same address.
  async function enquiries(submit, counts) {
    const checks = [];
    async function inspect(name, expected) {
      const { saved, queued } = await counts();
      checks.push(result(name, saved === expected && queued === expected,
        "Saved enquiries and queued notifications should both equal " + expected + "."));
    }
    await inspect("The test inbox starts empty", 0);
    const enquiry = { requestId: "booking-1", email: "customer@example.test" };
    await submit({ ...enquiry });
    await inspect("The first submission arrives", 1);
    await submit({ ...enquiry });
    await inspect("The customer retries after a timeout", 1);
    await submit({ ...enquiry, requestId: "booking-2" });
    await inspect("A second booking arrives from the same address", 2);
    return checks;
  }

  function assertPassed(checks) {
    if (!Array.isArray(checks) || checks.length === 0) throw new Error("No checks ran.");
    const failed = checks.filter(check => check.passed !== true);
    if (failed.length) throw new Error(failed.map(check => check.name).join(", "));
  }

  return Object.freeze({ orders, enquiries, assertPassed });
})();

if (typeof module !== "undefined" && module.exports) module.exports = WebsiteChecks;
