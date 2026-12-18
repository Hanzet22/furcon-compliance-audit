# Contributing

Keep the core deterministic, local-only, and explicit about assumptions. Any new report field must be reflected in the JSON Schema, example, validation tests, renderer where applicable, and migration notes. Do not add implicit network behavior or turn unavailable evidence into an adverse conclusion.

Before submitting changes:

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
python -m build --wheel
furcon-audit validate examples/sample-report.v2.json
```

Test both a valid report and invalid inputs at the affected boundary. Do not make legal claims in examples; fixtures should be synthetic and labeled as such. Keep secrets and real attendee data out of the repository.
