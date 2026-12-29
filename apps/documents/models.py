from core.models.artifact import Artifact as AbstractArtifact
from django.db import models
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
# Create your models here.

from cases.policing_equity.content import CONTENT
from utils.icons import ICONS
from pathlib import Path
import uuid
from django.urls import reverse, reverse_lazy

#from tkinter.tix import TEXT
from datetime import datetime


class FileFormat(models.TextChoices):
    PDF = 'pdf', 'Portable Document Format'
    TXT = 'txt', 'Text'
    CSV = 'csv', 'Comma-Separated Values'
    DOCX = 'docx', 'Microsoft Word Document'
    XLSX = 'xlsx', 'Microsoft Excel Spreadsheet'
    PPTX = 'pptx', 'Microsoft PowerPoint Presentation'
    ZIP = 'zip', 'ZIP Archive'
    YML = 'yaml', 'Aint No Markup Language'
    XML = 'xml', 'Extensible Markup Language'
    HTML = 'html', 'Hypertext Markup Language'
    PY = 'py', 'Python'
    JS = 'js', 'JavaScript'
    CSS = 'css', 'Cascading Style Sheets'
    SCSS = 'scss', 'Sassy CSS'
    JSON = 'json', 'JavaScript Object Notation'
    PAGES = 'pages', 'Apple Pages Document'
    NUMBERS = 'numbers', 'Apple Numbers Spreadsheet'
    KEY = 'key', 'Apple Keynote Presentation'

    @classmethod
    def get_all_formats(cls):
        return [choice.value for choice in cls]
    
def get_upload_path(self, filename):
    model_name = self.__class__.__name__.lower()
    return f"{model_name}s/{self.kind or 'other'}/{filename}"



class Document(AbstractArtifact):
    """
    A model representing business documents. 
    """
    class Meta:
        verbose_name = "Document"
        verbose_name_plural = "Documents"
        ordering = ['-created_at']


    class Kind(models.TextChoices):
        OTHER = 'other', 'Other'
        DATA = 'data', 'Data'
        CONTENT = 'content', 'Content'
        REPORT = 'report', 'Report'
        INVOICE = 'invoice', 'Invoice'
        CONTRACT = 'contract', 'Contract'
        PRESENTATION = 'presentation', 'Presentation'
        SPREADSHEET = 'spreadsheet', 'Spreadsheet'
        MARKUP = 'markup', 'Markup'
        SPECS = 'specification', 'Specification'
        DOCS = 'documentation', 'Documentation'
        ESSAY = 'essay', 'Essay'
        ARTICLE = 'article', 'Article'
        BOOK = 'book', 'Book'
        THESIS = 'thesis', 'Thesis'
        MANUAL = 'manual', 'Manual'
        GUIDE = 'guide', 'Guide'
        WHITEPAPER = 'whitepaper', 'Whitepaper'
        PROTOCOL = 'protocol', 'Protocol'
        CHEATSHEET = 'cheatsheet', 'Cheatsheet'
        LETTER = 'letter', 'Letter'
        ABSTRACT = 'abstract', 'Abstract'


    kind = models.CharField(
        max_length=50,
        choices=Kind.choices,
        default=Kind.OTHER,
        help_text="The kind of document."
    )
    file = models.FileField(
        upload_to=get_upload_path,
        null=True,
        blank=True,
        help_text="The file associated with the document."
    )
    format = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        choices=FileFormat.choices,
    )
    title = models.CharField(
        max_length=255,
        help_text="The title of the document.",
        null=True,
        blank=True,
    )
    summary = models.TextField(
        null=True,
        blank=True,
        help_text="A brief summary or description of the document."
    )
    
    source = models.URLField(
        null=True,
        blank=True,
        help_text="The source URL of the document, if applicable."
    )
    icon = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        choices=ICONS,
        help_text="An optional icon representing the document."
    )

    def __str__(self):
        return self.title or self.name or f"Document {self.id}"


    def get_absolute_url(self):
        return reverse_lazy('documents:detail', kwargs={'pk': self.pk})

    def get_download_url(self):
        if self.file:
            return reverse_lazy('documents:download', kwargs={'pk': self.pk})
        return None

    def get_delete_url(self):
        if self.pk:
            return reverse_lazy('documents:delete', kwargs={'pk': self.pk})
        return None

    def get_list_url(self):
        return reverse_lazy('documents:list')

    def get_update_url(self):
        if self.pk:
            return reverse_lazy('documents:update', kwargs={'pk': self.pk})
        return None

    def get_file_url(self):
        if self.file:
            return self.file.url
        return None

    def save(self, *args, **kwargs):
        if self.file:
            ext = Path(self.file.name).suffix.lower().lstrip(".")
            if ext in FileFormat.get_all_formats():
                self.format = ext
                self.icon = f"filetype-{ext}"  # Example: bi-filetype-pdf for PDF files
            elif not self.format:
                raise ValueError(f"Unsupported file format: {ext}")
        super().save(*args, **kwargs)

class Attachment(models.Model):

    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name='attachments'
    )
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    object_id = models.PositiveIntegerField(
        null=True,
        blank=True
    )
    content_object = GenericForeignKey('content_type', 'object_id')

    def __str__(self):
        return f"Attachment {self.id} for Document {self.document.id}"
