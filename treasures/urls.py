from django.urls import path
from . import views

urlpatterns = [
    # path('',views.PostAPIView.as_view()),
    path('',views.BooksGetAPIView.as_view(),name="books_view"),
    path('create/',views.PostAPIView.as_view()),
    path('<int:pk>/',views.BooksAPIView.as_view(),name="books-details"),
    path('<int:pk>/update/',views.PutAPIView.as_view(),name="books-edit"),
    path('<int:pk>/delete/',views.DeleteAPIView.as_view()),
    path('genres/', views.GenreListView.as_view(), name='genre-list'),
    path('genres/<path:slug>/', views.GenreDetailView.as_view(), name='genre-detail'),
    path('formats/list/parents/', views.FormatListView.as_view(), name='format-list'),
    path('author/', views.AuthorListView.as_view(), name='author-list'),
    path('authors/<path:slug>/', views.AuthorDetailView.as_view(), name='author-detail'),
    # path('list/',views.ListAPIView.as_view()),
    
]