from django.db import models
from django.utils.text import slugify

class Phone(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=200)
    price = models.IntegerField()
    image = models.URLField()
    release_date = models.DateField()
    lte_exists = models.BooleanField()
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        original_slug = self.slug
        counter = 1
        while Phone.objects.filter(slug=self.slug).exists() and Phone.objects.get(slug=self.slug).pk != self.pk:
            self.slug = f'{original_slug}-{counter}'
            counter += 1
        super().save(*args, **kwargs)
    def __str__(self):
        return self.name