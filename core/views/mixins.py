

from core.navigation import NAVIGATION


class NavigationMixIn:
    navigation = NAVIGATION
    extra_context = {"navigation": navigation}

    def get_navigation(self):
        return self.navigation


class PageMixIn(NavigationMixIn):
    title:str = ""
    subtitle:str = ""
    page_title:str = ""
    color:int = 0
    icon:str = ""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = self.title if self.title and self.title != "" else None
        context["page_title"] = self.page_title if self.page_title and self.page_title != "" else None
        context["color"] = self.color
        context["icon"] = self.icon if self.icon and self.icon != "" else None
        context["subtitle"] = self.subtitle if self.subtitle and self.subtitle != "" else None
        return context