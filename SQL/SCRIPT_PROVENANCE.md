# SQL script provenance

All nine SQL/psql scripts originate from `Real_Madrid_Phase_4_16/sql/` inside
`Real_Madrid_Master_Datasets_Phase_4_16_2026-11-19.zip`.

The sole content adjustment is to `05_load_core.sql`: its `INSERT INTO core.dim_season`
block is replaced with the definitive `corrected_block` saved by cell 13 of
`Real_Madrid_Phase_4_16_PostgreSQL_Deployment_Colab.ipynb`, and subsequently
executed by cell 14. No other SQL script content was rewritten.
