from rest_framework import serializers

from .models import Book


class BookSerializer(serializers.ModelSerializer):

    class Meta:
        model = Book
        fields = "__all__"


class BookSearchSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField()
    author = serializers.CharField(allow_null=True)
    publisher = serializers.CharField(allow_null=True)
    year = serializers.CharField(allow_null=True)
    extension = serializers.CharField()
    score = serializers.FloatField()


class SearchParamsSerializer(serializers.Serializer):
    q = serializers.CharField(
        max_length=250,
        required=True
    )
    page = serializers.IntegerField(
        min_value=1,
        default=1
    )
    page_size = serializers.IntegerField(
        min_value=1,
        max_value=100,
        default=25
    )