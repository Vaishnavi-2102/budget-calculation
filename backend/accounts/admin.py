from django.contrib import admin
from .models import Expense, Budget, Profile, CommodityPrice

admin.site.register(Expense)
admin.site.register(Budget)
admin.site.register(Profile)
admin.site.register(CommodityPrice)