from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import ScanForm
from .models import Scan
from .utils import analyze_tos

def home(request):
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')
            
        form = ScanForm(request.POST, request.FILES)
        if form.is_valid():
            scan = form.save(commit=False)
            scan.user = request.user
            if scan.source_type == Scan.SourceType.URL:
                scan.title = scan.source_url
            elif scan.source_type == Scan.SourceType.PDF:
                scan.title = scan.uploaded_file.name
            else:
                scan.title = "Pasted Text Analysis"
                
            scan.save()
            analyze_tos(scan)
            return redirect('results', pk=scan.pk)
    else:
        form = ScanForm(initial={'source_type': Scan.SourceType.URL})

    return render(request, 'analyzer/home.html', {'form': form})

@login_required
def results(request, pk):
    scan = get_object_or_404(Scan, pk=pk, user=request.user)
    clauses = scan.flagged_clauses.all().order_by('-severity')
    return render(request, 'analyzer/results.html', {'scan': scan, 'clauses': clauses})