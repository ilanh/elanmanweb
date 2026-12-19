from django.conf import settings
from django.contrib import admin
from django.urls import include, path

from extender.views import HomeView, hello
from runnow.views import AnswerWizard, FORMS

urlpatterns = [
    path('', HomeView.as_view(), name='index'),
    path('admin/', admin.site.urls),
    path('accounts/', include('allauth.urls')),
    path('dev/', include('extender.urls')),
    path('start/', AnswerWizard.as_view(FORMS)),
    path('api/hello/', hello, name='hello'),
    path('contrib/', include('enhancer.urls')),
]

if settings.DEBUG and 'debug_toolbar' in settings.INSTALLED_APPS:
    from debug_toolbar.toolbar import debug_toolbar_urls

    urlpatterns += debug_toolbar_urls()
