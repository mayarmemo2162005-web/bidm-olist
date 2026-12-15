# bidm-olist

## Note About Data Files (CSV)

The CSV data files are **not stored in this GitHub repository**. All of them
are available in the shared Google Drive folder:

**Google Drive folder:** [https://drive.google.com/drive/folders/1mqIpmferJpWPBz0wx1_RuAb6AzmJg8o0?usp=drive_link]
          
          "on this Folder all files of 7 stages "

### Why are the CSV files not on GitHub?
- **Size:** the raw Olist files are about 126 MB, and GitHub limits single
  files and slows down large repositories.
- **Public data:** the raw files are the public Olist dataset on Kaggle, so
  there is no need to copy them.
- **Reproducibility:** the clean tables and the EDA files can be created
  again by running the code in this repository.
- **Clean repository:** it keeps only code, documents,outputs, some files and diagrams. The
  `.gitignore` file blocks `*.csv` on purpose.

### Where to put the files after downloading
- Raw files: `olist/` (next to the ETL script)
- Clean tables: `data/`
- EDA files: `04_eda/outputs/`

Each stage folder has its own README with the exact steps to run it.
