# SplitBill

A group records who paid. The settlement says who pays whom, in rupees.

Amounts are rupee strings with two decimal places, such as `"100.00"`.

An expense is split equally across its participants, in the order they are listed. Divide the bill into whole rupees. Each leftover ₹1 goes to the next earlier name. The payer is owed the full amount, then owes their own share like everyone else.

Example. Asha pays `"100.00"` for Dev, Rhea, and Asha, in that order. Dev pays Asha `34.00`. Rhea pays Asha `33.00`.

`POST /groups` with `name` and `participants` returns `201` and `{id, name, participants}`.

`POST /groups/{id}/expenses` with `payer`, `amount`, `description`, and optional `participants` returns `201`.
Omitting `participants` uses the whole group in the group's order. If supplied, `participants` must be a nonempty list
of distinct group members in the order to split the expense. An explicit `[]` or `null` returns `422`.

`GET /groups/{id}/settlement` returns `{transfers: [{from, to, amount}]}`.

If a stored expense has an invalid amount, the settlement and summary endpoints return `409` with the expense ID in
`detail.expense_id` so the record can be corrected.

A missing group is `404`. A bad amount, an unknown person, or an empty name is `400` or `422`, never `500`.

Names are stored as given, including apostrophes. `O'Brien` is a valid participant.

Paying only for yourself creates no transfer.

Example. An expense that leaves out `participants` is split across every person in the group, in that order.

Example. A payer who is not in the group is rejected with `400` or `422`.

Example. A blank group name, or a blank participant, is rejected with `400` or `422`.
