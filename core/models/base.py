from xml.parsers.expat import model

from django.db import models
from django.utils import timezone
from datetime import timedelta
from django.urls import reverse
from django.contrib.contenttypes.models import ContentType
from django.db.models.deletion import CASCADE
from django.db.models import ForeignKey, OneToOneField, ManyToManyField
from django.db.models.fields.reverse_related import ManyToOneRel, OneToOneRel, ManyToManyRel

from pprint import pprint as pp
import uuid

class GenericContentTypeURLMixin:
    """
    Adds generic CRUD URLs based on this instance's ContentType.
    Works for any Django model.
    """

    def _ct_parts(self, for_concrete_model=False):
        ct = ContentType.objects.get_for_model(
            self,
            for_concrete_model=for_concrete_model
        )
        return ct.app_label, ct.model

    def get_content_type(self, for_concrete_model=False):
        ct = ContentType.objects.get_for_model(
            self,
            for_concrete_model=for_concrete_model
        )
        return ct

    def get_detail_url(self):
        app, component = self._ct_parts(for_concrete_model=False)
        return reverse("detail", kwargs={
            "app": app,
            "component": component,
            "object_id": self.pk,
        })

    def get_edit_url(self):
        app, component = self._ct_parts(for_concrete_model=False)
        return reverse("edit", kwargs={
            "app": app,
            "component": component,
            "object_id": self.pk,
        })

    def get_delete_url(self):
        app, component = self._ct_parts(for_concrete_model=False)
        return reverse("delete", kwargs={
            "app": app,
            "component": component,
            "object_id": self.pk,
        })

    @classmethod
    def get_create_url(cls):
        ct = ContentType.objects.get_for_model(cls, for_concrete_model=False)
        return reverse("create", kwargs={
            "app": ct.app_label,
            "component": ct.model,
        })

class BaseModel(GenericContentTypeURLMixin, models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)


    def __str__(self):
        return self.name if hasattr(self, 'name') and self.name else f"{self.__class__.__name__} (ID: {self.id})"

    def details(self) -> dict:
        """
        Returns a dictionary of the model's fields and their values.
        """
        return {
            field.name: str(
                getattr(self, f"get_{field.name}_display")()
                if field.choices
                else getattr(self, str(field.name))
                )
            for field in self._meta.fields
            }

    def info(self):
        """
        Returns info string of the model's fields and their values.
        """
        details = self.details()
        info_str = f"{self.__class__.__name__} (ID: {self.id})\n"
        for field_name, value in details.items():
            info_str += f"  {field_name}: {value}\n"
        return info_str

    def pretty_print(self):
        """
        Prints the model's info to the console.
        """
        pp(self.info())
        
    @property
    def created_recently(self) -> bool:
        if not self.created_at:
            return False
        return timezone.now() - self.created_at < timedelta(minutes=1)
    
    @classmethod
    def get_mt_child_relations(cls):
        children = []

        for rel in cls._meta.related_objects:
            if rel.one_to_one and rel.parent_link:
                children.append(rel)

        return children

    @classmethod
    def uses_multi_table_inheritance(cls):
        return bool(cls._meta.parents)

    @classmethod
    def get_all_model_fields(cls):
        for field in cls._meta.get_fields():
            print(f"Field: {field.name}")
            print(f"  Type: {field.get_internal_type()}")
            print(f"  Many-to-one: {field.many_to_one}")
            print(f"  One-to-many: {field.one_to_many}")
            print(f"  One-to-one: {field.one_to_one}")
            print(f"  Many-to-many: {field.many_to_many}")



    @classmethod
    def get_model_relationships(cls):
        """Get all relationship fields from a model."""
        relationships = {
            'foreign_keys': [],
            'one_to_one': [],
            'many_to_many': [],
        }
    
        for field in cls._meta.get_fields():
            if isinstance(field, ForeignKey):
                relationships['foreign_keys'].append({
                    'name': field.name,
                    'to': field.remote_field.model.__name__,
                    'on_delete': field.remote_field.on_delete.__name__,
                })
            elif isinstance(field, OneToOneField):
                relationships['one_to_one'].append({
                    'name': field.name,
                    'to': field.remote_field.model.__name__,
                    'on_delete': field.remote_field.on_delete.__name__,
                })
            elif isinstance(field, ManyToManyField):
                relationships['many_to_many'].append({
                    'name': field.name,
                    'to': field.remote_field.model.__name__,
                })
        
        return relationships

    @classmethod
    def get_reverse_relationships(cls):
        """Get reverse relationships pointing TO this model."""
        reverse_rels = {
            'reverse_foreign_keys': [],      # Reverse of ForeignKey
            'reverse_one_to_one': [],         # Reverse of OneToOneField
            'reverse_many_to_many': [],       # Reverse of ManyToManyField
        }
        
        for field in cls._meta.get_fields():
            if isinstance(field, models.ManyToOneRel):  # Reverse ForeignKey
                reverse_rels['reverse_foreign_keys'].append({
                    'accessor_name': field.name,
                    'related_model': field.related_model.__name__,
                    'field_name': field.field.name,
                })
            elif isinstance(field, models.OneToOneRel):  # Reverse OneToOne
                reverse_rels['reverse_one_to_one'].append({
                    'accessor_name': field.name,
                    'related_model': field.related_model.__name__,
                })
            elif isinstance(field, models.ManyToManyRel):  # Reverse M2M
                reverse_rels['reverse_many_to_many'].append({
                    'accessor_name': field.name,
                    'related_model': field.related_model.__name__,
                })
        
        return reverse_rels


    def get_all_instance_relationships(self):
        """Get all related instances from a model instance."""
        instance = self
        relationships = {
            'foreign_keys': {},
            'one_to_one': {},
            'many_to_many': {},
            'reverse_foreign_keys': {},
            'reverse_one_to_one': {},
            'reverse_many_to_many': {},
        }
        
        model = instance.__class__
        
        for field in model._meta.get_fields():
            # Forward ForeignKey
            if isinstance(field, ForeignKey):
                try:
                    related_obj = getattr(instance, field.name)
                    relationships['foreign_keys'][field.name] = {
                        'object': related_obj,
                        'model': field.remote_field.model.__name__,
                        'id': related_obj.id if related_obj else None,
                    }
                except Exception as e:
                    relationships['foreign_keys'][field.name] = None
            
            # Forward OneToOne
            elif isinstance(field, OneToOneField):
                try:
                    related_obj = getattr(instance, field.name)
                    relationships['one_to_one'][field.name] = {
                        'object': related_obj,
                        'model': field.remote_field.model.__name__,
                        'id': related_obj.id if related_obj else None,
                    }
                except Exception as e:
                    relationships['one_to_one'][field.name] = None
            
            # Forward ManyToMany
            elif isinstance(field, ManyToManyField):
                related_objs = getattr(instance, field.name).all()
                relationships['many_to_many'][field.name] = {
                    'objects': list(related_objs),
                    'model': field.remote_field.model.__name__,
                    'count': related_objs.count(),
                    'ids': [obj.id for obj in related_objs],
                }
            
            # Reverse ForeignKey (ManyToOneRel)
            elif isinstance(field, ManyToOneRel):
                accessor_name = field.name
                try:
                    manager = getattr(instance, accessor_name)
                    related_objs = manager.all()
                    relationships['reverse_foreign_keys'][accessor_name] = {
                        'objects': list(related_objs),
                        'model': field.related_model.__name__,
                        'count': related_objs.count(),
                        'ids': [obj.id for obj in related_objs],
                    }
                except Exception as e:
                    relationships['reverse_foreign_keys'][accessor_name] = None
            
            # Reverse OneToOne (OneToOneRel)
            elif isinstance(field, OneToOneRel):
                accessor_name = field.name
                try:
                    related_obj = getattr(instance, accessor_name)
                    relationships['reverse_one_to_one'][accessor_name] = {
                        'object': related_obj,
                        'model': field.related_model.__name__,
                        'id': related_obj.id,
                    }
                except Exception as e:
                    relationships['reverse_one_to_one'][accessor_name] = None
            
            # Reverse ManyToMany (ManyToManyRel)
            elif isinstance(field, ManyToManyRel):
                accessor_name = field.name
                try:
                    manager = getattr(instance, accessor_name)
                    related_objs = manager.all()
                    relationships['reverse_many_to_many'][accessor_name] = {
                        'objects': list(related_objs),
                        'model': field.related_model.__name__,
                        'count': related_objs.count(),
                        'ids': [obj.id for obj in related_objs],
                    }
                except Exception as e:
                    relationships['reverse_many_to_many'][accessor_name] = None
        
        return relationships

    def get_parent_foreign_keys(self):
        """Get all ForeignKey fields where this instance is the child (points to a parent)."""
        parents = {}
        for field in self._meta.get_fields():
            if isinstance(field, ForeignKey):
                related_obj = getattr(self, field.name, None)
                parents[field.name] = {
                    'object': related_obj,
                    'model': field.remote_field.model.__name__,
                    'id': related_obj.pk if related_obj else None,
                }
        return parents

    def get_cascade_parent_foreign_keys(self):
        """Get all ForeignKey fields where this instance is the child and on_delete=CASCADE."""
        parents = {}
        for field in self._meta.get_fields():
            if isinstance(field, ForeignKey) and field.remote_field.on_delete is CASCADE:
                related_obj = getattr(self, field.name, None)
                parents[field.name] = {
                    'object': related_obj,
                    'model': field.remote_field.model.__name__,
                    'id': related_obj.pk if related_obj else None,
                }
        return parents



