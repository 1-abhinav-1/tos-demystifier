from django import forms
from .models import Scan

class ScanForm(forms.ModelForm):
    source_url = forms.URLField(required=False, widget=forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://example.com/terms'}))
    raw_text = forms.CharField(required=False, widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 8, 'placeholder': 'Paste Terms of Service here...'}))
    
    class Meta:
        model = Scan
        fields = ['source_type', 'source_url', 'raw_text', 'uploaded_file']
        widgets = {
            'source_type': forms.HiddenInput(),
            'uploaded_file': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        source_type = cleaned_data.get('source_type')
        source_url = cleaned_data.get('source_url')
        raw_text = cleaned_data.get('raw_text')
        uploaded_file = cleaned_data.get('uploaded_file')

        if source_type == Scan.SourceType.URL and not source_url:
            self.add_error('source_url', 'Please provide a valid URL.')
        elif source_type == Scan.SourceType.TEXT and not raw_text:
            self.add_error('raw_text', 'Please provide the raw text.')
        elif source_type == Scan.SourceType.PDF and not uploaded_file:
            self.add_error('uploaded_file', 'Please upload a PDF file.')
            
        return cleaned_data
