# Python

This directory contains the project's Jupyter notebooks and corresponding Python source exports.

## Structure
- `Notebooks/` — original interactive notebooks, including saved outputs where supplied.
- `Scripts/` — `.py` exports of notebook code, with `# %%` cell markers.

## Version handling
Where alternate/expanded notebook versions exist, both are retained and named to distinguish them. Review the notebook content and phase handoff documentation before treating an alternate as the production version.

The `.ipynb` files remain the authoritative interactive record. Python scripts are source exports: notebook outputs, runtime state and rich display metadata are not included. Colab magics, notebook display calls, shell commands and environment-specific paths may require adaptation before a script can run as a standalone program.

## Reproducibility and security
- Install dependencies from the repository `requirements.txt` and check the required Python version.
- Configure Neon credentials through local environment variables; never commit secrets.
- Review each notebook's input paths and database-write operations before execution.
- Do not assume a notebook has been rerun successfully against the current database merely because saved outputs are present.
