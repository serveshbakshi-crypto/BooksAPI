from rest_framework import authentication,generics,mixins,permissions
from .models import Book
from rest_framework import status
from .serializers import BooksSerializers,FormatSerializer
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from api.permissions import IsStaffEditorPermission
from rest_framework.authentication import SessionAuthentication
from .models import GENRE_CHOICES
from .serializers import GenreSerializer
from rest_framework.views import APIView
from rest_framework.pagination import PageNumberPagination
from django.utils.text import slugify
from rest_framework import generics, filters
from django.db.models import Q
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from drf_yasg.generators import OpenAPISchemaGenerator
from drf_yasg.inspectors import SwaggerAutoSchema


class CustomSwaggerAutoSchema(SwaggerAutoSchema):
    def get_tags(self, operation_keys=None):
        tags = super().get_tags(operation_keys)
        # Remove or replace 'api' tags
        return [tag for tag in tags if tag != 'api']

class CustomSchemaGenerator(OpenAPISchemaGenerator):
    def get_paths_object(self, paths):
        # Remove operations under 'api' tag or with no tag
        for path, path_item in list(paths.items()):
            for method in list(path_item.keys()):
                operation = getattr(path_item[method], 'operation', path_item[method])
                # Remove if no tags, or if contains 'api'
                tags = getattr(operation, 'tags', None)
                if not tags or 'api' in tags:
                    del path_item[method]
            # Remove path if empty
            if not path_item:
                del paths[path]
        return super().get_paths_object(paths)

from api.mixins import (
    AuthorQuerySetMixin,
    IsStaffEditorPermissionMixins,
    )
from api.mixins import IsStaffEditorPermissionMixins
from rest_framework_simplejwt.authentication import JWTAuthentication

# Create your views here.
book_response_example = {
    "count": 0,
    "next": "http://example.com",
    "previous": "http://example.com",
    "results": [
        {
            "pk": 0,
            "title": "string",
            "author": "string",
            "auth_image": "http://example.com",
            "content": "string",
            "genre": "self-help",
            "price": "string",
            "parent_formats": {},
            "sale_price": "string",
            "my_discount": "string",
            "public": True,
            "edit_url": "string",
            "url": "http://example.com",
            "image_url": "string",
            "ratings_count": 0,
            "copies_sold": 0,
            "posted_by": "string"
        }
    ]
}

class BooksGetAPIView(generics.ListAPIView):
    queryset = Book.objects.all()
    serializer_class = BooksSerializers
    filter_backends = [filters.OrderingFilter]

    ordering_fields = ['title', 'released', 'added', 'updated', 'ratings_count']
    ordering = ['added']

    @swagger_auto_schema(
        operation_summary="Get a list of books",
        operation_description="Retrieve all books or filter by genre, format, author, or search keyword.\n\n"
        "**Available filters:**\n"
            "- `genres`: Filters by book genre .\n"
            "- `bformat`: Filters by book format (e.g., ebook, paperback).\n"
            "- `author`: Filters by author's name.\n"
            "- `search`: Search books by title or author name.\n\n"
            "**Ordering:**\n"
            "- You can sort results by specific fields using the `ordering` parameter.\n"
            "- Add a `-` prefix for descending order.\n\n"
            "**Available ordering fields:**\n"
            "- `title` → Sort by book title.\n"
            "- `released` → Sort by release date.\n"
            "- `added` → Sort by date added.\n"
            "- `updated` → Sort by last update.\n"
            "- `ratings_count` → Sort by total ratings.\n\n"
            "**Examples:**\n"
            "- `/api/treasure/?search=string`\n"
            "- `/api/treasure/?bformat=string`\n"
            "- `/api/treasure/?genres=string`\n"
            "- `/api/treasure/?author=string`\n"
            "- `/api/treasure/?ordering=string`\n"

        ,
        tags=["Books"],
        responses={
        200: openapi.Response(
            description="Successful response — returns paginated list of books.",
            examples={
                "application/json": book_response_example
            }
        )
    },
        manual_parameters=[
            openapi.Parameter(
                'search',
                openapi.IN_QUERY,
                description="Search keyword to filter books by title or author.",
                type=openapi.TYPE_STRING,
                example="the alchemist"
            ),
            openapi.Parameter(
                'bformat',
                openapi.IN_QUERY,
                description="Filter books by format (ebook, paperback, hardcover, etc.).",
                type=openapi.TYPE_STRING,
                example="hardcover"
            ),
            openapi.Parameter(
                'genres',
                openapi.IN_QUERY,
                description="Filter books by genre slug (e.g., romance, mystery, fantasy).",
                type=openapi.TYPE_STRING,
                example="romance"
            ),
            openapi.Parameter(
                'author',
                openapi.IN_QUERY,
                description="Filter books by author slug (e.g., jane-austen).",
                type=openapi.TYPE_STRING,
                example="jane-austen"
            ),
        ]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        queryset = super().get_queryset().is_public()
        print(self.request.query_params)

        # Filter by genre
        genre_param = self.request.query_params.get('genres')
        if genre_param:
            queryset = queryset.filter(genre=genre_param)

        # Filter by format
        format_param = self.request.query_params.get('bformat')
        if format_param:
            queryset = queryset.filter(parent_formats__icontains=format_param)

        # Filter by author slug
        author_slug = self.request.query_params.get('author')
        if author_slug:
            # Keep the QuerySet
            queryset = queryset.filter(
                author__in=[book.author for book in queryset if slugify(book.author) == author_slug]
            )

        # Search by title or author
        search_param = self.request.query_params.get('search')
        if search_param:
            queryset = queryset.filter(
                Q(title__icontains=search_param) |
                Q(author__icontains=search_param)
            )

        return queryset


class BooksAPIView(generics.RetrieveAPIView):
    queryset = Book.objects.all()
    serializer_class = BooksSerializers

    @swagger_auto_schema(
        operation_summary="Get book detail by ID",
        operation_description="Retrieve a specific book by its ID, including full details like title, author, genre, and rating count.",
        tags=["Books"]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)



class PostAPIView(generics.CreateAPIView):
    queryset = Book.objects.all()
    serializer_class = BooksSerializers
    authentication_classes = [SessionAuthentication] 
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        title = serializer.validated_data.get('title')
        content = serializer.validated_data.get('content') or title
        
        serializer.save(
            content=content,
            posted_by=self.request.user  
        )


class PutAPIView(generics.UpdateAPIView):
    queryset = Book.objects.all()
    serializer_class = BooksSerializers
    lookup_fiels = 'pk'
    permission_classes = [permissions.IsAuthenticated]

    def perform_update(self,serializer):
        instance = serializer.save()
        if not instance.content:
            instance.content = instance.title


class DeleteAPIView(generics.DestroyAPIView):
    queryset = Book.objects.all()
    serializer_class = BooksSerializers
    lookup_field = 'pk'

    def delete(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response(
            {"message": "Book deleted successfully."},
            status=status.HTTP_200_OK
        )

    def perform_destroy(self,instance):
        super().perform_destroy(instance)


      
        
# class ListCreateAPIView(
#     # AuthorQuerySetMixin,
#     # IsStaffEditorPermissionMixins,
#     generics.ListCreateAPIView):
#     queryset = Book.objects.all()
#     serializer_class = BooksSerializers
#     authentication_classes = [
#     JWTAuthentication,
#     authentication.SessionAuthentication,
#     TokenAuthentication
#     ]

#     def perform_create(self,serializer):
#         title = serializer.validated_data.get('title')
#         content = serializer.validated_data.get('content') or None
#         if content is None:
#             content = title
#         serializer.save(author=self.request.user,content = content)

genre_example = {
    "count": 0,
    "next":  "http://example.com",
    "previous":  "http://example.com",
    "results": [
        {
            "id": 0,
            "name": "string",
            "slug": "string",
            "books_count": 0,
            "image_background": "string"
        }
    ]
}


class GenreListView(APIView):
    @swagger_auto_schema(
        operation_summary="Get list of genres",
        operation_description="Retrieve all book genres with book counts and background images.",
        tags=["Genres"],
        responses={
            200: openapi.Response(
                description="List of genres",
                examples={"application/json": genre_example}
            )
        },
    )
    def get(self, request):
        genres_data = []

        for i, (slug, name) in enumerate(GENRE_CHOICES):
            # get first book with an image in that genre
            book = Book.objects.filter(genre=slug, image__isnull=False).first()
            image_url = (
                request.build_absolute_uri(book.image.url)
                if book and book.image
                else "https://i.ibb.co/2M7rtLx/default-book-cover.jpg"
            )

            genres_data.append({
                "id": i + 1,
                "name": name,
                "slug": slug,
                "books_count": Book.objects.filter(genre=slug).count(),
                "image_background": image_url,
            })

        serializer = GenreSerializer(genres_data, many=True)

        data = {
            "count": len(serializer.data),
            "next": None,
            "previous": None,
            "results": serializer.data,
        }

        return Response(data)


format_example = {
  "count": 5,
  "next": "https://api.booktreasure.com/formats/?page=2",
  "previous": "https://api.booktreasure.com/formats/?page=1",
  "results": [
    {
      "id": 0,
      "name": "string",
      "slug": "string"
    },
    {
      "id": 0,
      "name": "string",
      "slug": "string"
    },
    {
      "id": 0,
      "name": "string",
      "slug": "string"
    },
    {
      "id": 0,
      "name": "string",
      "slug": "string"
    },
    {
      "id": 0,
      "name": "string",
      "slug": "string"
    }
  ]
}



class FormatListView(APIView):
     
    @swagger_auto_schema(
        operation_summary="Get list of formats",
        operation_description="Retrieve all unique book formats like eBook or Paperback.",
        tags=["Formats"],
        responses={200: openapi.Response(
            description="List of Formats",
            examples={"application/json": format_example}
        )}
    )
    def get(self, request):
        all_formats = []

        for book in Book.objects.all():
            all_formats.extend(book.parent_formats)

        # Flatten & deduplicate by slug
        unique_formats = {}
        for item in all_formats:
            fmt = item.get("format")
            if fmt and fmt["slug"] not in unique_formats:
                unique_formats[fmt["slug"]] = fmt

        formats_list = list(unique_formats.values())

        paginator = PageNumberPagination()
        paginated_formats = paginator.paginate_queryset(formats_list, request)

        serializer = FormatSerializer(paginated_formats, many=True)
        return paginator.get_paginated_response(serializer.data)


author_example = {
    "count": 0,
    "next":  "http://example.com",
    "previous":  "http://example.com",
    "results": [
        {
            "id": 0,
            "name": "string",
            "slug": "string",
            "books_count": 0,
            "image_background": "string"
        }
    ]
}

class AuthorListView(APIView):
    
    @swagger_auto_schema(
        operation_summary="Get list of authors",
        operation_description="Retrieve all authors and their book counts with profile images.",
        tags=["Authors"],
        responses={200: openapi.Response(
            description="List of Authors",
            examples={"application/json": author_example}
        )}
    )

    def get(self, request):
        authors = Book.objects.values_list("author", flat=True).distinct()
        author_data = []

        for i, author_name in enumerate(authors):
            # get any book with this author that has an author image
            book = Book.objects.filter(author=author_name, auth_image__isnull=False).first()

            author_data.append({
                "id": i + 1,
                "name": author_name,
                "slug": slugify(author_name),
                "books_count": Book.objects.filter(author=author_name).count(),
                "image_background": (
                    request.build_absolute_uri(book.auth_image.url)
                    if book and book.auth_image
                    else "https://i.ibb.co/2M7rtLx/default-book-cover.jpg"
                ),
            })

        data = {
            "count": len(author_data),
            "next": None,
            "previous": None,
            "results": author_data,
        }
        return Response(data)



from django.utils.text import slugify

class GenreDetailView(APIView):
    @swagger_auto_schema(
        operation_summary="Get details of the genre",
        operation_description="Retrieve detailed information about a specific genre, including its name, slug, book count, and background image.",
        tags=["Genres"],
        responses={200: openapi.Response(
            description="Genre details",
            examples={
                "application/json": {
                    "id": 0,
                    "name": "string",
                    "slug": "string",
                    "books_count": 0,
                    "image_background": "https://example.com/image.jpg",
                    "books": [
                        {
                            "id": 0,
                            "title": "string",
                            "author": "string",
                            "image_url": "https://example.com/image.jpg"
                        }
                    ]
                }
            }
        )}
    )
    def get(self, request, slug):
        # Normalize slug for spaces and hyphens
        normalized_slug = slug.lower().replace("-", " ").strip()

        # Match genre slug or name (case-insensitive)
        for i, (genre_slug, genre_name) in enumerate(GENRE_CHOICES):
            if (
                genre_slug.lower() == normalized_slug
                or slugify(genre_name).lower() == slugify(normalized_slug)
                or genre_name.lower() == normalized_slug
            ):
                # Get all books for this genre
                books = Book.objects.filter(genre=genre_slug)

                # Get background image
                first_book = books.filter(image__isnull=False).first()
                image_background = (
                    request.build_absolute_uri(first_book.image.url)
                    if first_book and first_book.image
                    else "https://i.ibb.co/2M7rtLx/default-book-cover.jpg"
                )

                data = {
                    "id": i + 1,
                    "name": genre_name,
                    "slug": genre_slug,
                    "books_count": books.count(),
                    "image_background": image_background,
                    "books": [
                        {
                            "id": book.id,
                            "title": book.title,
                            "author": book.author,
                            "image_url": (
                                request.build_absolute_uri(book.image.url)
                                if book.image
                                else "https://i.ibb.co/2M7rtLx/default-book-cover.jpg"
                            ),
                        }
                        for book in books
                    ],
                }

                return Response(data, status=status.HTTP_200_OK)

        return Response({"detail": "Genre not found."}, status=status.HTTP_404_NOT_FOUND)



class AuthorDetailView(APIView):
    @swagger_auto_schema(
        operation_summary="Get details of the author",
        operation_description=(
            "Retrieve detailed information about a specific author by their name, including "
            "their name, book count, profile image, and a list of books written by them.\n\n"
            "**Example:** `/api/treasure/authors/paulo coelho/`"
        ),
        tags=["Authors"],
        responses={200: openapi.Response(
            description="Author details",
            examples={
                "application/json": {
                    "name": "string",
                    "slug": "string",
                    "books_count": 0,
                    "image_background": "https://example.com/media/authors/jane.jpg",
                    "books": [
                        {
                            "id": 0,
                            "title": "string",
                            "genre": "string",
                            "image_url": "https://example.com/media/images/pride.jpg"
                        }
                    ]
                }
            }
        )}
    )
    def get(self, request, slug):
        # Normalize slug (handle cases like "paulo-coelho" or "paulocoelho")
        normalized_slug = slug.lower().replace("-", " ").strip()

        # Try to find all books where the author's slugified or lowercase name matches
        author_books = Book.objects.filter(
            Q(author__iexact=normalized_slug) |
            Q(author__iexact=normalized_slug.replace(" ", "")) |
            Q(author__icontains=normalized_slug) |
            Q(author__icontains=normalized_slug.replace(" ", ""))
        ).distinct()

        # If not found, try a fallback match using slugified author names
        if not author_books.exists():
            all_authors = list(Book.objects.values_list("author", flat=True).distinct())
            matched_author = None
            for name in all_authors:
                if slugify(name) == slug.lower():
                    matched_author = name
                    break
            if matched_author:
                author_books = Book.objects.filter(author__iexact=matched_author)

        # Still not found → 404
        if not author_books.exists():
            return Response({"detail": "Author not found."}, status=status.HTTP_404_NOT_FOUND)

        first_book_with_image = author_books.filter(auth_image__isnull=False).first()

        data = {
            "name": author_books.first().author,
            "slug": slugify(author_books.first().author),
            "books_count": author_books.count(),
            "image_background": (
                request.build_absolute_uri(first_book_with_image.auth_image.url)
                if first_book_with_image and first_book_with_image.auth_image
                else "https://i.ibb.co/2M7rtLx/default-book-cover.jpg"
            ),
            "books": [
                {
                    "id": book.id,
                    "title": book.title,
                    "genre": book.genre,
                    "image_url": (
                        request.build_absolute_uri(book.image.url)
                        if book.image
                        else "https://i.ibb.co/2M7rtLx/default-book-cover.jpg"
                    ),
                }
                for book in author_books
            ],
        }

        return Response(data, status=status.HTTP_200_OK)