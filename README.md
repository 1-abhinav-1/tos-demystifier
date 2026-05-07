# 🛡️ ToS Demystifier

**ToS Demystifier** is a Django-based web application that automatically analyzes Terms of Service (ToS) agreements and privacy policies. It extracts legal text, identifies high-risk clauses (like hidden data selling, class-action waivers, and perpetual content licenses), and translates them into plain English. 

## ✨ Features
* **Multi-Format Input:** Analyze ToS documents by pasting a URL, uploading a PDF, or dropping in raw text.
* **Instant Risk Scoring:** Automatically calculates a final Risk Score (0-100) and assigns a Letter Grade (A-F) based on the severity of the clauses found.
* **Plain English Translations:** Flags predatory legal jargon and translates it into easy-to-understand warnings.
* **Categorized Risks:** Flags are sorted into categories including Data Collection, Data Sharing, Content Rights, Liability, Termination, and Arbitration.
* **User Authentication:** Built-in registration and login system to save scan history.

## 💻 Tech Stack
* **Backend:** Python, Django
* **Frontend:** HTML5, CSS3, Bootstrap 5
* **Data Extraction:** `requests`, `BeautifulSoup4` (for URL scraping), `pypdf` (for PDF parsing)
* **Database:** SQLite (Development)

## 🚀 How to Run Locally

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/tos-demystifier.git
   cd tos-demystifier
   ```

2. **Set up a virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run Database Migrations**
   ```bash
   cd tos_analyzer
   python manage.py migrate
   ```

5. **Start the Development Server**
   ```bash
   python manage.py runserver
   ```
   The app will be available at `http://127.0.0.1:8000/`.
