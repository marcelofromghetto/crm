from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from crm.views import ClientViewSet, SessionViewSet, PaymentViewSet, PrivateNoteViewSet
from config.auth_views import csrf_cookie, login_view, logout_view, me_view, update_role_view

router = DefaultRouter()
router.register('clients', ClientViewSet, basename='client')
router.register('sessions', SessionViewSet, basename='session')
router.register('payments', PaymentViewSet, basename='payment')
router.register('private-notes', PrivateNoteViewSet, basename='private-note')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/csrf/', csrf_cookie),
    path('api/auth/login/', login_view),
    path('api/auth/logout/', logout_view),
    path('api/auth/me/', me_view),
    path('api/auth/role/', update_role_view),
    path('api/', include(router.urls)),
]
