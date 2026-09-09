from django.core.validators import URLValidator
from django.conf import settings
from django.db import models
class ExternalSource(models.Model):
 TYPES=[("rss","RSS"),("atom","Atom")]; name=models.CharField(max_length=160); url=models.URLField(); feed_url=models.URLField(); source_type=models.CharField(max_length=10,choices=TYPES); is_active=models.BooleanField(default=True); last_fetched_at=models.DateTimeField(null=True,blank=True); created_at=models.DateTimeField(auto_now_add=True); updated_at=models.DateTimeField(auto_now=True)
class ImportedMaterial(models.Model):
 STATUSES=[(x,x.title()) for x in ["fetched","previewed","approved","rejected","imported","failed"]]; external_source=models.ForeignKey(ExternalSource,on_delete=models.PROTECT,related_name="imports"); external_id=models.CharField(max_length=255); title=models.CharField(max_length=255); url=models.URLField(); published_at=models.DateTimeField(null=True,blank=True); raw_data=models.JSONField(default=dict); status=models.CharField(max_length=20,choices=STATUSES,default="fetched"); imported_at=models.DateTimeField(null=True,blank=True); material=models.OneToOneField("materials.Material",null=True,blank=True,on_delete=models.SET_NULL,related_name="import_record"); error_message=models.CharField(max_length=500,blank=True)
 class Meta: constraints=[models.UniqueConstraint(fields=["external_source","external_id"],name="unique_external_item")]
