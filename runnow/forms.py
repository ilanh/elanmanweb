from django import forms
from django.forms import formset_factory
from extender.models import RoleObject, LogicalGroupObject, ConfigValueObject, ApiValueObject

# Placeholder choices until brands/regions come from earlier wizard steps.
PLACEHOLDER_CHOICES = [('a1', 'a1'), ('b2', 'b2')]


# Choices are callables so the DB is queried when a form is built, not at import time
# (import-time queries break `migrate` on an empty DB and serve stale options).
def public_roles(**filters):
    return [(str(x.exid), str(x.shortname)) for x in RoleObject.objects.filter(ispublic=True, **filters)]


def base_roles():
    return public_roles(addon=False)


def public_logicalgroups():
    return [(str(x.exid), str(x.shortname)) for x in LogicalGroupObject.objects.filter(ispublic=True)]


def public_configvalues():
    return [(str(x.exid), str(x.desc)) for x in ConfigValueObject.objects.filter(ispublic=True)]


def public_apivalues():
    return [(str(x.exid), str(x.desc)) for x in ApiValueObject.objects.filter(ispublic=True)]

class RegionForm(forms.Form):
    shortname = forms.CharField(max_length=16)
    desc = forms.CharField(max_length=64)
    exid = forms.CharField(max_length=8)


class BrandForm(forms.Form):
    shortname = forms.CharField(max_length=16)
    desc = forms.CharField(max_length=64)
    # domain = forms.CharField(max_length=32)
    exid = forms.CharField(max_length=8)


class ServerNodeForm(forms.Form):
    fullname = forms.CharField(max_length=32)
    role = forms.ChoiceField(choices=base_roles)
    brand = forms.ChoiceField(choices=PLACEHOLDER_CHOICES)
    region = forms.ChoiceField(choices=PLACEHOLDER_CHOICES)
    logicalgroup = forms.ChoiceField(
        choices=public_logicalgroups)


class ConfigLevelForm(forms.Form):
    value = forms.ChoiceField(
        choices=public_configvalues)
    role = forms.MultipleChoiceField(
        choices=public_roles,
        widget=forms.CheckboxSelectMultiple,
        required=False
    )
    brand = forms.MultipleChoiceField(
        choices=PLACEHOLDER_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False
    )
    region = forms.MultipleChoiceField(
        choices=PLACEHOLDER_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False
    )
    logicalgroup = forms.MultipleChoiceField(
        choices=public_logicalgroups,
        widget=forms.CheckboxSelectMultiple,
        required=False
    )


class ApiLevelForm(forms.Form):
    value = forms.ChoiceField(choices=public_apivalues)
    role = forms.MultipleChoiceField(
        choices=public_roles,
        widget=forms.CheckboxSelectMultiple,
        required=False
    )
    brand = forms.MultipleChoiceField(
        choices=PLACEHOLDER_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False
    )
    region = forms.MultipleChoiceField(
        choices=PLACEHOLDER_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False
    )
    logicalgroup = forms.MultipleChoiceField(
        choices=public_logicalgroups,
        widget=forms.CheckboxSelectMultiple,
        required=False
    )


RegionFormset = formset_factory(RegionForm, extra=1, min_num=1)

BrandFormset = formset_factory(BrandForm, extra=1, min_num=1)

ServerNodeFormset = formset_factory(ServerNodeForm, extra=1, min_num=1)

ConfigLevelFormset = formset_factory(ConfigLevelForm, extra=1, min_num=1)

ApiLevelFormset = formset_factory(ApiLevelForm, extra=1, min_num=1)

