from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [("security", "0001_initial")]

    operations = [
        migrations.CreateModel(
            name="SecurityEventAudit",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("previous_status", models.CharField(choices=[("open", "Open"), ("reviewed", "Reviewed")], max_length=12)),
                ("new_status", models.CharField(choices=[("open", "Open"), ("reviewed", "Reviewed")], max_length=12)),
                ("note", models.CharField(blank=True, max_length=1000)),
                ("actor", models.CharField(default="shared_api_key", max_length=40)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("event", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="audit_entries", to="security.securityevent")),
            ],
            options={"ordering": ["created_at"]},
        ),
        migrations.AddIndex(
            model_name="securityeventaudit",
            index=models.Index(fields=["event", "created_at"], name="event_audit_timeline_idx"),
        ),
    ]
