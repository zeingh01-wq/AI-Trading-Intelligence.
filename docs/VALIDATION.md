# Chronological validation

The validation helpers preserve observation order and never shuffle time series.

- `chronological_split` creates train, validation, and final test segments.
- `walk_forward_splits` creates rolling train/test windows; every test window occurs strictly after its corresponding training window.
- The final test segment should remain untouched until model and parameter choices are frozen.
- Any feature normalization, threshold selection, or model fitting must be learned from the training segment only and then applied unchanged to the next test segment.
- These helpers split already ordered observations; callers must validate timestamps and remove/handle missing intervals before splitting.

A split is not proof of strategy quality. Results still require realistic costs, baselines, sufficient sample size, and stability analysis.
