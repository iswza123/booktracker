from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from books.models import Book

DEMO_BOOKS = [
    ("The Pragmatic Programmer", "Andrew Hunt & David Thomas", "done", 5, 352, "Practical advice that still holds up."),
    ("Atomic Habits", "James Clear", "done", 4, 320, "Small changes add up. Loved the habit-stacking idea."),
    ("Deep Work", "Cal Newport", "reading", None, 296, ""),
    ("Clean Code", "Robert C. Martin", "reading", None, 464, "Reading one chapter a week."),
    ("The Hobbit", "J. R. R. Tolkien", "done", 5, 310, "A comfort read."),
    ("Sapiens", "Yuval Noah Harari", "want", None, 443, ""),
    ("Educated", "Tara Westover", "want", None, 352, "Recommended by a friend."),
    ("Dune", "Frank Herbert", "done", 4, 688, "Dense but worth it."),
    ("Thinking, Fast and Slow", "Daniel Kahneman", "want", None, 499, ""),
    ("The Alchemist", "Paulo Coelho", "done", 3, 208, ""),
]


class Command(BaseCommand):
    help = "Create a demo user (demo / demo12345) with sample books. For development only."

    def handle(self, *args, **options):
        user, created = get_user_model().objects.get_or_create(username="demo")
        if created:
            user.set_password("demo12345")
            user.save()

        if user.books.exists():
            self.stdout.write("Demo books already exist, nothing to do.")
            return

        for title, author, status, rating, pages, notes in DEMO_BOOKS:
            Book.objects.create(
                owner=user, title=title, author=author, status=status, rating=rating, pages=pages, notes=notes
            )
        self.stdout.write(self.style.SUCCESS("Created demo user 'demo' (password: demo12345) with sample books."))
