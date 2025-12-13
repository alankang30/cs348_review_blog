from django.db import models
from django.conf import settings
from django.utils import timezone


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

    # Locking fields to protect against concurrent edits.
    # `locked_by` stores which user currently holds the write lock.
    # `locked_at` stores when the lock was acquired; locks older than a
    # timeout are considered expired and may be stolen.
    locked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='locked_reviews',
    )
    locked_at = models.DateTimeField(null=True, blank=True)
    # `locked_session` stores a session identifier for anonymous users
    # who acquire a lock. This allows session-based locking when the
    # editor is not authenticated. It should store the `request.session`
    # key (a string) and be treated the same as `locked_by` for ownership
    # checks.
    locked_session = models.CharField(max_length=40, null=True, blank=True)

    def __str__(self):
        return f"{self.album_title} by {self.artist} ({self.stars}★)"
    
    class Meta:
        # Add an index on `year` to speed up range queries.
        indexes = [
            models.Index(fields=['year'], name='reviews_year_idx'),
        ]

    def is_locked(self, timeout_seconds=300):
        """Return True if the review is currently locked and the lock has
        not yet expired. Expired locks (older than `timeout_seconds`) are
        treated as not locked.
        """
        if not self.locked_by or not self.locked_at:
            return False
        age = timezone.now() - self.locked_at
        return age.total_seconds() < timeout_seconds
