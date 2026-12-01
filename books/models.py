from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Book(models.Model):
    class Status(models.TextChoices):
        WANT = "want", "Want to read"
        READING = "reading", "Reading"
        DONE = "done", "Finished"

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="books")
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=120)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.WANT)
    rating = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        choices=[(i, f"{i} star{'s' if i > 1 else ''}") for i in range(1, 6)],
    )
    pages = models.PositiveIntegerField(null=True, blank=True, validators=[MinValueValidator(1)])
    notes = models.TextField(blank=True)
    finished_on = models.DateField(null=True, blank=True, editable=False)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated"]

    def __str__(self):
        return f"{self.title} by {self.author}"

    def get_absolute_url(self):
        return reverse("book-detail", kwargs={"pk": self.pk})

    def clean(self):
        # Runs for forms and the admin: only finished books can be rated.
        if self.rating and self.status != self.Status.DONE:
            raise ValidationError({"rating": "You can only rate a book once it is finished."})

    def save(self, *args, **kwargs):
        # Keep the finish date in sync with the status.
        if self.status == self.Status.DONE:
            if not self.finished_on:
                self.finished_on = timezone.localdate()
        else:
            self.finished_on = None
        super().save(*args, **kwargs)

    @property
    def stars(self):
        """Rating as text, e.g. 4 -> '★★★★☆'. Empty if the book is not rated."""
        if not self.rating:
            return ""
        return "★" * self.rating + "☆" * (5 - self.rating)
