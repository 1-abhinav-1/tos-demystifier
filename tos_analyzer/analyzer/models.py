from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Scan(models.Model):
    class SourceType(models.TextChoices):
        URL = 'url', 'URL'
        PDF = 'pdf', 'PDF'
        TEXT = 'text', 'Text'

    class RiskGrade(models.TextChoices):
        A = 'A', 'Very Low Risk'
        B = 'B', 'Low Risk'
        C = 'C', 'Medium Risk'
        D = 'D', 'High Risk'
        E = 'E', 'Critical Risk'

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PROCESSING = 'processing', 'Processing'
        COMPLETED = 'completed', 'Completed'
        FAILED = 'failed', 'Failed'


    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    title = models.CharField(max_length=255)
    source_type = models.CharField(max_length=4, choices=SourceType.choices)
    source_url = models.URLField(null=True, blank=True)
    uploaded_file = models.FileField(upload_to='uploads/', null=True, blank=True)
    raw_text = models.TextField(blank=True)
    summary = models.TextField(blank=True)
    risk_score = models.FloatField(default=0)
    risk_grade = models.CharField(max_length=1, choices=RiskGrade.choices, default=RiskGrade.C)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class FlaggedClause(models.Model):
    class Category(models.TextChoices):
        DATA_COLLECTION = 'data_collection', 'Data Collection'
        DATA_SHARING = 'data_sharing', 'Data Sharing'
        CONTENT_RIGHTS = 'content_rights', 'Content Rights'
        LIABILITY = 'liability', 'Liability'
        TERMINATION = 'termination', 'Termination'
        ARBITRATION = 'arbitration', 'Arbitration'

    class Severity(models.TextChoices):
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'
        CRITICAL = 'critical', 'Critical'

    scan = models.ForeignKey(Scan, on_delete=models.CASCADE, related_name='flagged_clauses')
    original_text = models.TextField()
    plain_text = models.TextField()
    category = models.CharField(max_length=20, choices=Category.choices)
    severity = models.CharField(max_length=10, choices=Severity.choices)

    def __str__(self):
        return f"{self.get_category_display()} - {self.get_severity_display()}"