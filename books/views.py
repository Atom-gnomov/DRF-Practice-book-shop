from django.contrib.auth import get_user_model
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated
from .models import Book, Borrowing, Payment
from .serializers import BookSerializer, BorrowingSerializer, PaymentSerializer, CustomerSerializer

User = get_user_model()


class BookViewSet(viewsets.ModelViewSet):

    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]


class BorrowingViewSet(viewsets.ModelViewSet):

    queryset = Borrowing.objects.select_related('book', 'user').all()
    serializer_class = BorrowingSerializer
    permission_classes = [IsAuthenticated]


    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated and not user.is_staff:
            return self.queryset.filter(user=user)
        return self.queryset


from rest_framework.response import Response
from rest_framework import status
from django.urls import reverse
import uuid
class PaymentViewSet(viewsets.ModelViewSet):

    queryset = Payment.objects.select_related('Borrowing').all()
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if user.is_authenticated and not user.is_staff:
            return self.queryset.filter(Borrowing__user=user)
        return self.queryset

    from rest_framework.decorators import action
    from rest_framework.response import Response
    from rest_framework import status
    from django.urls import reverse
    import uuid

    @action(detail=True, methods=['post'], url_path='create-fake-session')
    def create_fake_session(self, request, pk=None):

        payment = self.get_object()


        if payment.Status == 'PAID':
            return Response({'detail': 'Payment already PAID.'}, status=status.HTTP_400_BAD_REQUEST)


        simulate_path = reverse('payments:simulate', kwargs={'pk': payment.pk})
        simulate_url = request.build_absolute_uri(simulate_path)


        fake_session_id = f"cs_test_{uuid.uuid4().hex[:16]}"
        payment.SessionId = fake_session_id
        payment.SessionUrl = simulate_url
        payment.Status = 'PENDING'
        payment.save(update_fields=['SessionId', 'SessionUrl', 'Status'])

        return Response({
            'checkout_url': simulate_url,
            'session_id': fake_session_id,
            'payment_id': payment.pk,
        })


class CustomerViewSet(viewsets.ModelViewSet):

    queryset = User.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        user = self.request.user

        if user.is_authenticated and not user.is_staff:
            return self.queryset.filter(pk=user.pk)
        return self.queryset


from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseForbidden, HttpResponseNotAllowed
from django.utils import timezone
from django.urls import reverse

from .models import Payment

def user_can_access_payment(user, payment):
    try:
        return user.is_staff or (payment.Borrowing.user == user)
    except Exception:
        return False


@login_required
def simulate_payment_page(request, pk):
    payment = get_object_or_404(Payment, pk=pk)
    if not user_can_access_payment(request.user, payment):
        return HttpResponseForbidden("You don't have access to this payment.")

    return render(request, 'payments/simulate_payment.html', {'payment': payment})


@login_required
def simulate_payment_mark_paid(request, pk):
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])
    payment = get_object_or_404(Payment, pk=pk)
    if not user_can_access_payment(request.user, payment):
        return HttpResponseForbidden("You don't have access to this payment.")

    if payment.Status != 'PAID':
        payment.Status = 'PAID'
        if hasattr(payment, 'paid_at'):
            payment.paid_at = timezone.now()
            payment.save(update_fields=['Status', 'paid_at'])
        else:
            payment.save(update_fields=['Status'])


    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.content_type == 'application/json':
        return JsonResponse({'status': 'PAID'})

    return redirect(reverse('payments:simulate', kwargs={'pk': pk}))