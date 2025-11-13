from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.db.models import Avg
from .models import Review
from .forms import ReviewForm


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

        if stars:
            try:
                s = int(stars)
                qs = qs.filter(stars=s)
            except ValueError:
                pass
        if genre:
            qs = qs.filter(genre__icontains=genre)
        # apply start/end year range if provided
        if start_year:
            try:
                sy = int(start_year)
                qs = qs.filter(year__gte=sy)
            except ValueError:
                pass
        if end_year:
            try:
                ey = int(end_year)
                qs = qs.filter(year__lte=ey)
            except ValueError:
                pass
        if artist:
            qs = qs.filter(artist__icontains=artist)
        if author:
            qs = qs.filter(author__icontains=author)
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


class ReviewDeleteView(DeleteView):
    model = Review
    template_name = 'reviews/review_confirm_delete.html'
    success_url = reverse_lazy('reviews:list')
