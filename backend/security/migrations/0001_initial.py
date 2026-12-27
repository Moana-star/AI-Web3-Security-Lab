import uuid
from django.db import migrations, models
class Migration(migrations.Migration):
    initial=True
    dependencies=[]
    operations=[migrations.CreateModel(name="SecurityEvent",fields=[
        ("id",models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False,serialize=False)),
        ("target",models.CharField(max_length=253)),
        ("event_type",models.CharField(max_length=48)),
        ("context",models.TextField(blank=True,max_length=1000)),
        ("severity",models.CharField(choices=[("low","Low"),("medium","Medium"),("high","High"),("critical","Critical")],max_length=12)),
        ("explanation",models.CharField(max_length=500)),
        ("status",models.CharField(choices=[("open","Open"),("reviewed","Reviewed")],default="open",max_length=12)),
        ("created_at",models.DateTimeField(auto_now_add=True)),
    ],options={"ordering":["-created_at"]}) ,migrations.AddIndex(model_name="securityevent",index=models.Index(fields=["severity","created_at"],name="security_severity_created_idx"))]
