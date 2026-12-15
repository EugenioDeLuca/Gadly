from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("tools", "0010_auth_throttle"),
    ]

    operations = [
        migrations.CreateModel(
            name="DrosePathPass",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("email", models.EmailField(db_index=True, max_length=254)),
                ("plan_id", models.CharField(default="completo", max_length=32)),
                ("access_token", models.CharField(blank=True, max_length=64, unique=True)),
                ("doors_done", models.JSONField(blank=True, default=list)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "verbose_name_plural": "Drose path passes",
                "ordering": ("-updated_at",),
            },
        ),
    ]
