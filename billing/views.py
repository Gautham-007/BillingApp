from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, authenticate
from .models import Invoice, JobItem
from django.contrib.auth.models import User
from django.db.models import Q
from django.core.paginator import Paginator
from django.contrib.auth import logout

# --- Authentication View (No Changes) ---

def logout_view(request):
    logout(request)
    return redirect('account') #


def account_view(request):
    login_form = AuthenticationForm(request)
    register_form = UserCreationForm()
    if request.method == 'POST':
        if 'login_submit' in request.POST:
            login_form = AuthenticationForm(request, data=request.POST)
            if login_form.is_valid():
                username = login_form.cleaned_data.get('username')
                password = login_form.cleaned_data.get('password')
                user = authenticate(username=username, password=password)
                if user is not None:
                    login(request, user)
                    return redirect('invoice_list')
        elif 'register_submit' in request.POST:
            register_form = UserCreationForm(request.POST)
            if register_form.is_valid():
                user = register_form.save()
                login(request, user)
                return redirect('invoice_list')
    context = {'login_form': login_form, 'register_form': register_form}
    return render(request, 'billing/account.html', context)

# --- Invoice List View (Corrected to search mobile number) ---
@login_required
def invoice_list(request):
    invoices = Invoice.objects.all().order_by('-id')
    query = request.GET.get('q')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    # --- Updated Search Logic ---
    if query:
        if query.isdigit():
            # If the query is purely a number, search ONLY by Job ID
            invoices = invoices.filter(id=query)
        else:
            # Otherwise, search across the text fields
            search_query = (
                Q(customer_name__icontains=query) |
                Q(mobile_number__icontains=query) |
                Q(staff__username__icontains=query) |
                Q(job_items__item_name__icontains=query)
            )
            # Use distinct() to avoid duplicates if multiple items match
            invoices = invoices.filter(search_query).distinct()

    # --- Date Range Filter Logic ---
    if start_date:
        invoices = invoices.filter(billing_date__gte=start_date)
    if end_date:
        invoices = invoices.filter(billing_date__lte=end_date)

    # --- Pagination Logic ---
    paginator = Paginator(invoices, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'query': query,
        'start_date': start_date,
        'end_date': end_date,
    }
    return render(request, 'billing/invoice_list.html', context)
# --- Create Invoice View (Corrected for JobItem model) ---
@login_required
def create_invoice(request):
    if request.method == 'POST':
        invoice = Invoice.objects.create(
            customer_name=request.POST.get('customer_name'),
            mobile_number=request.POST.get('mobile_number'),
            billing_date=request.POST.get('billing_date'),
            staff=User.objects.get(id=request.POST.get('staff_member'))
        )
        
        main_item_counter = 0
        while True:
            main_item_key = f'main_item_name_{main_item_counter}'
            if main_item_key not in request.POST or not request.POST.get(main_item_key):
                break

            main_product = JobItem.objects.create(
                invoice=invoice,
                brand_name=request.POST.get(f'main_brand_{main_item_counter}'),
                model_number=request.POST.get(f'main_model_{main_item_counter}'),
                item_name=request.POST.get(main_item_key),
                quantity=request.POST.get(f'main_quantity_{main_item_counter}')
            )

            sub_item_names = request.POST.getlist(f'sub_item_name_{main_item_counter}')
            sub_item_quantities = request.POST.getlist(f'sub_item_quantity_{main_item_counter}')

            for i in range(len(sub_item_names)):
                if sub_item_names[i]:
                    JobItem.objects.create(
                        invoice=invoice,
                        item_name=sub_item_names[i],
                        quantity=sub_item_quantities[i],
                        parent_item=main_product
                    )
            main_item_counter += 1
        
        return redirect('invoice_detail', invoice_id=invoice.id)
    
    else:
        all_users = User.objects.all()
        context = {'users': all_users}
        return render(request, 'billing/create_invoice.html', context)

# --- Invoice Detail View (Corrected for JobItem model) ---
@login_required
def invoice_detail(request, invoice_id):
    invoice = Invoice.objects.get(id=invoice_id)
    # Check if any job items for this invoice are marked as spares
    has_spares = invoice.job_items.filter(is_spare=True).exists()
    
    context = {
        'invoice': invoice,
        'has_spares': has_spares, # Pass this True/False value to the template
    }
    return render(request, 'billing/invoice_detail.html', context)

# --- Edit Invoice View (Corrected for JobItem model) ---
@login_required
def edit_invoice(request, invoice_id):
    invoice = Invoice.objects.get(id=invoice_id)
    if request.method == 'POST':
        part_names = request.POST.getlist('part_name')
        quantities = request.POST.getlist('quantity')

        for i in range(len(part_names)):
            if part_names[i]:
                JobItem.objects.create(
                    invoice=invoice,
                    item_name=part_names[i],
                    quantity=quantities[i],
                    is_spare=True # Mark this item as a spare part
                )
        return redirect('invoice_detail', invoice_id=invoice.id)

    context = {'invoice': invoice}
    return render(request, 'billing/edit_invoice.html', context)