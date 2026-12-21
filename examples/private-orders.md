# Keep each customer's orders private in Phoenix

> Add a recent orders page to our Phoenix storefront. The signed-in customer should see their own order numbers and totals. Staff notes are private.

This [secure-api](../skills/secure-api/SKILL.md) example uses Phoenix and Ecto. The query needs to restrict both the rows a customer can read and the fields the page can display.

## Query the signed-in customer's orders

Assume the authentication plug rejects anonymous requests and sets `conn.assigns.current_customer`. Pass that customer to the [Ecto](https://hexdocs.pm/ecto/Ecto.Query.html) query. The sample uses the application's `Repo` and `Order` aliases and returns up to 20 orders.

```elixir
import Ecto.Query

def recent_orders(customer) do
  from(o in Order,
    where: o.customer_id == ^customer.id,
    order_by: [desc: o.inserted_at, desc: o.id],
    limit: 20,
    select: %{number: o.number, total_cents: o.total_cents}
  )
  |> Repo.all()
end
```

The `where` clause limits the rows to one customer. The `select` clause keeps staff notes out of the result even when they belong to one of that customer's orders.

The query doesn't control caching. Configure the controller and any proxy to keep the response out of shared caches.

## Test with two customers

| Fixture | Expected result |
|---|---|
| Alice has order A1 and Bob has order B1 | Alice sees A1 alone. Bob sees B1 alone. |
| Alice has a private staff note on A1 | The returned object contains exactly `number` and `total_cents`. |
| An anonymous visitor opens the page | The existing authentication policy applies. No order data is returned. |
| Alice signs out and Bob signs in on the same browser | No cached A1 response appears for Bob. |
| A later release adds pagination | The count and each page are scoped to the current customer. Cursors follow the public field policy. |

Use the project's fixture helpers and [Phoenix response assertions](https://hexdocs.pm/phoenix/Phoenix.ConnTest.html) to check the full response. Checking for Alice's order alone would still pass if Bob's order appeared next to it.
