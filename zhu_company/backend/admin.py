from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import *

admin.site.register(User)
admin.site.register(Employee)
admin.site.register(Customer)
admin.site.register(InvoiceInfo)
admin.site.register(Order)