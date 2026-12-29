from django.db import models

# Create your models here.

from core.models.usecase import Usecase as AbstractUsecase
from core.models.actor import Actor as AbstractActor
from core.models.relationship import Relationship as AbstractRelationship

from utils.icons import ICONS



class Usecase(AbstractUsecase):
    class Meta:
        verbose_name = "Usecase"
        verbose_name_plural = "Usecases"


    process = models.OneToOneField(
        'processes.Process',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='usecase'
    )

    label = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        unique=True,
        help_text="Unique label for the usecase."
    )

    icon = models.CharField(
        max_length=255,
        choices=ICONS,
        null=True,
        blank=True
    )
    reference = models.URLField(
        null=True,
        blank=True,
        help_text="The reference URL for the usecase context, if applicable."
    )


class Actor(AbstractActor):
    class Meta:
        verbose_name = "Actor"
        verbose_name_plural = "Actors"

    icon = models.CharField(
        max_length=255,
        choices=ICONS,
        default='person',
        null=True,
        blank=True
    )

    def save(self, *args, **kwargs):
        if not self.icon:
            if self.organization:
                self.icon = 'building'
            else:
                self.icon = 'person'
        super().save(*args, **kwargs)


class Interaction(AbstractRelationship):
    class Meta:
        verbose_name = "Interaction"
        verbose_name_plural = "Interactions"


    actor = models.ForeignKey(
        'usecases.Actor',
        on_delete=models.CASCADE,
        related_name='interactions'
    )

    usecase = models.ForeignKey(
        'usecases.Usecase',
        on_delete=models.CASCADE,
        related_name='interactions'
    )

    @property
    def source(self):
        return self.actor

    @property
    def target(self):
        return self.usecase