from django.db import models

# Create your models here.
from core.models.base import BaseModel


class Unit(models.TextChoices):
    meter = 'm', 'Meter'
    kilogram = 'kg', 'Kilogram'
    second = 's', 'Second'
    ampere = 'A', 'Ampere'
    kelvin = 'K', 'Kelvin'
    mole = 'mol', 'Mole'
    candela = 'cd', 'Candela'
    
class Purpose(models.TextChoices):
        
    CLASSIFICATION = 'classification', 'Classification'
    REGRESSION = 'regression', 'Regression'
    CLUSTERING = 'clustering', 'Clustering'
    RECONSTRUCTION = 'reconstruction', 'Reconstruction'
    REINFORCEMENT = 'reinforcement', 'Reinforcement Learning'
    VISION = 'vision', 'Computer Vision'
    LANGUAGE = 'language', 'Natural Language Processing'
    GENERATION = 'generation', 'Generative AI'
    ANOMALY = 'anomaly', 'Anomaly Detection'
    MULTI_TASK = 'multi_task', 'Multi-Task Learning'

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


class Metric(BaseModel):

    class Meta:
            verbose_name = 'Metric'
            verbose_name_plural = 'Metrics'

    class Kind(models.TextChoices):
        SUCCESS = 'success', 'Success Metric'
        RESULT = 'result', 'Key Result'
        ACCEPT = 'accept', 'Acceptance Criteria'
        KPI = 'kpi', 'Key Performance Indicator'
        ERROR = 'error', 'Error Metric'
        THRESHOLD = 'threshold', 'Threshold'
        PERFORMANCE = 'performance', 'Performance Metric'
        RANKING = 'ranking', 'Ranking Metric'
        
    name = models.CharField(max_length=255, unique=True)
    kind = models.CharField(max_length=50, choices=Kind.choices, null=True, blank=True)
    purpose = models.CharField(max_length=50, choices=Purpose.choices, null=True, blank=True)
    abbreviation = models.CharField(max_length=50, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    dimension = models.CharField(
            max_length=255,
            null=True,
            blank=True,
            help_text="The dimension or aspect of the metric."
        )
    unit = models.CharField(
        max_length=50,
        choices=Unit.choices,
        null=True,
        blank=True
        )
    symbol = models.CharField(
        max_length=10,
        choices=GreekAlphabet.choices,
        null=True, blank=True,
        help_text="The symbol representing the metric, e.g., 'α', 'β', 'γ'"
    )
    formula = models.CharField(max_length=255, null=True, blank=True)
    # Extra kwargs passed when instantiating/calling the metric (e.g. {"threshold": 0.5})
    params = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return self.name
