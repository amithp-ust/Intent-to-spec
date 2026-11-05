# Central requirement metrics

Generate metrics from this repository's canonical feature packages:

```powershell
i2s metrics specs --out metrics\requirements.csv
```

The CSV contains one row per requirement/run, including failed runs, and derives timing only
from an actually recorded intent timestamp. Full raw history remains in versioned scorecards.
PR defect and review-round fields remain unimplemented; do not invent their values.

The `i2s-metrics` workflow runs on merged specification changes or manual dispatch and uploads
`i2s-requirement-metrics` as a 90-day Actions artifact. It has read-only repository permissions
and never pushes a commit. For versioned/long-term CSV retention, include regenerated output in
a reviewed PR in this repository. Do not scatter metrics across application or UST repositories.
