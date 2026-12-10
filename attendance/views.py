from django.shortcuts import render, redirect
from .models import Attendance
from members.models import Member
from datetime import date

from django.contrib import messages
from django.db import IntegrityError

from django.db.models import Count, Q
from django.shortcuts import get_object_or_404

from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment




def attendance_list(request):
    today = date.today()

    from_date = request.GET.get('from_date', '')
    to_date = request.GET.get('to_date', '')
    member_id = request.GET.get('member', '')

    attendances = Attendance.objects.all().order_by('-date')

    if from_date:
        attendances = attendances.filter(date__gte=from_date)

    if to_date:
        attendances = attendances.filter(date__lte=to_date)

    if member_id:
        attendances = attendances.filter(member_id=member_id)

    present_count = Attendance.objects.filter(
        date=today, status='Present'
    ).count()

    absent_count = Attendance.objects.filter(
        date=today, status='Absent'
    ).count()

    total_count = Attendance.objects.filter(
        date=today
    ).count()

    context = {
        'attendances': attendances,
        'present_count': present_count,
        'absent_count': absent_count,
        'total_count': total_count,
        'from_date': from_date,
        'to_date': to_date,
        'members': Member.objects.all(),
        'selected_member': member_id,
    }

    return render(request, 'attendance_list.html', context)

def add_attendance(request):
    members = Member.objects.all()

    if request.method == 'POST':
        member_id = request.POST.get('member')
        attendance_date = request.POST.get('date')
        status = request.POST.get('status')

        try:
            Attendance.objects.create(
                member_id=member_id,
                date=attendance_date,
                status=status
            )

            messages.success(request, "Attendance marked successfully!")
            return redirect('attendance_list')

        except IntegrityError:
            messages.error(
                request,
                "Attendance already marked for this member on this date!"
            )

    return render(request, 'add_attendance.html', {
        'members': members,
        'today': date.today()
    })




def attendance_report(request):

    report_data = (
        Attendance.objects
        .values('member_id', 'member__name')
        .annotate(
            total_days=Count('id'),
            present_days=Count(
                'id',
                filter=Q(status='Present')
            )
        )
        .order_by('member__name')
    )

    for member in report_data:
        if member['total_days'] > 0:
            member['percentage'] = round(
                (member['present_days'] / member['total_days']) * 100,
                2
            )
        else:
            member['percentage'] = 0

    return render(
        request,
        'attendance_report.html',
        {'report_data': report_data}
    )




def monthly_attendance_report(request):
    from datetime import date
    from calendar import monthrange

    today = date.today()

    month = int(request.GET.get('month', today.month))
    year = int(request.GET.get('year', today.year))

    if month < 1 or month > 12:
        month = today.month

    if year < 2000 or year > 2100:
        year = today.year

    start_date = date(year, month, 1)
    end_date = date(year, month, monthrange(year, month)[1])

    report_data = (
        Attendance.objects
        .filter(date__range=(start_date, end_date))
        .values('member_id', 'member__name')
        .annotate(
            total_days=Count('id'),
            present_days=Count(
                'id',
                filter=Q(status='Present')
            ),
            absent_days=Count(
                'id',
                filter=Q(status='Absent')
            )
        )
        .order_by('member__name')
    )

    for member in report_data:
        member['percentage'] = round(
            (member['present_days'] / member['total_days']) * 100,
            2
        )

    context = {
        'report_data': report_data,
        'selected_month': month,
        'selected_year': year,
        'month_choices': [
    (1, 'January'),
    (2, 'February'),
    (3, 'March'),
    (4, 'April'),
    (5, 'May'),
    (6, 'June'),
    (7, 'July'),
    (8, 'August'),
    (9, 'September'),
    (10, 'October'),
    (11, 'November'),
    (12, 'December'),
],
    }

    return render(
        request,
        'monthly_attendance_report.html',
        context
    )




def low_attendance(request):

    from django.db.models import Count, Q

    report_data = (
        Attendance.objects
        .values('member_id', 'member__name')
        .annotate(
            total_days=Count('id'),
            present_days=Count(
                'id',
                filter=Q(status='Present')
            )
        )
        .order_by('member__name')
    )

    low_members = []

    for member in report_data:

        percentage = (
            member['present_days'] / member['total_days']
        ) * 100

        if percentage < 75:

            member['percentage'] = round(percentage, 2)
            low_members.append(member)

    return render(
        request,
        'low_attendance.html',
        {'low_members': low_members}
    )


def edit_attendance(request, id):
    attendance = get_object_or_404(Attendance, id=id)
    members = Member.objects.all()

    if request.method == 'POST':
        member_id = request.POST.get('member')
        attendance_date = request.POST.get('date')
        status = request.POST.get('status')

        try:
            attendance.member_id = member_id
            attendance.date = attendance_date
            attendance.status = status
            attendance.save()

            messages.success(request, "Attendance updated successfully!")
            return redirect('attendance_list')

        except IntegrityError:
            messages.error(
                request,
                "Attendance already exists for this member on this date!"
            )

    return render(request, 'edit_attendance.html', {
        'attendance': attendance,
        'members': members
    })


def delete_attendance(request, id):
    if request.method == 'POST':
        attendance = get_object_or_404(Attendance, id=id)
        attendance.delete()
        messages.success(request, "Attendance deleted successfully!")

    return redirect('attendance_list')

def attendance_pdf(request):
    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')

    attendances = Attendance.objects.select_related('member').order_by('-date')

    if from_date:
        attendances = attendances.filter(date__gte=from_date)

    if to_date:
        attendances = attendances.filter(date__lte=to_date)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="attendance_report.pdf"'

    pdf = canvas.Canvas(response, pagesize=A4)

    width, height = A4
    y = height - 50

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, y, "GYMPRO - ATTENDANCE REPORT")

    y -= 35

    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(50, y, "Member Name")
    pdf.drawString(250, y, "Date")
    pdf.drawString(400, y, "Status")

    y -= 20

    pdf.setFont("Helvetica", 10)

    for attendance in attendances:
        if y < 50:
            pdf.showPage()
            y = height - 50
            pdf.setFont("Helvetica-Bold", 10)
            pdf.drawString(50, y, "Member Name")
            pdf.drawString(250, y, "Date")
            pdf.drawString(400, y, "Status")
            y -= 20
            pdf.setFont("Helvetica", 10)

        pdf.drawString(50, y, attendance.member.name[:30])
        pdf.drawString(250, y, str(attendance.date))
        pdf.drawString(400, y, attendance.status)

        y -= 20

    pdf.save()

    return response


def attendance_excel(request):
    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')

    attendances = Attendance.objects.select_related('member').order_by('-date')

    if from_date:
        attendances = attendances.filter(date__gte=from_date)

    if to_date:
        attendances = attendances.filter(date__lte=to_date)

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Attendance Report"

    sheet.merge_cells('A1:C1')
    sheet['A1'] = "GYMPRO - ATTENDANCE REPORT"
    sheet['A1'].font = Font(bold=True, size=16)

    headers = ['Member Name', 'Date', 'Status']

    for col_num, heading in enumerate(headers, 1):
        cell = sheet.cell(row=3, column=col_num)
        cell.value = heading
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(
            start_color="263244",
            end_color="263244",
            fill_type="solid"
        )

    row_num = 4

    for attendance in attendances:
        sheet.cell(row=row_num, column=1, value=attendance.member.name)
        sheet.cell(row=row_num, column=2, value=attendance.date)
        sheet.cell(row=row_num, column=3, value=attendance.status)
        row_num += 1

    sheet.column_dimensions['A'].width = 25
    sheet.column_dimensions['B'].width = 18
    sheet.column_dimensions['C'].width = 18

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="attendance_report.xlsx"'

    workbook.save(response)

    return response