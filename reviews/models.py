from django.db import models


class Review(models.Model):
    STAR_CHOICES = [(i, f"{i} star{'s' if i != 1 else ''}") for i in range(1, 6)]

    author = models.CharField(max_length=100)
    stars = models.IntegerField(choices=STAR_CHOICES)
    text = models.TextField()
    artist = models.CharField(max_length=200)
    album_title = models.CharField(max_length=200)
    genre = models.CharField(max_length=100, blank=True)
    year = models.IntegerField(null=True, blank=True)
    # optional photo for the review (stored in MEDIA_ROOT/review_photos/)
    photo = models.ImageField(upload_to='review_photos/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.album_title} by {self.artist} ({self.stars}★)"
