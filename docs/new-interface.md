# Stayline: from the old interface to the new one

The old interface (`stayline/old.py`) is switched off on **29 March 2027**. After that day every call fails.

| What | Old: `old.ask(...)` | New: `new.get(...)`, `new.post(...)` |
|---|---|---|
| A booking | `BOOKING`, `REF` → one line of text | `get("/bookings/BR-4471")` → `guest.name`, `home`, `nights` (every night), `total.dollars`, `cleaning_fee.dollars` |
| Free nights | `FREE`, `HOME`, `MONTH` as MM/YYYY → all nights at once | `get("/homes/<code>/free", month="2027-04", page=1)` → `nights`, **10 on a page**, and `next_page` (empty on the last one) |
| Hold a night | `HOLD`, `HOME`, `DAY`, `MINUTES` → `OK H-1` or `NO` | `post("/homes/<code>/holds", key=..., night=..., seconds=...)` → `held`, `id` |
| Change a price | `PRICE`, `HOME`, `DAY`, `CENTS` | `post("/homes/<code>/prices", key=..., night=..., dollars="180.00")` |
| Report a damage | `DAMAGE`, `HOME`, `TEXT`, `URGENT` as Y or N → `OK D-1` | `post("/homes/<code>/damages", key=..., text=..., urgent=True)` → `id` |
| Cleaning | `CLEAN`, `HOME` → `N`, `C` or `K` | `get("/homes/<code>/cleaning")` → `state`: `dirty`, `clean` or `checked` |

- Days are `2027-04-01` instead of `01/04/2027`. Money is text in dollars instead of cents.
- Every `post` needs a `key`. The same key twice changes nothing the second time, so it names what is asked:
  `f"hold {home} {night}"`.
- The codes of the homes stay the same.
