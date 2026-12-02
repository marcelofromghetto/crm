from rest_framework import serializers
from .models import Client, Session, Payment, PrivateNote

class OwnerRelatedModelSerializer(serializers.ModelSerializer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            for name in ('client',):
                field = self.fields.get(name)
                if field is not None:
                    field.queryset = Client.objects.filter(owner=request.user)

class ClientSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=False, allow_blank=True, allow_null=True)
    phone = serializers.CharField(max_length=40, required=False, allow_blank=True, allow_null=True)

    def validate_email(self, value):
        return value or ''

    def validate_phone(self, value):
        return value or ''

    class Meta:
        model = Client
        fields = ['id', 'full_name', 'email', 'phone', 'created_at']
        read_only_fields = ['id', 'created_at']

class SessionSerializer(OwnerRelatedModelSerializer):
    client_name = serializers.CharField(source='client.full_name', read_only=True)
    class Meta:
        model = Session
        fields = ['id', 'client', 'client_name', 'starts_at', 'duration_minutes', 'title', 'fee', 'status']
        read_only_fields = ['id']

class PaymentSerializer(OwnerRelatedModelSerializer):
    client_name = serializers.CharField(source='client.full_name', read_only=True)
    session = serializers.PrimaryKeyRelatedField(read_only=True)
    class Meta:
        model = Payment
        fields = ['id', 'client', 'client_name', 'session', 'amount', 'status', 'due_date', 'paid_at']
        read_only_fields = ['id', 'session']

class PrivateNoteSerializer(OwnerRelatedModelSerializer):
    class Meta:
        model = PrivateNote
        fields = ['id', 'client', 'body', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
