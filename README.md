# The Human Checksum — Mini Project

A small Streamlit research prototype for collecting independent human classifications and exploring agreement.

## Features
- Anonymous participant IDs
- Eight text-based classification tasks
- Confidence rating (1–5)
- Approximate response-time recording
- SQLite storage (created automatically)
- Per-item majority agreement
- Reference-label accuracy and confusion matrix
- Interactive charts and CSV export

## Requirements
- Python 3.9 or newer
- Visual Studio Code
- Internet access for the initial package installation

## Run in VS Code (Windows)

1. Extract `Human_Checksum_Mini_Project.zip`.
2. Open the extracted `Human_Checksum_Mini_Project` folder in VS Code.
3. Open **Terminal → New Terminal**.
4. Create a virtual environment:

   ```powershell
   py -m venv .venv
   ```

5. Activate it:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, run this once in the current terminal:
   `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

6. Install packages:

   ```powershell
   python -m pip install -r requirements.txt
   ```

7. Start the application:

   ```powershell
   python -m streamlit run app.py
   ```

8. Open the local address printed in the terminal (normally http://localhost:8501).

## How to demonstrate
1. Open **Participant Classification**.
2. Enter a participant ID such as `P01`.
3. Classify all eight items.
4. Repeat with different IDs such as `P02` and `P03`.
5. Open **Research Dashboard** to view the charts and export CSV data.

Each participant ID can submit only one response per item. Reuse the same ID to continue unfinished tasks.

## Database
The SQLite database `human_checksum.db` is created in the project folder automatically on first run. Keep it to preserve collected responses. To reset the project data, stop Streamlit and delete this database file; it will be recreated next time.

## Research and privacy notes
- Use anonymous IDs; do not collect names, phone numbers, or sensitive details.
- Obtain informed consent and faculty approval before collecting real volunteer data.
- Participants should classify independently and should not see other participants' answers.
- The dashboard's sample-free initial state contains no fabricated volunteer responses.
- The reference-label accuracy is only as reliable as the predefined reference labels.

## Scope and limitations
This is a mini-project starter, not a complete research-grade platform. It calculates descriptive per-item agreement and a reference-label confusion matrix. It does not currently calculate Cohen's Kappa, Fleiss' Kappa, Krippendorff's Alpha, or compare initial and improved annotation guidelines. The response-time measurement is approximate.
