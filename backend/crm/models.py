from django.conf import settings
from django.db import models

class Profile(models.Model):
    class Role(models.TextChoices):
        PSYCHOLOGIST = 'psychologist', 'Психолог'
        TUTOR = 'tutor', 'Репетитор'
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.PSYCHOLOGIST)
    timezone = models.CharField(max_length=64, default='Europe/Samara')
    def __str__(self): return f'{self.user.username} ({self.get_role_display()})'

class Client(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='clients')
    full_name = models.CharField(max_length=160)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ['full_name']
    def __str__(self): return self.full_name

class Session(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = 'scheduled', 'Запланирована'
        COMPLETED = 'completed', 'Проведена'
        CANCELLED = 'cancelled', 'Отменена'
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sessions')
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='sessions')
    starts_at = models.DateTimeField()
    duration_minutes = models.PositiveSmallIntegerField(default=50)
    title = models.CharField(max_length=180, blank=True)
    fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.SCHEDULED)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ['starts_at']

class Payment(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Ожидает оплаты'
        PAID = 'paid', 'Оплачено'
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payments')
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='payments')
    session = models.OneToOneField(Session, on_delete=models.SET_NULL, null=True, blank=True, related_name='payment')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=8, choices=Status.choices, default=Status.PENDING)
    due_date = models.DateField()
    paid_at = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ['-due_date', '-created_at']

class PrivateNote(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='private_notes')
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='private_notes')
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta: ordering = ['-updated_at']
