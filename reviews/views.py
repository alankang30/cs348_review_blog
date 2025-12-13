from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.db.models import Avg
from django.shortcuts import redirect
from django.core.exceptions import PermissionDenied
from django.utils import timezone
from django.conf import settings

from .models import Review
from .forms import ReviewForm

# How long a lock is valid (seconds). Stale locks older than this are
# considered expired and may be acquired by another user. Can be overridden
# by setting `REVIEW_LOCK_TIMEOUT_SECONDS` in Django settings.
LOCK_TIMEOUT = getattr(settings, 'REVIEW_LOCK_TIMEOUT_SECONDS', 300)


class ReviewListView(ListView):
    model = Review
    template_name = 'reviews/review_list.html'
    context_object_name = 'reviews'
    paginate_by = 50

    def get_queryset(self):
        qs = super().get_queryset().order_by('-created_at')
        # Filters from GET params
        stars = self.request.GET.get('stars')
        genre = self.request.GET.get('genre')
        # year range filtering: optional start_year and end_year (inclusive)
        start_year = self.request.GET.get('start_year')
        end_year = self.request.GET.get('end_year')
        artist = self.request.GET.get('artist')
        author = self.request.GET.get('author')
        # --- Input sanitization & SQL-injection protection ---
        # We rely on the Django ORM's parameterized queries (prepared statements)
        # which safely escape values and prevent SQL injection when using
        # `.filter()` with keyword arguments. Below we perform explicit
        # validation and clamping of user-supplied values to further harden
        # behaviour (e.g. restrict stars to 1-5 and reasonable year ranges).

        if stars:
            try:
                s = int(stars)
                # Only allow valid star choices that exist on the model
                if 1 <= s <= 5:
                    qs = qs.filter(stars=s)
            except (ValueError, TypeError):
                # invalid input - ignore the filter rather than raising
                pass

        if genre:
            # `icontains` uses parameterized SQL; additionally trim and cap length
            genre_clean = genre.strip()[:100]
            if genre_clean:
                qs = qs.filter(genre__icontains=genre_clean)

        # apply start/end year range if provided; restrict to a reasonable span
        if start_year:
            try:
                sy = int(start_year)
                # clamp years to a reasonable historical/future window
                if 1800 <= sy <= 2100:
                    qs = qs.filter(year__gte=sy)
            except (ValueError, TypeError):
                pass

        if end_year:
            try:
                ey = int(end_year)
                if 1800 <= ey <= 2100:
                    qs = qs.filter(year__lte=ey)
            except (ValueError, TypeError):
                pass

        if artist:
            artist_clean = artist.strip()[:200]
            if artist_clean:
                qs = qs.filter(artist__icontains=artist_clean)

        if author:
            author_clean = author.strip()[:100]
            if author_clean:
                qs = qs.filter(author__icontains=author_clean)
        return qs

    def get_context_data(self, **kwargs):
        """Add a list of distinct authors to the template context for the author dropdown."""
        context = super().get_context_data(**kwargs)
        # get distinct author names (ordered)
        authors = (
            Review.objects
            .order_by('author')
            .values_list('author', flat=True)
            .distinct()
        )
        context['author_choices'] = authors
        # average rating
        qs = self.get_queryset()
        agg = qs.aggregate(avg_rating=Avg('stars'))
        avg = agg.get('avg_rating')
        context['average_rating'] = avg
        context['review_count'] = qs.count()
        return context


class ReviewCreateView(CreateView):
    model = Review
    form_class = ReviewForm
    template_name = 'reviews/review_form.html'
    success_url = reverse_lazy('reviews:list')


class ReviewUpdateView(UpdateView):
    model = Review
    form_class = ReviewForm
    template_name = 'reviews/review_form.html'
    success_url = reverse_lazy('reviews:list')

    def dispatch(self, request, *args, **kwargs):
        # Acquire the object early so we can manage the lock before
        # rendering the form or processing POST data.
        self.object = self.get_object()

        # Determine current session key (create session if needed) for
        # anonymous locking. Ensure a session key exists.
        session_key = request.session.session_key
        if not session_key:
            # Ensure session exists and has a key
            request.session.save()
            session_key = request.session.session_key

        # If the object is locked by someone else (by user or session) and
        # the lock has not expired, disallow editing.
        locked = False
        if self.object.locked_at:
            age_seconds = (timezone.now() - self.object.locked_at).total_seconds()
            if age_seconds < LOCK_TIMEOUT:
                # Fresh lock — check owners
                if self.object.locked_by:
                    if not request.user.is_authenticated or self.object.locked_by != request.user:
                        locked = True
                elif self.object.locked_session:
                    if self.object.locked_session != session_key:
                        locked = True

        if locked:
            raise PermissionDenied("This review is currently being edited by another user/session.")

        # Acquire lock for the requesting user (if authenticated) or for
        # the current session (anonymous editors). Clear the other lock
        # field so ownership is unambiguous.
        if request.user.is_authenticated:
            self.object.locked_by = request.user
            self.object.locked_session = None
            self.object.locked_at = timezone.now()
            self.object.save(update_fields=['locked_by', 'locked_session', 'locked_at'])
        else:
            # anonymous session-based lock
            self.object.locked_session = session_key
            self.object.locked_by = None
            self.object.locked_at = timezone.now()
            self.object.save(update_fields=['locked_session', 'locked_by', 'locked_at'])

        return super().dispatch(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        # Handle a 'cancel' button (if present in the form). When users
        # cancel editing, release the lock and redirect to the list.
        if 'cancel' in request.POST:
            obj = self.get_object()
            obj.locked_by = None
            obj.locked_at = None
            obj.locked_session = None
            obj.save(update_fields=['locked_by', 'locked_at', 'locked_session'])
            return redirect(self.get_success_url())
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        # Save the form (which updates the object), then release the lock.
        response = super().form_valid(form)
        try:
            self.object.locked_by = None
            self.object.locked_at = None
            self.object.locked_session = None
            self.object.save(update_fields=['locked_by', 'locked_at', 'locked_session'])
        except Exception:
            # If the lock release fails for any reason, do not block the
            # successful save — the lock will expire after the timeout.
            pass
        return response


class ReviewDeleteView(DeleteView):
    model = Review
    template_name = 'reviews/review_confirm_delete.html'
    success_url = reverse_lazy('reviews:list')
