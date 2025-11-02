from django.urls import path
from rest_framework.routers import DefaultRouter

from books import views
from books.views import BookViewSet, BorrowingViewSet, CustomerViewSet, PaymentViewSet

app_name = 'bookshop'

router = DefaultRouter()
router.register(r'books', BookViewSet, basename='books')
router.register(r'borrowings', BorrowingViewSet, basename='borrowings')
router.register(r'customers', CustomerViewSet, basename='customers')
router.register(r'payments', PaymentViewSet, basename='payments')
urlpatterns = router.urls
urlpatterns += [
    path('<int:pk>/simulate/', views.simulate_payment_page, name='simulate'),
    path('<int:pk>/simulate/pay/', views.simulate_payment_mark_paid, name='simulate_pay'),
]