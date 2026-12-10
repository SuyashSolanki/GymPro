
from django.db import models
from memberships.models import Membership

class Payment(models.Model):

    membership = models.ForeignKey(
        Membership,
        on_delete=models.CASCADE
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    payment_date = models.DateField()

    payment_method = models.CharField(max_length=20)

    status = models.CharField(max_length=20)

    def __str__(self):
        return self.membership.member.name + " - " + str(self.amount)
