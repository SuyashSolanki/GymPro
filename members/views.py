

from django.shortcuts import render, redirect
from django.db import models
from datetime import date

from .models import Member
from memberships.models import Membership
from payments.models import Payment

# Dashboard
def dashboard(request):
    total_members = Member.objects.count()

    today = date.today()

    active_members = Membership.objects.filter(
        start_date__lte=today,
        end_date__gte=today
    ).count()

    pending_payments = Payment.objects.filter(
        status='Pending'
    ).count()

    today_revenue = Payment.objects.filter(
        payment_date=today,
        status='Paid'
    ).aggregate(total=models.Sum('amount'))['total'] or 0

    context = {
        'total_members': total_members,
        'active_members': active_members,
        'pending_payments': pending_payments,
        'today_revenue': today_revenue,
    }

    return render(request, 'dashboard.html', context)

# Add Member
def add_member(request):

    if request.method == 'POST':

        name = request.POST.get('name')
        mobile = request.POST.get('mobile')
        email = request.POST.get('email')
        age = request.POST.get('age')
        gender = request.POST.get('gender')
        address = request.POST.get('address')

        if name and mobile and email and age and gender and address:

            Member.objects.create(
                name=name,
                mobile=mobile,
                email=email,
                age=age,
                gender=gender,
                address=address
            )

            return render(request, 'add_member.html', {
                'success': 'Member saved successfully!'
            })

        else:
            return render(request, 'add_member.html', {
                'error': 'Please fill all fields!'
            })

    return render(request, 'add_member.html')


# Member List

def member_list(request):

    members = Member.objects.all().order_by('-id')

    return render(request, 'member_list.html', {
        'members': members
    })

