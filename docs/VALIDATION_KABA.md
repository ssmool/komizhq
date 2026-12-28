# KABA v0.2 validation — real photograph

A test photograph (1086 x 1448 RGB) was processed with the package CLI.
The submitted 0.1 result had the same resolution.

| Rendering | Configured maximum range | Regions | Local time | RGB MAE per channel |
|---|---:|---:|---:|---:|
| Submitted 0.1 result | unconfirmed | unconfirmed | unconfirmed | 4.26 |
| 0.2 default | 141 | 1344 | 5.02 s | 14.12 |
| 0.2 painting | 163 | 1102 | 5.62 s | 12.82 |
| 0.2 comics | 148 | 1200 | 4.77 s | 16.88 |

MAE = mean(abs(output_RGB - original_RGB)), calculated from decoded arrays
(channel scale 0–255; earlier output WebP, new outputs PNG). It measures
difference, not artistic quality. Times are local observations, not promises.

Visual comparison: flatter color masses, reduced clothing/wall texture,
and stronger silhouette/instrument contours. Oil renders less repetitive
but still synthetic texture. Face, instrument, and flooring lose some fine
details; palette bands may be visible. Artistic approval remains with asytrick.
No private photograph is included in the source distribution.
