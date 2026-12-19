from django.db import models


class Book(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.TextField()
    author = models.TextField(null=True)
    publisher = models.TextField(null=True)
    year = models.TextField(null=True)
    language = models.TextField(null=True)
    extension = models.TextField(null=True)
    filesize = models.BigIntegerField(null=True)
    md5 = models.TextField(null=True)
    description = models.TextField(null=True)
    series = models.TextField(null=True)
    volume = models.TextField(null=True)
    edition = models.TextField(null=True)
    pages = models.TextField(null=True)

    class Meta:
        managed = False
        db_table = "books"
        ordering = ["title"]

    def __str__(self):
        return self.title