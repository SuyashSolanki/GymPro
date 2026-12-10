from django.db import models

class Member(models.Model):

    name = models.CharField(max_length=100)
    mobile = models.CharField(max_length=15)
    email = models.EmailField()
    age = models.IntegerField()
    gender = models.CharField(max_length=10)
    address = models.TextField()

    join_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.name
