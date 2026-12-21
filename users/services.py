import stripe
from django.conf import settings

# Устанавливаем секретный ключ из настроек (берется из .env)
stripe.api_key = settings.STRIPE_SECRET_KEY


def create_stripe_product(name, description=None):
    """Создание продукта в Stripe."""
    params = {'name': name}
    if description:
        params['description'] = description

    product = stripe.Product.create(**params)
    return product


def create_stripe_price(product_id, amount):
    """
    Создание цены в Stripe.
    ВАЖНО: Сумма передается в копейках! Поэтому умножаем на 100.
    """
    price = stripe.Price.create(
        product=product_id,
        unit_amount=int(amount * 100),  # Перевод рублей в копейки
        currency="rub",
    )
    return price


def create_checkout_session(price_id, success_url, cancel_url):
    """Создание сессии для получения ссылки на оплату."""
    session = stripe.checkout.Session.create(
        allowed_payment_method_types=['card'],
        line_items=[{'price': price_id, 'quantity': 1}],
        mode='payment',
        success_url=success_url,
        cancel_url=cancel_url,
    )
    return session


def retrieve_checkout_session(session_id):
    """Получение информации о сессии по ID (для проверки статуса)."""
    return stripe.checkout.Session.retrieve(session_id)
