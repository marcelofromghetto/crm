from django.contrib import admin
from .models import Profile, Client, Session, Payment, PrivateNote

admin.site.register([Profile, Client, Session, Payment, PrivateNote])
