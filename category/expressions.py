from django.conf import settings
from django.db.models import F, StringAgg, Value
from django.db.models.functions import Coalesce, NullIf
from modeltranslation.utils import build_localized_fieldname, get_language


def category_titles_agg(path="category"):
    lang_field = build_localized_fieldname("title", get_language())
    default_field = build_localized_fieldname("title", settings.LANGUAGE_CODE)
    title = Coalesce(
        NullIf(F(f"{path}__{lang_field}"), Value("")),
        F(f"{path}__{default_field}"),
    )
    return StringAgg(title, delimiter=Value(", "), order_by=title)
