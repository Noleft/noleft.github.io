# Updating the benchmark

Run `python3 build.py` here with Python 3.9 or later. The static site needs no server runtime.
Edit report.html.in for interpretation, publication date and methods. Update ../../index.html for each release.

1. Export reviewed CSVs from research_010. Map directory/file.csv to data/directory_file.csv. Keep the current headers and units. Export planned.csv separately from the pending manifests using only its five public columns.
2. Keep one baseline energy per geometry and one ISPIN=1 force row per adsorbate. Use consistent within-composition zeros. Keep paired oxygen IDs aligned across energies, forces and spin9. Preserve IDs 08 and 30 as the reference and sensitivity case. Store additional spin seeds separately to avoid double counting.
3. Rebuild, compare metrics with the analysis exports, review all narrative claims, and check the CSV links. Counts, plots, pair differences, and error summaries regenerate. Text and dates require editorial review.
4. Commit data, template, generated HTML and profile together. Git history retains prior versions. Do not publish raw job folders or model weights.

## 30 December extension

Run `python3 import_results.py /path/to/20261205` to refresh the reviewed spin, HyFF and batch exports, then `python3 build.py`. Keep planned.csv as the original 18-input manifest. The spin28 tables use the lowest observed energy at each geometry. The original nine-site section retains its fixed initialization. progress.py checks the release counts, matched averages, scan energies and validation epochs. Revisit those checks and the manuscript when new batches arrive. Keep validation, repeatedly used test data and new paths separate.
