from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Book

User = get_user_model()


def make_book(owner, **kwargs):
    defaults = {"title": "Dune", "author": "Frank Herbert"}
    defaults.update(kwargs)
    return Book.objects.create(owner=owner, **defaults)


class BookModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("reader", password="pass12345")

    def test_finishing_a_book_sets_the_finish_date(self):
        book = make_book(self.user, status=Book.Status.DONE)
        self.assertEqual(book.finished_on, timezone.localdate())

    def test_moving_back_to_reading_clears_the_finish_date(self):
        book = make_book(self.user, status=Book.Status.DONE)
        book.status = Book.Status.READING
        book.save()
        self.assertIsNone(book.finished_on)

    def test_cannot_rate_an_unfinished_book(self):
        book = Book(owner=self.user, title="X", author="Y", status=Book.Status.READING, rating=4)
        with self.assertRaises(ValidationError):
            book.full_clean()

    def test_stars_display(self):
        self.assertEqual(make_book(self.user, status="done", rating=4).stars, "★★★★☆")
        self.assertEqual(make_book(self.user).stars, "")


class BookViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("reader", password="pass12345")
        self.other = User.objects.create_user("other", password="pass12345")
        self.client.login(username="reader", password="pass12345")

    def test_list_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse("book-list"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('book-list')}")

    def test_list_only_shows_own_books(self):
        make_book(self.user, title="Mine")
        make_book(self.other, title="Theirs")
        response = self.client.get(reverse("book-list"))
        self.assertContains(response, "Mine")
        self.assertNotContains(response, "Theirs")

    def test_search_filters_by_title_or_author(self):
        make_book(self.user, title="Dune", author="Frank Herbert")
        make_book(self.user, title="The Hobbit", author="Tolkien")
        response = self.client.get(reverse("book-list"), {"q": "tolkien"})
        self.assertContains(response, "The Hobbit")
        self.assertNotContains(response, "Dune")

    def test_status_filter(self):
        make_book(self.user, title="Finished One", status="done")
        make_book(self.user, title="Planned One", status="want")
        response = self.client.get(reverse("book-list"), {"status": "done"})
        self.assertContains(response, "Finished One")
        self.assertNotContains(response, "Planned One")

    def test_dashboard_stats(self):
        make_book(self.user, status="done", rating=4, pages=100)
        make_book(self.user, status="done", rating=5, pages=200)
        make_book(self.user, status="reading")
        stats = self.client.get(reverse("book-list")).context["stats"]
        self.assertEqual(stats["total"], 3)
        self.assertEqual(stats["done"], 2)
        self.assertEqual(stats["average_rating"], 4.5)
        self.assertEqual(stats["pages_read"], 300)

    def test_create_assigns_the_logged_in_owner(self):
        response = self.client.post(
            reverse("book-create"), {"title": "Emma", "author": "Jane Austen", "status": "want"}
        )
        book = Book.objects.get(title="Emma")
        self.assertEqual(book.owner, self.user)
        self.assertRedirects(response, book.get_absolute_url())

    def test_create_rejects_rating_on_unfinished_book(self):
        response = self.client.post(
            reverse("book-create"), {"title": "Emma", "author": "Jane Austen", "status": "reading", "rating": 5}
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Book.objects.filter(title="Emma").exists())

    def test_cannot_view_edit_or_delete_someone_elses_book(self):
        book = make_book(self.other)
        for name in ("book-detail", "book-update", "book-delete"):
            response = self.client.get(reverse(name, kwargs={"pk": book.pk}))
            self.assertEqual(response.status_code, 404, name)
        self.client.post(reverse("book-delete", kwargs={"pk": book.pk}))
        self.assertTrue(Book.objects.filter(pk=book.pk).exists())

    def test_delete_own_book(self):
        book = make_book(self.user)
        response = self.client.post(reverse("book-delete", kwargs={"pk": book.pk}))
        self.assertRedirects(response, reverse("book-list"))
        self.assertFalse(Book.objects.filter(pk=book.pk).exists())
