# Offline tests

Run `PYTHONPATH=src python -m unittest discover -s tests -v` from the repository root.
Synthetic images verify direction, curves, loss/recovery, threshold, crop and input validation; they do not establish real-world detection accuracy.

The existing lane suite does not establish urban behaviour. [Example observations](../docs/example.jsonl) illustrate following, blocked range, stop hold and latched shutdown. See [limitations](../docs/urban.md).
