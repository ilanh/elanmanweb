"""Smoke tests: every page renders for a logged-in user, and the main write paths work."""

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from enhancer.models import PublicContrib
from extender.models import (
    ApiObject, ApiSectionObject, ApiSubObject, ApiValueObject,
    ConfigSectionObject, ConfigSubObject, ConfigValueObject,
    LogicalGroupObject, RoleObject, RoleTaskObject, RoleTemplateObject,
)

# (url name stem, model, extra fields) in dependency order
EXTENDER = [
    ('role', RoleObject, {}),
    ('logicalgroup', LogicalGroupObject, {}),
    ('configsection', ConfigSectionObject, {}),
    ('roletask', RoleTaskObject, {'role': 'role'}),
    ('roletemplate', RoleTemplateObject, {'role': 'role'}),
    ('configsub', ConfigSubObject, {'section': 'configsection'}),
    ('configvalue', ConfigValueObject, {'subobject': 'configsub'}),
    ('api', ApiObject, {}),
    ('apisection', ApiSectionObject, {'api': 'api'}),
    ('apisub', ApiSubObject, {'section': 'apisection'}),
    ('apivalue', ApiValueObject, {'subobject': 'apisub'}),
]


class SmokeTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user('alice', 'alice@example.com', 'pw-Smoke-123')
        cls.objs = {}
        for stem, model, parents in EXTENDER:
            fields = {f.name: f'{stem}x' for f in model._meta.fields
                      if f.get_internal_type() == 'CharField'}
            fields.update({fk: cls.objs[parent] for fk, parent in parents.items()})
            cls.objs[stem] = model.objects.create(owner=cls.user, ispublic=True, **fields)
        cls.contrib = PublicContrib.objects.create(owner=cls.user, shortname='c', exid='c1', desc='d')

    def setUp(self):
        self.client.force_login(self.user)

    def assertOk(self, url):
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, url)

    def test_slugs_generated(self):
        for obj in self.objs.values():
            self.assertTrue(obj.slug, obj)

    def test_extender_pages(self):
        self.assertOk(reverse('extend:index'))
        for stem, _, _ in EXTENDER:
            obj = self.objs[stem]
            self.assertOk(reverse(f'extend:list{stem}'))
            self.assertOk(reverse(f'extend:create{stem}'))
            self.assertOk(obj.get_absolute_url())
            self.assertOk(obj.get_absolute_url_edit())

    def test_enhancer_pages(self):
        self.assertOk(reverse('enhancer:index'))
        self.assertOk(reverse('enhancer:create'))
        self.assertOk(self.contrib.get_absolute_url())
        self.assertOk(self.contrib.get_absolute_url_edit())

    def test_site_pages(self):
        for url in ['/', '/start/', '/admin/login/']:
            self.assertOk(url)

    def test_create_role(self):
        response = self.client.post(reverse('extend:createrole'),
                                    {'shortname': 'web', 'desc': 'web role', 'exid': 'web1'})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(RoleObject.objects.filter(exid='web1', owner=self.user).exists())

    def test_wizard_choices_are_live(self):
        """Choices must come from the DB at request time, not import time."""
        RoleObject.objects.create(owner=self.user, shortname='late', exid='late1', ispublic=True)
        from runnow.forms import ServerNodeForm
        self.assertIn(('late1', 'late'), list(ServerNodeForm().fields['role'].choices))


class AnonymousTest(TestCase):
    def test_account_pages(self):
        for name in ['account_login', 'account_signup', 'account_reset_password']:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)

    def test_dev_requires_login(self):
        self.assertEqual(self.client.get(reverse('extend:listrole')).status_code, 302)

    @override_settings(GITHUB_WEBHOOK_KEY='')
    def test_webhook_disabled_without_key(self):
        self.assertEqual(self.client.post('/api/hello/').status_code, 403)
