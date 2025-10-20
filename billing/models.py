from django.db import models
from datetime import date
from django.contrib.auth.models import User

class Invoice(models.Model):
    # This is the main job sheet
    customer_name = models.CharField(max_length=100)
    mobile_number = models.CharField(max_length=15, blank=True, null=True)
    billing_date = models.DateField(default=date.today)
    staff = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"Job #{self.id} for {self.customer_name}"

class JobItem(models.Model):
    # This one model stores all items: main products, accessories, and spares
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='job_items')
    brand_name = models.CharField(max_length=100, blank=True, null=True)
    model_number = models.CharField(max_length=100, blank=True, null=True)
    item_name = models.CharField(max_length=255)
    quantity = models.PositiveIntegerField()

    # This is the "magic" field to link accessories to a main product.
    # It links an item to another item within the same table.
    parent_item = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='sub_items')

    # This checkbox marks an item as a "spare part" added after the initial job creation.
    is_spare = models.BooleanField(default=False)

    def __str__(self):
        return self.item_name