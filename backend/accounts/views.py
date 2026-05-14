import json 
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .models import Expense, Budget
from collections import defaultdict
from .models import Profile
from .models import CommodityPrice
from django.db.models import Avg


def signup_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect("signup")

        user = User.objects.create_user(username=username, password=password)
        Profile.objects.create(user=user)
        user.save()
        return redirect("login")

    return render(request, "signup.html")


def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect("dashboard")
        else:
            messages.error(request, "Invalid credentials")

    return render(request, "login.html")


def logout_view(request):
    logout(request)
    return redirect("login")


def dashboard(request):

    profile = Profile.objects.filter(user=request.user).first()

    salary = (profile.salary or 0)if profile else 0
    emi = (profile.emi or 0)if profile else 0

    available_income = salary - emi

    if request.method == "POST":

        # Save Profile
        if "salary" in request.POST:

            name = request.POST.get("name")
            workplace = request.POST.get("workplace")
            salary = request.POST.get("salary")
            emi = request.POST.get("emi")

            Profile.objects.update_or_create(
                user=request.user,
                defaults={
                    "name": name,
                    "workplace": workplace,
                    "salary": salary,
                    "emi": emi
                }
            )

        # Set Budget
       

        # Add Expense
        if "commodity" in request.POST:

            commodity = request.POST.get("commodity")
            amount = request.POST.get("amount")
            quantity = request.POST.get("quantity")
            date = request.POST.get("date")

            Expense.objects.create(
                user=request.user,
                category=commodity,
                amount=float(amount),
                quantity=float(quantity) if quantity else 1,
                date=date
            )
            month = date.split("-")[1]
            year = date.split("-")[0]

            return redirect(f"/dashboard/?month={month}&year={year}")


    # Month filter
    month = request.GET.get("month")
    year = request.GET.get("year")

    # Get budget
    budget = Budget.objects.filter(user=request.user).first()
    budget_amount = budget.amount if budget else available_income


    expenses = []

    total_expense = 0
    remaining = budget_amount

    from collections import defaultdict

    monthly_data = defaultdict(float)

    if month and year:

        expenses = Expense.objects.filter(
            user=request.user,
            date__month=month,
            date__year=year
        )

        total_expense = sum(exp.amount for exp in expenses)
        remaining = budget_amount - total_expense

        for exp in expenses:
            m = exp.date.strftime("%Y-%m")
            monthly_data[m] += exp.amount

    context = {
        "expenses": expenses,
        "budget": budget_amount,
        "total_expense": total_expense,
        "remaining": remaining,
        "monthly_data": json.dumps(dict(monthly_data)),
        "salary": salary,
        "emi": emi,
        "available_income": available_income,
        "profile": profile
    }

    return render(request, "dashboard.html", context)
    

def profile_view(request):

    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":

        name = request.POST.get("name")
        workplace = request.POST.get("workplace")
        salary = request.POST.get("salary")
        emi = request.POST.get("emi")
        district = request.POST.get("district")

        profile.name = name
        profile.workplace = workplace
        profile.salary = salary
        profile.emi = emi
        profile.district = district

        profile.save()

    return render(request, "profile.html", {"profile": profile})

from django.db.models import Avg
from .models import Expense, CommodityPrice, Profile

def inflation_view(request):

    profile = Profile.objects.filter(user=request.user).first()
    district = profile.district if profile else None

    inflation_data = []

    if request.method == "POST":

        month = request.POST.get("month")
        year = request.POST.get("year")

        # Convert to integers (important)
        if month:
            month = int(month)
        if year:
            year = int(year)

        expenses = Expense.objects.filter(
            user=request.user,
            date__month=month,
            date__year=year
        )
        print(expenses)

        for exp in expenses:

            commodity = exp.category
            current_total = exp.amount
            quantity = exp.quantity if exp.quantity else 1

            # price per kg/litre entered by user
            current_price = current_total / quantity

            past = CommodityPrice.objects.filter(
                commodity__icontains=commodity,
                district__iexact=district,
                year=2025
            ).aggregate(avg_price=Avg("price"))

            past_price = past["avg_price"]

            if past_price:

                inflation = ((current_price - past_price) / past_price) * 100

                if inflation > 0:
                    inflation_text = f"{round(inflation,2)} %"
                else:
                    inflation_text = "Price Decreased"

                past_price_display = round(past_price,2)

            else:
                inflation_text = "-"
                past_price_display = "-"

            inflation_data.append({
                "commodity": commodity,
                "current": round(current_price,2),
                "past": past_price_display,
                "inflation": inflation_text
            })

    return render(request, "inflation.html", {
        "inflation_data": inflation_data,
        "district": district
    })

def analytics(request):

    expenses = Expense.objects.filter(user=request.user)

    monthly_data = defaultdict(float)

    for exp in expenses:
        month = exp.date.strftime("%b %Y")
        monthly_data[month] += exp.amount

    context = {
        "monthly_data": json.dumps(dict(monthly_data))
    }

    return render(request, "analytics.html", context)

def edit_expense(request, expense_id):

    expense = Expense.objects.get(id=expense_id, user=request.user)

    if request.method == "POST":

        expense.category = request.POST.get("commodity")
        expense.amount = float(request.POST.get("amount"))
        expense.quantity = float(request.POST.get("quantity"))
        expense.date = request.POST.get("date")

        expense.save()

        date = request.POST.get("date")

        year = date.split("-")[0]
        month = date.split("-")[1]

        return redirect(f"/dashboard/?month={month}&year={year}")

    return render(request, "edit_expense.html", {"expense": expense})

def delete_expense(request, expense_id):

    expense = Expense.objects.get(id=expense_id, user=request.user)
    month = expense.date.month
    year = expense.date.year

    expense.delete()

    return redirect(f"/dashboard/?month={month}&year={year}")