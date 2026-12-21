# One enquiry, two taps

> My bakery has a plain HTML website. Customers sometimes tap Submit twice when the connection is slow. How do I keep that from sending two emails?

With [secure-forms](../skills/secure-forms/SKILL.md), start at the form's `action`. Which service receives the enquiry? Does it recognise a retry?

Disabling the button helps with a double tap. It won't help if the server saves the enquiry, the response never reaches the customer's phone and the customer tries again.

## Keep one ID for each enquiry

If the host already offers a form service, check how it handles repeat requests and email retries. If you're writing the endpoint yourself, here's one way to handle both.

1. Give the enquiry a random submission ID. Reuse it when retrying the same request. Give a new booking a new ID.
2. Validate the contact details, catering date, guest count and message length on the server. Limit submissions and outbound emails. Set the bakery's address in server configuration and use the customer's validated email for `Reply-To`.
3. Save the enquiry and queue its notification in one transaction. Enforce uniqueness for that form, request context and submission ID. If the same request arrives again, return the previous acknowledgement without exposing customer details. Reject changed content under the same ID.
4. Give the notification its own ID. If the mail service accepts the message but the worker times out, retry with the same idempotency key when the service supports it. Otherwise confirm the status of the original send before sending again.

## Test the two timeouts separately

Use a fake form endpoint and mail service. No real emails are needed.

| What happens | What to check |
|---|---|
| The server saves the enquiry but the phone loses the response | Retrying saves no second enquiry and queues no second notification. |
| The mail service accepts the email but the worker loses the response | The worker checks the first send or retries with the same provider key. |
| The customer books a second event with the same email address | The new enquiry goes through. |
| A required field is missing | The page identifies the field, preserves valid entries and queues no email. |

Check the form with a keyboard and on a narrow screen. Associate each error with its field and announce changes in submission status to screen readers.

Once the server accepts the request, “We've received your enquiry” is accurate. If the response is lost, say “We couldn't confirm your enquiry. Please try again.” Neither response tells you whether the email reached the bakery's inbox.
