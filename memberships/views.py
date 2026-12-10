
from django.shortcuts import render, redirect
from .models import Membership
from members.models import Member
from datetime import date
from decimal import Decimal

def membership_list(request):

    memberships = Membership.objects.all().order_by('-id')

    return render(request, 'membership_list.html', {
        'memberships': memberships
    })


def add_membership(request):

    members = Member.objects.all()

    if request.method == 'POST':

        member_id = request.POST.get('member')
        plan = request.POST.get('plan')
        amount = request.POST.get('amount')
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')

        try:
            if member_id and plan and amount and start_date and end_date:

                start = date.fromisoformat(start_date)
                end = date.fromisoformat(end_date)

                if end <= start:
                    return render(request, 'add_membership.html', {
                        'members': members,
                        'error': 'End date must be after start date!'
                    })

                Membership.objects.create(
                    member_id=member_id,
                    plan=plan,
                    amount=Decimal(amount),
                    start_date=start,
                    end_date=end
                )

                return redirect('membership_list')

        except (ValueError, TypeError):
            pass

        return render(request, 'add_membership.html', {
            'members': members,
            'error': 'Please enter valid details!'
        })

    return render(request, 'add_membership.html', {
        'members': members
    })
