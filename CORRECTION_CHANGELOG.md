# Corrected repository package — change log

This package was reorganised from the user-supplied repository ZIP. Analytical notebooks, Python source code, SQL scripts, reports, datasets, dashboard definitions and output tables were retained unless specifically noted below.

## Structural corrections
- Removed `.git/` from this distributable ZIP only. This does not delete or rewrite the user's local Git repository history.
- Renamed `Data Governance/` to `Data_Governance/`.
- Renamed `Power BI/` to `PowerBI/`.
- Moved root `Notebooks/` to `Python/Notebooks/`.
- Moved existing Python `.py` files to `Python/Scripts/`.
- Extracted the nested Power BI PBIP archive into `PowerBI/Project/`.
- Excluded Power BI `.pbi/` local settings from the distributable project.
- Extracted the Phase 4.16 CSV master release into `Data/Cleaned/Phase_4_16_2026-11-19/`; historical packages remain in `Data/Processed/`.
- Updated root README links and added folder-level READMEs for Python, Data and PowerBI.
- Replaced the root `.gitignore` with a consolidated version that reflects the corrected structure.

## Preservation
- Original notebooks and Python scripts were moved, not rewritten.
- SQL scripts were not edited.
- Report content was retained; only the Reports index README was refreshed.
- Historical data and validation packages were retained.
- Outputs were retained.
- LICENSE and requirements.txt were retained unchanged.

## Limitations not resolved by packaging
- The live Neon database was not accessed or validated.
- Notebooks and Python scripts were not executed end-to-end.
- PBIP was extracted structurally but not opened/refreshed in Power BI Desktop.
- Third-party raw-data redistribution rights require the repository owner to confirm.
- Git history was excluded from this export and has not been rewritten in the user's local repository.
