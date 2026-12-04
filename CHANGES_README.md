# Root file update notes

This package contains recommended replacements for the root-level documentation/configuration files.

- `README.md`: changed from a duplicate data dictionary into the repository landing page.
- `README_Master_Datasets.md`: reconciled to the CSV row counts in the Phase 4.16 master ZIP.
- `Data-Dictionary.md`: retained as the actual data dictionary, updated to describe the delivered master entities and limitations.
- `Data-Sources.md`: distinguishes sources represented in the final data from sources considered in early planning.
- `.gitignore`: removes duplicate entries and adds common Python environment/editor/Power BI temporary exclusions.
- `requirements.txt`: copied unchanged; no dependency changes are proposed without a full environment test.
- `LICENSE`: copied unchanged; keep your existing MIT licence.

The source files supplied by the user are not modified in place. Extract this package and replace the corresponding root files in the GitHub repository after reviewing the changes.
