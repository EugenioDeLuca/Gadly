from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("tools", "0012_drosepathpass_expires_at"),
    ]

    operations = [
        migrations.AddField(
            model_name="drosepathpass",
            name="paid_at",
            field=models.DateTimeField(blank=True, db_index=True, null=True),
        ),
        migrations.AddField(
            model_name="drosepathpass",
            name="stripe_checkout_session_id",
            field=models.CharField(blank=True, db_index=True, default="", max_length=255),
        ),
        migrations.AddField(
            model_name="drosepathpass",
            name="stripe_payment_intent",
            field=models.CharField(blank=True, default="", max_length=255),
        ),
    ]
