from django.db import models


class ETLEvent(models.Model):
    event_id = models.CharField(max_length=64, primary_key=True)
    day = models.CharField(max_length=10)
    store = models.CharField(max_length=40)
    kind = models.CharField(max_length=12)
    channel = models.CharField(max_length=20)
    amount_cents = models.BigIntegerField()

    class Meta:
        managed = False
        db_table = "etl_events"
