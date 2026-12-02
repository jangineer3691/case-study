from django_components import Component


class AbstractComponent(Component):

    

    html_tag: str = "div"
    bootstrap_tag: str = "container"

    html_reference: str = f"https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/{html_tag}"
    bootstrap_reference: str = f"https://getbootstrap.com/docs/5.3/{bootstrap_tag}"
    
    class Meta:
        abstract = True
        stereotype: str = "component"
        verbose_name: str = "Component"
        verbose_name_plural: str = "Components"
        icon: str = "component"

    @property
    def _meta(self):
        return getattr(self, 'Meta')

    def html_reference(self):
        return f"<{self.html_tag} class='{self.bootstrap_tag}'>"

    @classmethod
    def stereotype(cls):
        return getattr(cls, 'Meta').stereotype

class Atom(AbstractComponent):
    """
    Base class for all atomic components.
    Atomic Components are HTML elements objectified as reusable components.
    """
    class Meta:
        abstract = True
        verbose_name = "Atom"
        verbose_name_plural = "Atoms"
        icon = "atom"
        stereotype = "Atom"


class Molecule(AbstractComponent):
    """
    Base class for all molecular components.
    Molecular Components are composed of multiple atomic components.
    """

    class Meta:
        abstract = True
        verbose_name = "Molecule"
        verbose_name_plural = "Molecules"
        icon = "molecule"
        stereotype = "Molecule"


class Organism(AbstractComponent):
    """
    Base class for all organism components.
    Organism Components are composed of multiple molecular components.
    """


    class Meta:
        abstract = True
        verbose_name = "Organism"
        verbose_name_plural = "Organisms"
        icon = "organism"
        stereotype = "Organism"
