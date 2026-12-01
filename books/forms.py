from django import forms

from .models import Book


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ["title", "author", "status", "rating", "pages", "notes"]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 5, "placeholder": "Thoughts, favourite quotes, who recommended it…"}),
            "pages": forms.NumberInput(attrs={"min": 1}),
        }
        help_texts = {"rating": "Only for finished books."}
