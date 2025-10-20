from django.contrib import admin
from .models import Invoice, JobItem

# Register your current models here.
admin.site.register(Invoice)
admin.site.register(JobItem)