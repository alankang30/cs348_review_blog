from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('reviews', '0004_add_lock_fields'),
    ]

    operations = [
        migrations.AddField(
            model_name='review',
            name='locked_session',
            field=models.CharField(blank=True, max_length=40, null=True),
        ),
    ]
