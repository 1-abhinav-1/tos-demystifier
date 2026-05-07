from django.contrib import admin
from .models import Scan, FlaggedClause

# Register your models here.
admin.site.register(Scan)
admin.site.register(FlaggedClause)