from django.db import models

# Create your models here.
from core.models.base import BaseModel
from django.db import models

from utils.icons import ICONS

from django.urls import reverse

class GreekAlphabet(models.TextChoices):
    alpha = 'α', 'Alpha'
    beta = 'β', 'Beta'
    gamma = 'γ', 'Gamma'
    delta = 'δ', 'Delta'
    epsilon = 'ε', 'Epsilon'
    zeta = 'ζ', 'Zeta'
    eta = 'η', 'Eta'
    theta = 'θ', 'Theta'
    iota = 'ι', 'Iota'
    kappa = 'κ', 'Kappa'
    lambda_ = 'λ', 'Lambda'
    mu = 'μ', 'Mu'
    nu = 'ν', 'Nu'
    xi = 'ξ', 'Xi'
    omicron = 'ο', 'Omicron'
    pi = 'π', 'Pi'
    rho = 'ρ', 'Rho'
    sigma = 'σ', 'Sigma'
    tau = 'τ', 'Tau'
    upsilon = 'υ', 'Upsilon'
    phi = 'φ', 'Phi'
    chi = 'χ', 'Chi'
    psi = 'ψ', 'Psi'
    omega = 'ω', 'Omega'

    # Uppercase
    ALPHA = 'Α', 'Alpha (Uppercase)'
    BETA = 'Β', 'Beta (Uppercase)'
    GAMMA = 'Γ', 'Gamma (Uppercase)'
    DELTA = 'Δ', 'Delta (Uppercase)'
    EPSILON = 'Ε', 'Epsilon (Uppercase)'
    ZETA = 'Ζ', 'Zeta (Uppercase)'
    ETA = 'Η', 'Eta (Uppercase)'
    THETA = 'Θ', 'Theta (Uppercase)'
    IOTA = 'Ι', 'Iota (Uppercase)'
    KAPPA = 'Κ', 'Kappa (Uppercase)'
    LAMBDA = 'Λ', 'Lambda (Uppercase)'
    MU = 'Μ', 'Mu (Uppercase)'
    NU = 'Ν', 'Nu (Uppercase)'
    XI = 'Ξ', 'Xi (Uppercase)'
    OMICRON = 'Ο', 'Omicron (Uppercase)'
    PI = 'Π', 'Pi (Uppercase)'
    RHO = 'Ρ', 'Rho (Uppercase)'
    SIGMA = 'Σ', 'Sigma (Uppercase)'
    TAU = 'Τ', 'Tau (Uppercase)'
    UPSILON = 'Υ', 'Upsilon (Uppercase)'
    PHI = 'Φ', 'Phi (Uppercase)'
    CHI = 'Χ', 'Chi (Uppercase)'
    PSI = 'Ψ', 'Psi (Uppercase)'
    OMEGA = 'Ω', 'Omega (Uppercase)'

class Term(BaseModel):

    class Meta:
        verbose_name = 'Term'
        verbose_name_plural = 'Terms'
        ordering = ['name']


    name = models.CharField(max_length=255)
    alias = models.CharField(max_length=255, null=True, blank=True)
    abbreviation = models.CharField(max_length=50, null=True, blank=True)
    definition = models.TextField(null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    symbol = models.CharField(max_length=50, choices=GreekAlphabet.choices, null=True, blank=True)
    icon = models.CharField(max_length=50, choices=ICONS, null=True, blank=True)
    reference = models.URLField(null=True, blank=True, help_text="A reference URL for the glossary.")
    category = models.CharField(max_length=50, null=True, blank=True)
    domain = models.CharField(max_length=50, null=True, blank=True)


    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('terms:detail', kwargs={'pk': self.pk})

    def get_update_url(self):
        return reverse('terms:update', kwargs={'pk': self.pk})

    def get_delete_url(self):
        return reverse('terms:delete', kwargs={'pk': self.pk})

    def get_list_url(self):
        return reverse('terms:list')


    def save(self, *args, **kwargs):
        if not self.icon:
            self.icon = 'word'
        super().save(*args, **kwargs)