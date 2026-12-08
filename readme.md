SPPU Revaluation Results Extractor

A Python-based browser automation and HTML parsing pipeline built with Selenium, BeautifulSoup, and pandas to automate batch extraction of SPPU revaluation result records into a structured CSV dataset.

Key Features

Flexible Search Modes: Supports querying results by either Seat Number (Seat No) or Permanent Registration Number (PRN No) from a CSV input file.

Hybrid Semi-Automated Workflow: Allows manual one-time exam selection on the portal before locking the search mode (cboSearchBy) and automating batch lookups.

Multi-Layout DOM Parsing: Handles both direct marksheet views (#grdMarksheet) and intermediate college/result grid views (#grdColleges).

Auto-Redirect Recovery: Detects unexpected portal redirects (ShowSubjectList.aspx) or missing records, logs the status in the terminal, and recovers back to the search form.

Structured CSV Export: Compiles student metadata and subject-wise marksheet outcomes into a standardized master CSV (master_reval_results.csv).

Project Structure

├── 4.py                  # Main Selenium + BeautifulSoup extraction script
├── requirements.txt      # Python dependencies
├── USER_MANUAL.pdf       # Step-by-step visual operating guide
└── .gitignore            # Excludes sensitive student input/output CSV files


Prerequisites & Installation

Python 3.8+ installed on your system.

Google Chrome browser installed (Selenium Manager automatically handles the compatible ChromeDriver).

Install required Python libraries:

pip install -r requirements.txt


Usage

Prepare Input CSV:
Create an input file named extracted_prns.csv in the root folder containing a single column of Seat Numbers or PRNs (with a header row):

PRN
A0001
A0002


(Note: Use dummy identifiers for testing; never commit real student records to version control.)

Run the Script:

python 4.py


Follow Terminal Prompts:

Choose Seat No or PRN No when prompted.

When Chrome opens, manually select your target exam until the search form (frmShowResult.aspx) appears.

Return to the terminal and press Enter to start automated extraction.

Collect Output:
Once all records are processed, the extracted data is saved/appended to master_reval_results.csv with the following schema:
Seat No., PRN, Name, SubCode, SubName, Obt, CHng, Remarks

For detailed screenshots and walkthrough instructions, refer to USER_MANUAL.pdf.

Data Privacy & Disclaimer

This tool is built strictly for educational, personal workflow automation, and data engineering portfolio demonstration purposes.

No real student data, PRNs, or examination records are included in this repository. Ensure all local .csv data files remain listed in .gitignore before pushing updates.