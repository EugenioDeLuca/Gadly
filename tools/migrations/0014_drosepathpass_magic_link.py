from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("tools", "0013_drosepathpass_stripe"),
    ]

    operations = [
        migrations.AddField(
            model_name="drosepathpass",
            name="login_token",
            field=models.CharField(blank=True, db_index=True, default="", max_length=64),
        ),
        migrations.AddField(
            model_name="drosepathpass",
            name="login_token_expires_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
