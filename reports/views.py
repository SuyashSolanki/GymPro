
from django.shortcuts import render
from payments.models import Payment
from datetime import date
from django.db.models import Sum

from django.db.models.functions import TruncMonth

from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

def reports(request):

    total_collection = Payment.objects.filter(
        status='Paid'
    ).aggregate(total=Sum('amount'))['total'] or 0

    pending_amount = Payment.objects.filter(
        status='Pending'
    ).aggregate(total=Sum('amount'))['total'] or 0

    today = date.today()

    current_month_collection = Payment.objects.filter(
        status='Paid',
        payment_date__year=today.year,
        payment_date__month=today.month
    ).aggregate(total=Sum('amount'))['total'] or 0

    # Date filter
    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')

    payments = Payment.objects.all().order_by('-id')

    if from_date:
        payments = payments.filter(payment_date__gte=from_date)

    if to_date:
        payments = payments.filter(payment_date__lte=to_date)

    monthly_data = Payment.objects.filter(
        status='Paid'
    ).annotate(
        month=TruncMonth('payment_date')
    ).values(
        'month'
    ).annotate(
        total=Sum('amount')
    ).order_by('month')

    chart_labels = []
    chart_values = []

    for item in monthly_data:
        chart_labels.append(item['month'].strftime('%b %Y'))
        chart_values.append(float(item['total']))

    context = {
        'total_collection': total_collection,
        'pending_amount': pending_amount,
        'current_month_collection': current_month_collection,
        'payments': payments,
        'from_date': from_date,
        'to_date': to_date,
    }

    return render(request, 'reports.html', context)


def download_report(request):

    payments = Payment.objects.all().order_by('-id')

    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')

    if from_date:
        payments = payments.filter(payment_date__gte=from_date)

    if to_date:
        payments = payments.filter(payment_date__lte=to_date)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="gym_report.pdf"'

    p = canvas.Canvas(response, pagesize=A4)

    p.setFont("Helvetica-Bold", 18)
    p.drawString(180, 800, "GYMPRO PAYMENT REPORT")

    p.setFont("Helvetica-Bold", 10)
    p.drawString(40, 760, "Member")
    p.drawString(220, 760, "Amount")
    p.drawString(320, 760, "Date")
    p.drawString(430, 760, "Status")

    y = 730

    for payment in payments:

        p.setFont("Helvetica", 10)

        p.drawString(40, y, str(payment.membership.member.name))
        p.drawString(220, y, str(payment.amount))
        p.drawString(320, y, str(payment.payment_date))
        p.drawString(430, y, str(payment.status))

        y = y - 25

        if y < 50:
            p.showPage()
            y = 800

    p.save()

    return response
