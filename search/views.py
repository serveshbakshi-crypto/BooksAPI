from rest_framework import generics
from rest_framework.response import Response

from treasures.models import Book
from treasures.serializers import BooksSerializers
from algoliasearch.search.client import SearchClientSync 


class SearchListView(generics.ListAPIView):
    queryset = Book.objects.all()
    serializer_class = BooksSerializers

    def get_queryset(self, *args, **kwargs):
            qs = super().get_queryset(*args, **kwargs)

            # Search keyword
            q = self.request.GET.get('q')
            if q:
                qs = qs.search(q)
            

            # Refinement filters (like Algolia refinementList)
            genre = self.request.GET.get('genre')  # e.g. ?genre=fantasy
            author = self.request.GET.get('author')  # e.g. ?author=suman

            if genre:
                qs = qs.filter(genre=genre)

            if author:
                qs = qs.filter(author__iexact=author)

            return qs