# Evaluation

The evaluation suite uses synthetic cases defined in `app/sample_data.py`.

## Metrics

- Classification accuracy.
- Expected risk flag coverage.
- Human review decision accuracy.

Evaluation output is written to `evaluation-results/` as JSON. These results are useful for local regression checks and interview discussion, but they are intentionally lightweight and not a benchmark.

