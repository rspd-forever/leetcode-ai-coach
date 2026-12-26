# Round notes

## a01 local runtime

- Environment: Python 3.15.2 · Darwin arm64
- Input: the same six regression cases from a01, including 10,000 two-letter strings
- Measurement: one warm-up; 11 rounds; sum of function-call times, excluding instance construction and assertions
- Median per full input set: 1.5900 ms
- Samples (ms): 1.5262, 1.5531, 1.5380, 1.5366, 1.5954, 1.5918, 1.6146, 1.6030, 1.5900, 1.5524, 1.5941
- Script: [benchmark.py](attempts/s01-sorted-string-key/a01/benchmark.py)

This is a local measurement for this environment and test set, not a LeetCode runtime percentile.
