# Django ORM Guide

## N+1 Query Problem
Bad:
for author in Author.objects.all():
    print(author.books.all())  # N queries!

Good:
authors = Author.objects.prefetch_related('books')
for author in authors:
    print(author.books.all())  # 2 queries total

## Select Related
Use for ForeignKey:
Book.objects.select_related('author')

## Aggregation
from django.db.models import Count, Avg
Book.objects.aggregate(avg_rating=Avg('rating'))
