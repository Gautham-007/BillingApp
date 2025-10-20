from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    # This line handles URLs like /billing/create/, /billing/account/, etc.
    path('billing/', include('billing.urls')),
    # ADD THIS LINE: This makes the billing app the default for the root URL
    path('', include('billing.urls')),
]