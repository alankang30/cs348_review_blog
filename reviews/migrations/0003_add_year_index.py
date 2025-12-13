from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('reviews', '0002_review_photo'),
    ]

    operations = [
        # Create an index on the `year` column to speed up range queries.
        # Note: most database engines (SQLite, PostgreSQL) use a B-tree
        # implementation for the default indexes which function as a B+ tree
        # for range scans. Django's `AddIndex` will create the appropriate
        # index for the configured database backend.
        migrations.AddIndex(
            model_name='review',
            index=models.Index(fields=['year'], name='reviews_year_idx'),
        ),
    ]
