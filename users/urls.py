from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    UserViewSet, PaymentViewSet, UserRegistrationAPIView,
    CreatePaymentView, PaymentStatusView, PaymentSuccessView, PaymentCancelView
)

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'payments', PaymentViewSet, basename='payment')

urlpatterns = [
    path('users/register/', UserRegistrationAPIView.as_view(), name='user-register'),
    path('payments/create/', CreatePaymentView.as_view(), name='payment-create'),
    path('payments/status/<str:session_id>/', PaymentStatusView.as_view(), name='payment-status'),
    # Новые маршруты для редиректа:
    path('payments/success/', PaymentSuccessView.as_view(), name='payment-success'),
    path('payments/cancel/', PaymentCancelView.as_view(), name='payment-cancel'),
    path('', include(router.urls)),
]
