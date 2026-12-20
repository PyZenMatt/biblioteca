from math import ceil

from django.db import OperationalError
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

from .models import Book
from .serializers import (
    BookSerializer,
    BookSearchSerializer,
    SearchParamsSerializer,
)
from .services.search import search_books, count_books
from .services.source_resolver import SourceResolver


class BookSearchView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        params = SearchParamsSerializer(
            data=request.query_params
        )
        params.is_valid(raise_exception=True)

        query = params.validated_data["q"]
        page = params.validated_data["page"]
        page_size = params.validated_data["page_size"]

        offset = (page - 1) * page_size

        try:
            total = count_books(query)

            results = search_books(
                query,
                limit=page_size,
                offset=offset
            )

        except OperationalError as error:
            message = str(error).lower()

            if any(marker in message for marker in (
                "fts5: syntax error",
                "unterminated string",
                "no such column",
                "malformed match expression",
            )):
                return Response(
                    {"error": "Sintassi di ricerca non valida."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            raise

        return Response({
            "query": query,
            "count": total,
            "page": page,
            "page_size": page_size,
            "total_pages": ceil(total / page_size),
            "results": BookSearchSerializer(
                results, many=True
            ).data
        })


class BookDetailView(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    queryset = Book.objects.all()
    serializer_class = BookSerializer


class BookSourcesView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, pk):
        try:
            book = Book.objects.using("catalog").get(pk=pk)
        except Book.DoesNotExist:
            return Response(
                {"detail": "Libro non trovato."},
                status=status.HTTP_404_NOT_FOUND,
            )

        resolver = SourceResolver()
        return Response(resolver.resolve(book))