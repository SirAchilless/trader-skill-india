# Contributing

Thanks for helping improve Indian equity research tooling.

## Run locally

Clone the repository, keep the full folder structure and run:

```bash
python -B -m unittest discover -s tests -v
```

Python 3.8+ is supported. Runtime helpers use the standard library.

## Propose a change

1. Describe the problem or source-data change in an issue or pull request.
2. Keep changes focused and update the affected skill instructions/examples.
3. Add a regression test for behavior changes. Use synthetic fixtures and mock
   network requests so the suite stays offline.
4. Run the tests and include the result in your pull request.

Preserve Indian-only identity checks, source provenance, INR units, IST dates,
exact-order risk fingerprints and individual approval. Never silently replace
missing source data with guessed values or introduce SEC/EDGAR fallbacks.

## Report a problem

Include the command, Python version, expected result and actual error. For a
source issue, include the public document URL and reporting date. Redact account
IDs and personal information. Do not attach credentials, live portfolio files,
approval logs or private documents. Local `trader/` data is ignored by Git.

## Attribution

Preserve the original MIT license and upstream attribution. Clearly distinguish
verified reported data from illustrations, derived metrics and simulated results.
