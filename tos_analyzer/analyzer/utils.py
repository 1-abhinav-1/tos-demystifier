import requests
from bs4 import BeautifulSoup
import pypdf
import re
from .models import Scan, FlaggedClause

RISK_PATTERNS = [
    {
        'pattern': r'(we may share your.*third parties|share personal data|sell your data)',
        'category': FlaggedClause.Category.DATA_SHARING,
        'severity': FlaggedClause.Severity.HIGH,
        'plain_text': 'They can share or sell your data to third parties.'
    },
    {
        'pattern': r'(waive.*right to participate in a class action|class action waiver)',
        'category': FlaggedClause.Category.ARBITRATION,
        'severity': FlaggedClause.Severity.CRITICAL,
        'plain_text': 'You waive your right to join a class action lawsuit.'
    },
    {
        'pattern': r'(binding arbitration|resolve disputes by binding arbitration)',
        'category': FlaggedClause.Category.ARBITRATION,
        'severity': FlaggedClause.Severity.HIGH,
        'plain_text': 'You must resolve disputes through private arbitration, not court.'
    },
    {
        'pattern': r'(we may terminate.*at any time without notice|terminate your account.*sole discretion)',
        'category': FlaggedClause.Category.TERMINATION,
        'severity': FlaggedClause.Severity.HIGH,
        'plain_text': 'They can delete your account at any time without warning.'
    },
    {
        'pattern': r'(you grant us a.*perpetual.*worldwide.*license|irrevocable license to use)',
        'category': FlaggedClause.Category.CONTENT_RIGHTS,
        'severity': FlaggedClause.Severity.CRITICAL,
        'plain_text': 'You give them permanent, worldwide rights to any content you create.'
    },
    {
        'pattern': r'(not responsible for any.*damages|liability is limited to)',
        'category': FlaggedClause.Category.LIABILITY,
        'severity': FlaggedClause.Severity.MEDIUM,
        'plain_text': 'They severely limit their legal and financial responsibility.'
    },
    {
        'pattern': r'(collect.*information about your location|track your location)',
        'category': FlaggedClause.Category.DATA_COLLECTION,
        'severity': FlaggedClause.Severity.MEDIUM,
        'plain_text': 'They actively track and collect your location data.'
    }
]

def extract_text_from_url(url):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.content, 'html.parser')
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.extract()
        text = soup.get_text(separator=' ', strip=True)
        return text
    except Exception as e:
        return f"Error extracting text from URL: {str(e)}"

def extract_text_from_pdf(file_obj):
    try:
        reader = pypdf.PdfReader(file_obj)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + " "
        return text
    except Exception as e:
        return f"Error extracting text from PDF: {str(e)}"

def analyze_tos(scan: Scan):
    scan.status = Scan.Status.PROCESSING
    scan.save()

    # 1. Extract Text
    text = ""
    if scan.source_type == Scan.SourceType.URL:
        text = extract_text_from_url(scan.source_url)
    elif scan.source_type == Scan.SourceType.PDF:
        text = extract_text_from_pdf(scan.uploaded_file)
    elif scan.source_type == Scan.SourceType.TEXT:
        text = scan.raw_text

    scan.raw_text = text
    
    if "Error extracting text" in text or not text.strip():
        scan.status = Scan.Status.FAILED
        scan.summary = "Failed to extract valid text from the source."
        scan.save()
        return

    # 2. Analyze Text
    sentences = re.split(r'(?<=[.!?]) +', text)
    flagged_clauses = []
    
    risk_points = 0
    
    severity_weights = {
        FlaggedClause.Severity.LOW: 1,
        FlaggedClause.Severity.MEDIUM: 3,
        FlaggedClause.Severity.HIGH: 7,
        FlaggedClause.Severity.CRITICAL: 15
    }

    for sentence in sentences:
        s_lower = sentence.lower()
        for rule in RISK_PATTERNS:
            if re.search(rule['pattern'], s_lower):
                clause = FlaggedClause(
                    scan=scan,
                    original_text=sentence.strip(),
                    plain_text=rule['plain_text'],
                    category=rule['category'],
                    severity=rule['severity']
                )
                flagged_clauses.append(clause)
                risk_points += severity_weights[rule['severity']]
                break

    if flagged_clauses:
        FlaggedClause.objects.bulk_create(flagged_clauses)
    
    scan.risk_score = min(risk_points, 100)
    
    if risk_points == 0:
        scan.risk_grade = Scan.RiskGrade.A
        scan.summary = "This Terms of Service looks very clean! We found no major red flags."
    elif risk_points < 10:
        scan.risk_grade = Scan.RiskGrade.B
        scan.summary = "Generally safe, but has a few standard clauses to be aware of."
    elif risk_points < 30:
        scan.risk_grade = Scan.RiskGrade.C
        scan.summary = "Standard corporate terms, but contains several restrictive or data-heavy clauses."
    elif risk_points < 60:
        scan.risk_grade = Scan.RiskGrade.D
        scan.summary = "High risk. Contains multiple aggressive clauses regarding data, liability, or content rights."
    else:
        scan.risk_grade = Scan.RiskGrade.E
        scan.summary = "Critical risk. This agreement is heavily skewed against the user with severe data sharing, arbitration, and content right waivers."

    scan.status = Scan.Status.COMPLETED
    scan.save()
