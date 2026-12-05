## Current availability (04/12/2026)

Seven author datasets succeeded: Zoo, Thyroid, Ecoli, Hayes-Roth, Sobar-72, Segment and Segment19. Pendigits was interrupted before a terminal result; Letter was not reached in the sequential batch. Both are deferred at the user's request; Machine remains blocked. This is an available-results snapshot, not the final complete author review. Missing author scores are not zero and do not establish algorithm failure.

The team tables and analysis.md are retained from their original measured run; historical statements about author timeouts there describe that older snapshot. Use author_comparison.csv and the status above for current author availability.

# Review: evidence and remaining hypotheses

No team algorithm was fitted again. The 36 valid predictions and their fit-time manifest are retained.

## Demonstrated observations

- Original function source is unchanged; only I/O and stage-boundary logging differ.
- Segment 18/19 team predictions match exactly; the removed feature is constant after scaling.
- Sentinel-to-noise changes the evaluation convention, not the clustering execution. Original author labels are retained.
- The controlled metric-only counterfactual leaves ARI/NMI/Homogeneity invariant up to numerical rounding. Therefore sentinel label renaming alone does not explain their paper/team differences.

## Effects measured on unchanged author predictions

| Dataset | Sentinel samples | ACC original | ACC with sentinel as noise | Change |
| --- | --- | --- | --- | --- |
| zoo | 0 | 0.871287 | 0.871287 | 0.000000 |
| thyroid | 11 | 0.683721 | 0.655814 | -0.027907 |
| ecoli | 13 | 0.687500 | 0.684524 | -0.002976 |
| hayes_roth | 4 | 0.106061 | 0.106061 | 0.000000 |
| sobar_72 | 25 | 0.541667 | 0.277778 | -0.263889 |
| segment | 0 | 0.507359 | 0.507359 | 0.000000 |
| segment19 | 0 | 0.507359 | 0.507359 | 0.000000 |

## Not causally established

- Different grouping ties, core traversal, boundary propagation and fallback indexing are observable code differences. Their separate contributions have not been isolated by changing the algorithms.
- The paper does not identify its exact data files, processed Machine labels, initialization and full software environment.
- Min-max defaults in perpy were verified; this does not establish every preprocessing decision used for Table 6.
- No verified 209 x 7 x 8 Machine target was found. Weka/OpenML metadata shows regression or a documented two-class transformation, not eight classes.
- Runtime values from the paper are scale references for timeout selection, not speed ratios measured on the same hardware.

The three-source CSV and review_manifest.json record current availability and provenance.
