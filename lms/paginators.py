from rest_framework.pagination import PageNumberPagination


class StandardResultsSetPagination(PageNumberPagination):
    """Пагинатор для вывода по 5 элементов на страницу."""
    page_size = 5  # Количество элементов на страницу по умолчанию
    page_size_query_param = 'page_size'  # Параметр для изменения размера страницы (?page_size=10)
    max_page_size = 50  # Максимально допустимое количество элементов на страницу
