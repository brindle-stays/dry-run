# Brindle connectors

32 small programs that talk to the booking systems of our owners, all through the supplier Stayline.
Each one is one file in `connectors/` with one test in `tests/`, and it offers the same six functions.

- Check one connector: `python check.py ruth_keller`. Check all: `python check.py`.
- What will still work after 29 March: `python check.py ruth_keller --switched-off`.
- A connector is moved when its file uses `stayline.new` only, `register.py` says "new" for it, and its check
  passes with `--switched-off`. How to move: `docs/new-interface.md`. A finished example: `connectors/gale_cottages.py`.
- The tests say what our tools promise. They don't change when a connector moves.
- Commit with one line, such as "Move ruth_keller to the new interface".
