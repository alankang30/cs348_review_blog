from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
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
        year = self.request.GET.get('year')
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
        if year:
            try:
                y = int(year)
                qs = qs.filter(year=y)
            except ValueError:
                pass
        if artist:
            qs = qs.filter(artist__icontains=artist)
        if author:
            qs = qs.filter(author__icontains=author)
        return qs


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
