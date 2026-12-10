
from django.shortcuts import render, redirect
from .models import Payment
from memberships.models import Membership
from decimal import Decimal
from datetime import date


def payment_list(request):

    payments = Payment.objects.all().order_by('-id')

    return render(request, 'payment_list.html', {
        'payments': payments
    })


def add_payment(request):

    memberships = Membership.objects.all()

    if request.method == 'POST':

        membership_id = request.POST.get('membership')
        amount = request.POST.get('amount')
        payment_date = request.POST.get('payment_date')
        payment_method = request.POST.get('payment_method')
        status = request.POST.get('status')

        try:
            if membership_id and amount and payment_date and payment_method and status:

                Payment.objects.create(
                    membership_id=membership_id,
                    amount=Decimal(amount),
                    payment_date=date.fromisoformat(payment_date),
                    payment_method=payment_method,
                    status=status
                )

                return redirect('payment_list')

        except (ValueError, TypeError):
            pass

        return render(request, 'add_payment.html', {
            'memberships': memberships,
            'error': 'Please enter valid payment details!'
        })

    return render(request, 'add_payment.html', {
        'memberships': memberships
    })
