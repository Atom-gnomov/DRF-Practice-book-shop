from django.db import transaction
from django.db.models import F
from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Book, Borrowing, Payment

User = get_user_model()



class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ['id', 'title', 'author', 'cover', 'inventory', 'daily_fee']
        read_only_fields = ['id']



class CustomerSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User

        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'password']
        read_only_fields = ['id']

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class BorrowingSerializer(serializers.ModelSerializer):

    book = serializers.PrimaryKeyRelatedField(queryset=Book.objects.all())
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())

    class Meta:
        model = Borrowing

        fields = [
            'id',
            'BorrowDate',
            'ExpectedReturnDate',
            'ActualReturnDate',
            'book',
            'user'
        ]
        read_only_fields = ['id']

    def validate(self, attrs):
        borrow_date = attrs.get('BorrowDate')
        expected = attrs.get('ExpectedReturnDate')
        if borrow_date and expected and expected < borrow_date:
            raise serializers.ValidationError({
                'ExpectedReturnDate': 'ExpectedReturnDate must be the same or after BorrowDate.'
            })
        return attrs

    def create(self, validated_data):

        book = validated_data['book']

        with transaction.atomic():

            updated = Book.objects.filter(pk=book.pk, inventory__gt=0).update(inventory=F('inventory') - 1)
            if not updated:
                raise serializers.ValidationError({'book': 'No inventory available for this book.'})

            borrowing = Borrowing.objects.create(**validated_data)
        return borrowing

    def update(self, instance, validated_data):

        actual_before = getattr(instance, 'ActualReturnDate', None)
        actual_after = validated_data.get('ActualReturnDate', actual_before)

        with transaction.atomic():

            for attr, value in validated_data.items():
                setattr(instance, attr, value)
            instance.save()


            if (actual_before is None or actual_before == '') and (actual_after is not None and actual_after != ''):
                Book.objects.filter(pk=instance.book.pk).update(inventory=F('inventory') + 1)

        return instance



class PaymentSerializer(serializers.ModelSerializer):
    Borrowing = serializers.PrimaryKeyRelatedField(queryset=Borrowing.objects.all())

    class Meta:
        model = Payment

        fields = [
            'id',
            'Status',
            'Type',
            'Borrowing',
            'SessionUrl',
            'SessionId',
            'MoneyToPay'
        ]
        read_only_fields = ['id']

    def validate_MoneyToPay(self, value):
        if value < 0:
            raise serializers.ValidationError("MoneyToPay must be non-negative.")
        return value

    def create(self, validated_data):
              return super().create(validated_data)
