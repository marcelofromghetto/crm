from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name='Client', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('full_name', models.CharField(max_length=160)), ('email', models.EmailField(blank=True, max_length=254)),
            ('phone', models.CharField(blank=True, max_length=40)), ('created_at', models.DateTimeField(auto_now_add=True)),
            ('owner', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='clients', to=settings.AUTH_USER_MODEL)),
        ], options={'ordering': ['full_name']}),
        migrations.CreateModel(name='Profile', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('role', models.CharField(choices=[('psychologist', 'Психолог'), ('tutor', 'Репетитор')], default='psychologist', max_length=20)),
            ('timezone', models.CharField(default='Europe/Samara', max_length=64)),
            ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='profile', to=settings.AUTH_USER_MODEL)),
        ]),
        migrations.CreateModel(name='Session', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('starts_at', models.DateTimeField()), ('duration_minutes', models.PositiveSmallIntegerField(default=50)),
            ('title', models.CharField(blank=True, max_length=180)), ('fee', models.DecimalField(decimal_places=2, default=0, max_digits=10)),
            ('status', models.CharField(choices=[('scheduled', 'Запланирована'), ('completed', 'Проведена'), ('cancelled', 'Отменена')], default='scheduled', max_length=12)),
            ('created_at', models.DateTimeField(auto_now_add=True)),
            ('client', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='sessions', to='crm.client')),
            ('owner', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='sessions', to=settings.AUTH_USER_MODEL)),
        ], options={'ordering': ['starts_at']}),
        migrations.CreateModel(name='PrivateNote', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('body', models.TextField()), ('created_at', models.DateTimeField(auto_now_add=True)), ('updated_at', models.DateTimeField(auto_now=True)),
            ('client', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='private_notes', to='crm.client')),
            ('owner', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='private_notes', to=settings.AUTH_USER_MODEL)),
        ], options={'ordering': ['-updated_at']}),
        migrations.CreateModel(name='Payment', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('amount', models.DecimalField(decimal_places=2, max_digits=10)),
            ('status', models.CharField(choices=[('pending', 'Ожидает оплаты'), ('paid', 'Оплачено')], default='pending', max_length=8)),
            ('due_date', models.DateField()), ('paid_at', models.DateField(blank=True, null=True)),
            ('created_at', models.DateTimeField(auto_now_add=True)),
            ('client', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='payments', to='crm.client')),
            ('owner', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='payments', to=settings.AUTH_USER_MODEL)),
            ('session', models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='payment', to='crm.session')),
        ], options={'ordering': ['-due_date', '-created_at']}),
    ]
