from django.shortcuts import render


from django.views.generic import TemplateView
from django.contrib import messages

from core.views.mixins import PageMixIn

from pprint import pprint as pp
# Create your views here.
from .content import CONTENT

class IndexView(PageMixIn, TemplateView):
    template_name = "content.html"
    title = 'Usecase'
    page_title = "Usecase | Transparency in Policing Equity"
    color = 1
    icon = 'bullseye'
    content = CONTENT
    external_link = "https://policingequity.org"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = self.title
        context['sections'] = self.content['sections']
        context['content'] = self.content
        context['external_link'] = self.external_link


        messages.info(self.request, f"Welcome to Usecase!")

        pp(context)
        return context