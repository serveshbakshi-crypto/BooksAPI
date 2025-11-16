from django.db import models
from django.conf import settings
from django.db.models import Q
import random
from cloudinary_storage.storage import MediaCloudinaryStorage



User = settings.AUTH_USER_MODEL

TAGS_MODEL_VALUES = ['celestial', 'fantasy', 'facts', 'plays', 'metrics']


GENRE_CHOICES = [
    ('self-help', 'Self-Help'),
    ('romance', 'Romance'),
    ('trading', 'Trading & Finance'),
    ('manga', 'Manga'),
    ('psychology', 'Psychology'),
    ('fiction', 'Fiction'),
    ('nonfiction', 'Non-Fiction'),
    ('fantasy', 'Fantasy'),
    ('mystery', 'Mystery'),
    ('sci-fi', 'Sci-Fi'),
    ('biography', 'Biography'),
    ('poetry', 'Poetry'),
    ('philosophical', 'Philosophical'),
    ('motivational', 'Motivational'),
    
    ('spirituality', 'Spirituality'),
    ('health', 'Health'),
    ('physiology','Physiology'),
    ('leadership', 'Leadership'),
    # ('productivity', 'Productivity'),
    # ('history', 'History'),
    # ('science', 'Science'),
    # ('technology', 'Technology'),
    # ('travel', 'Travel'),
    # ('true-crime', 'True Crime'),
    # ('adventure', 'Adventure'),
    # ('thriller', 'Thriller'),
    # ('drama', 'Drama'),

]

FORMAT_CHOICES = [
    ('paperback', 'Paperback'),
    ('hardcover', 'Hardcover'),
    ('ebook', 'Ebook'),
    ('audiobook', 'Audiobook'),
    ('pdf', 'PDF'),
]


class BookQuerySet(models.QuerySet):
    def is_public(self):
        return self.filter(public=True)

    def search(self, query):
        lookup = Q(title__icontains=query) | Q(content__icontains=query)
        return self.is_public().filter(lookup)

class BookManager(models.Manager):
    def get_queryset(self, *args, **kwargs):
        return BookQuerySet(self.model, using=self._db)

    def search(self, query):
        return self.get_queryset().search(query)


class Book(models.Model):
    author = models.CharField(max_length=150) 
    auth_image = models.ImageField(storage=MediaCloudinaryStorage(),upload_to='authors/', blank=True, null=True) 
    posted_by = models.ForeignKey(User,on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    content = models.TextField(null=False,blank=False)
    image = models.ImageField(storage=MediaCloudinaryStorage(), upload_to='images/',blank=True, null=True)
    parent_formats = models.JSONField(default=list)
    price = models.DecimalField(max_digits=5,decimal_places=2,default=100.25)
    public = models.BooleanField(default=True)
    genre = models.CharField(max_length=50, choices=GENRE_CHOICES, default='fiction')
    ratings_count = models.FloatField(default=0.0)
    copies_sold = models.PositiveIntegerField(default=10)
    released = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text="Enter release year (e.g. 2025)"
    )
    added = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)


    objects = BookManager()

    def save(self, *args, **kwargs):
        if not self.parent_formats:
            self.parent_formats = [
                {"format": {"id": i + 1, "name": name, "slug": slug}}
                for i, (slug, name) in enumerate(FORMAT_CHOICES)
            ]
        super().save(*args, **kwargs)


    def should_index(self):
        return self.public  

    def get_tags_list(self):
        return [random.choice(TAGS_MODEL_VALUES)]

    
    @property
    def sale_price(self):
        return "%.2f" %(float(self.price)*0.8)

    @property
    def username(self):
        return self.posted_by.username if self.posted_by else "Anonymous"


    def get_discount(self):
        return "12"

    @property
    def image_url(self):
        if self.image:
            return f"{settings.SITE_DOMAIN}{self.image.url}"
        return None




