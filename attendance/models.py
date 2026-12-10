
from django.db import models
from members.models import Member


class Attendance(models.Model):

    member = models.ForeignKey(Member, on_delete=models.CASCADE)

    date = models.DateField()

    status = models.CharField(
        max_length=10,
        choices=[
            ('Present', 'Present'),
            ('Absent', 'Absent'),
        ],
        default='Present'
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['member', 'date'],
                name='unique_member_attendance_per_day'
            )
        ]

    def __str__(self):
        return self.member.name
