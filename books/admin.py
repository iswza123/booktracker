from django.contrib import admin

from .models import Book


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "owner", "status", "rating", "finished_on")
    list_filter = ("status", "rating")
    search_fields = ("title", "author", "owner__username")
