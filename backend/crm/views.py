from datetime import timedelta
from django.db.models import Sum
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Client, Session, Payment, PrivateNote
from .serializers import ClientSerializer, SessionSerializer, PaymentSerializer, PrivateNoteSerializer

class OwnedViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

class ClientViewSet(OwnedViewSet):
    serializer_class = ClientSerializer
    def get_queryset(self):
        return Client.objects.filter(owner=self.request.user)

class SessionViewSet(OwnedViewSet):
    serializer_class = SessionSerializer
    def get_queryset(self):
        return Session.objects.filter(owner=self.request.user).select_related('client')
    def perform_create(self, serializer):
        session = serializer.save(owner=self.request.user)
        if session.fee > 0:
            Payment.objects.create(owner=self.request.user, client=session.client, session=session,
                amount=session.fee, due_date=timezone.localdate(session.starts_at))
    def perform_update(self, serializer):
        session = serializer.save()
        payment = getattr(session, 'payment', None)
        if payment and payment.status == Payment.Status.PENDING:
            payment.client = session.client
            payment.amount = session.fee
            payment.due_date = timezone.localdate(session.starts_at)
            payment.save(update_fields=['client', 'amount', 'due_date'])

class PaymentViewSet(OwnedViewSet):
    serializer_class = PaymentSerializer
    def get_queryset(self):
        return Payment.objects.filter(owner=self.request.user).select_related('client', 'session')
    @action(detail=False, methods=['get'], url_path='weekly-income')
    def weekly_income(self, request):
        today = timezone.localdate()
        start = today - timedelta(days=today.weekday())
        end = start + timedelta(days=6)
        amount = self.get_queryset().filter(status=Payment.Status.PAID, paid_at__gte=start, paid_at__lte=end).aggregate(total=Sum('amount'))['total'] or 0
        return Response({'income': amount, 'week_start': start.isoformat(), 'week_end': end.isoformat()})

class PrivateNoteViewSet(OwnedViewSet):
    serializer_class = PrivateNoteSerializer
    def get_queryset(self):
        if not hasattr(self.request.user, 'profile') or self.request.user.profile.role != 'psychologist':
            return PrivateNote.objects.none()
        return PrivateNote.objects.filter(owner=self.request.user).select_related('client')
