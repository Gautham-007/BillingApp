from django.urls import path
from . import views
# from django.contrib.auth.views import LogoutView


# urlpatterns = [
#     path('account/', views.account_view, name='account'),
#     path('logout/', LogoutView.as_view(next_page='account'), name='logout'),
#     path('', views.invoice_list, name='invoice_list'),
#     path('create/', views.create_invoice, name='create_invoice'),
#     path('invoice/<int:invoice_id>/', views.invoice_detail, name='invoice_detail'),
#     path('invoice/<int:invoice_id>/edit/', views.edit_invoice, name='edit_invoice'),
# ]

urlpatterns = [
    path('account/', views.account_view, name='account'),
    # Changed this line to use our custom view
    path('logout/', views.logout_view, name='logout'),
    path('', views.invoice_list, name='invoice_list'),
    path('create/', views.create_invoice, name='create_invoice'),
    path('invoice/<int:invoice_id>/', views.invoice_detail, name='invoice_detail'),
    path('invoice/<int:invoice_id>/edit/', views.edit_invoice, name='edit_invoice'),
]