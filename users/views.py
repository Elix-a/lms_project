from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets, generics
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view

from .filters import PaymentFilter
from .models import User, Payment
from .permissions import IsOwnerOrReadOnly
from .serializers import (
    UserSerializer, UserPublicSerializer, PaymentSerializer,
    UserRegistrationSerializer, PaymentCreateSerializer
)
from .services import (
    create_stripe_product, create_stripe_price,
    create_checkout_session, retrieve_checkout_session
)


class UserRegistrationAPIView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]


@extend_schema_view(
    retrieve=extend_schema(responses=UserSerializer),
    update=extend_schema(request=UserSerializer, responses=UserSerializer),
    partial_update=extend_schema(request=UserSerializer, responses=UserSerializer),
)
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]
    serializer_class = UserSerializer

    def get_serializer_class(self):
        if self.action in ['retrieve', 'update', 'partial_update']:
            try:
                obj = self.get_object()
                if obj == self.request.user:
                    return UserSerializer
                return UserPublicSerializer
            except Exception:
                return UserSerializer
        return UserSerializer


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = PaymentFilter


class CreatePaymentView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['payments'],
        request=PaymentCreateSerializer,
        responses={200: PaymentSerializer},
        description="Создает продукт, цену и сессию в Stripe, возвращает ссылку на оплату."
    )
    def post(self, request):
        serializer = PaymentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        course = serializer.validated_data.get('course')
        lesson = serializer.validated_data.get('lesson')
        amount = serializer.validated_data['amount']

        product_name = course.title if course else lesson.title
        product = create_stripe_product(name=product_name)
        price = create_stripe_price(product.id, float(amount))

        # Ссылки для возврата после оплаты
        success_url = "http://127.0.0.1:8000/api/payments/success/"
        cancel_url = "http://127.0.0.1:8000/api/payments/cancel/"
        session = create_checkout_session(price.id, success_url, cancel_url)

        payment = Payment.objects.create(
            user=request.user,
            course=course,
            lesson=lesson,
            amount=amount,
            payment_method='transfer',
            stripe_product_id=product.id,
            stripe_price_id=price.id,
            stripe_session_id=session.id,
            payment_link=session.url,
        )

        return Response(PaymentSerializer(payment).data)


class PaymentStatusView(APIView):
    """Проверка статуса оплаты (Доп. задание)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(tags=['payments'])
    def get(self, request, session_id):
        try:
            session = retrieve_checkout_session(session_id)
            payment = Payment.objects.get(stripe_session_id=session_id)
            payment.payment_status = session.payment_status
            payment.save()
            return Response({
                'session_id': session_id,
                'status': session.payment_status,
                'payment': PaymentSerializer(payment).data
            })
        except Exception as e:
            return Response({'error': str(e)}, status=400)


# --- НОВЫЕ ОБРАБОТЧИКИ ДЛЯ РЕДИРЕКТА ---
class PaymentSuccessView(APIView):
    permission_classes = [AllowAny]
    def get(self, request):
        return Response({"message": "Оплата прошла успешно! Спасибо за покупку."})

class PaymentCancelView(APIView):
    permission_classes = [AllowAny]
    def get(self, request):
        return Response({"message": "Оплата была отменена."})