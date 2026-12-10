
from django.db import models
from members.models import Member

class Membership(models.Model):

    member = models.ForeignKey(Member, on_delete=models.CASCADE)

    plan = models.CharField(max_length=50)

    amount = models.DecimalField(max_digits=10, decimal_places=2)

    start_date = models.DateField()

    end_date = models.DateField()

    def __str__(self):
        return self.member.name + " - " + self.plan
