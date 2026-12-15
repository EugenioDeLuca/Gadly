from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("tools", "0011_drosepathpass"),
    ]

    operations = [
        migrations.AddField(
            model_name="drosepathpass",
            name="expires_at",
            field=models.DateTimeField(blank=True, db_index=True, null=True),
        ),
        migrations.AlterField(
            model_name="drosepathpass",
            name="plan_id",
            field=models.CharField(default="prova", max_length=32),
        ),
    ]
