from django.db import migrations, models
from django.conf import settings


class Migration(migrations.Migration):

    dependencies = [
        ('reviews', '0003_add_year_index'),
    ]

    operations = [
        migrations.AddField(
            model_name='review',
            name='locked_by',
            field=models.ForeignKey(blank=True, null=True, on_delete=models.SET_NULL, related_name='locked_reviews', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AddField(
            model_name='review',
            name='locked_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
