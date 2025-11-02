from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

class Book(models.Model):
    title = models.CharField(max_length=100, blank=False, null=False)
    author = models.CharField(max_length=100, null=True, blank=True)
    class TypeCovers(models.TextChoices):
        HARD = 'HARD', _('Hard')
        SOFT = 'SOFT', _('Soft')
    cover = models.CharField(max_length=10, choices=TypeCovers.choices, blank=False, null=False)
    inventory = models.PositiveIntegerField(blank=False, null=False)
    daily_fee = models.DecimalField(max_digits=10, decimal_places=2, blank=False, null=False)


class Customer(AbstractUser):
    email = models.EmailField(unique=True)
    def __str__(self):
        return self.email

class Borrowing(models.Model):
    BorrowDate = models.DateField(blank=False, null=False)
    ExpectedReturnDate = models.DateField(blank=False, null=False)
    ActualReturnDate = models.DateField(blank=False, null=False)
    book = models.ForeignKey(
        Book,
        on_delete=models.PROTECT,
        related_name='borrowings'
    )
    user = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name='borrowings'
    )

    def is_returned(self):
        return self.ActualReturnDate is not None

class Payment(models.Model):
    class PaymentStatus(models.TextChoices):
        PENDING = 'PENDING', _('Pending')
        PAID = 'PAID', _('Paid')

    Status = models.CharField(choices=PaymentStatus.choices, blank=False, null=False)
    class TypeStatus(models.TextChoices):
        PAYMENT = 'PAYMENT', _('Payment')
        FINE = 'FINE', _('Fine')
    Type = models.CharField(choices=TypeStatus.choices, blank=False, null=False)
    Borrowing = models.ForeignKey(Borrowing, on_delete=models.CASCADE, blank=False, null=False)
    SessionUrl = models.URLField(blank=False, null=False)
    SessionId = models.UUIDField(blank=False, null=False)
    MoneyToPay = models.DecimalField(max_digits=10, decimal_places=2, blank=False, null=False)


