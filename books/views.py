from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Avg, Count, F, Q, Sum
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import BookForm
from .models import Book


class OwnBooksMixin(LoginRequiredMixin):
    """Only ever expose the logged-in user's own books (others return 404)."""

    def get_queryset(self):
        return Book.objects.filter(owner=self.request.user)


class BookListView(OwnBooksMixin, ListView):
    paginate_by = 9
    context_object_name = "books"

    SORTS = {
        "recent": ("-updated",),
        "title": ("title",),
        "rating": (F("rating").desc(nulls_last=True), "title"),
    }

    def get_queryset(self):
        books = super().get_queryset()

        q = self.request.GET.get("q", "").strip()
        if q:
            books = books.filter(Q(title__icontains=q) | Q(author__icontains=q))

        status = self.request.GET.get("status", "")
        if status in Book.Status.values:
            books = books.filter(status=status)

        sort = self.request.GET.get("sort", "recent")
        return books.order_by(*self.SORTS.get(sort, self.SORTS["recent"]))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Dashboard numbers cover all of the user's books, not just the filtered page.
        stats = super().get_queryset().aggregate(
            total=Count("id"),
            want=Count("id", filter=Q(status=Book.Status.WANT)),
            reading=Count("id", filter=Q(status=Book.Status.READING)),
            done=Count("id", filter=Q(status=Book.Status.DONE)),
            average_rating=Avg("rating"),
            pages_read=Sum("pages", filter=Q(status=Book.Status.DONE)),
        )
        stats["pages_read"] = stats["pages_read"] or 0
        if stats["average_rating"] is not None:
            stats["average_rating"] = round(stats["average_rating"], 1)

        # Keep the search and filters in the pagination links.
        params = self.request.GET.copy()
        params.pop("page", None)

        context.update(
            stats=stats,
            q=self.request.GET.get("q", ""),
            current_status=self.request.GET.get("status", ""),
            current_sort=self.request.GET.get("sort", "recent"),
            statuses=Book.Status.choices,
            querystring=params.urlencode(),
        )
        return context


class BookDetailView(OwnBooksMixin, DetailView):
    pass


class BookCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Book
    form_class = BookForm
    success_message = "Book added."

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class BookUpdateView(OwnBooksMixin, SuccessMessageMixin, UpdateView):
    form_class = BookForm
    success_message = "Changes saved."


class BookDeleteView(OwnBooksMixin, DeleteView):
    success_url = reverse_lazy("book-list")

    def form_valid(self, form):
        messages.success(self.request, f"Deleted \u201c{self.object.title}\u201d.")
        return super().form_valid(form)
