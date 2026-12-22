// Deliberately small in-memory examples. There is no server, email or customer data.
async function runDemo(checks, corrected) {
  const alice = { session: "alice", id: "A1" };
  const bob = { session: "bob", id: "B1" };
  const cache = new Map();
  const rows = new Map([[alice.session, alice.id], [bob.session, bob.id]]);

  function list(session) {
    const key = corrected ? session : "orders";
    if (!cache.has(key)) cache.set(key, [{ id: rows.get(session) }]);
    return cache.get(key);
  }

  const saved = new Map();
  const queued = [];
  function submit(enquiry) {
    if (corrected && saved.has(enquiry.requestId)) return;
    saved.set(enquiry.requestId, enquiry);
    queued.push(enquiry.requestId);
  }

  const orders = await checks.orders(list, alice, bob);
  const enquiries = await checks.enquiries(submit, () => ({ saved: saved.size, queued: queued.length }));
  return { orders, enquiries };
}

if (typeof module !== "undefined" && module.exports) module.exports = runDemo;
