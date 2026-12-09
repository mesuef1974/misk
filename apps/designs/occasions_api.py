"""مسارات المناسبات العامة: قائمتها، ومناسبة بمنتجات المصمِّم والتصاميم الجاهزة المعروضة فيها. قراءة فقط.

ما يخرج من هنا يمر بمرشِّحات المتجر نفسها (`active_templates` و`listed_designs`): الربط في الإدارة لا يكشف
قالبًا معطَّلًا ولا تصميمًا غير منشور أو سُحب ترخيصه. «في موسمه» يُحسب بتاريخ الخادم المحلي (Asia/Qatar).
"""

from __future__ import annotations

from django.http import HttpRequest
from django.utils import timezone
from ninja import Router, Schema, Status

from apps.catalog import selectors as catalog_selectors
from apps.catalog.storefront_api import ErrorOut, Lang, StoreTemplateOut, error_body, template_out
from apps.core.throttling import ClientRateThrottle

from . import selectors
from .models import Occasion
from .storefront_api import DesignOut, summaries

router = Router(tags=["المتجر"], auth=None, throttle=[ClientRateThrottle("store-occasions", "120/m")])

MESSAGES = {"not_found": ("المناسبة غير موجودة", "Occasion not found")}


class OccasionOut(Schema):
    slug: str
    name: str
    name_en: str
    in_season: bool


class OccasionDetailOut(OccasionOut):
    templates: list[StoreTemplateOut]
    designs: list[DesignOut]


def _out(occasion: Occasion) -> dict:
    return {
        "slug": occasion.slug,
        "name": occasion.name,
        "name_en": occasion.name_en,
        "in_season": selectors.in_season(occasion, timezone.localdate()),
    }


@router.get("", response=list[OccasionOut])
def list_occasions(request: HttpRequest):
    return [_out(occasion) for occasion in selectors.active_occasions()]


@router.get("/{slug}", response={200: OccasionDetailOut, 404: ErrorOut})
def occasion_detail(request: HttpRequest, slug: str, lang: Lang = "ar"):
    occasion = selectors.active_occasions().filter(slug=slug).first()
    if occasion is None:
        return Status(404, error_body("not_found", lang, messages=MESSAGES))
    templates = catalog_selectors.active_templates().filter(occasions=occasion).order_by("name")
    return Status(
        200,
        {
            **_out(occasion),
            "templates": [template_out(template) for template in templates],
            "designs": summaries(selectors.occasion_designs(occasion)),
        },
    )
