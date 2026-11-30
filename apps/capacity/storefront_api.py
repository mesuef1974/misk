"""أقرب موعد جاهزية لصفحة المنتج: عام بلا دخول وبتحديد معدل لكل عنوان.

يعيد التاريخ وحده: دقائق الماكينة وحمل الطابور لا تُكشف.
"""

from __future__ import annotations

from datetime import date

from django.http import HttpRequest
from django.utils import timezone
from ninja import Query, Router, Schema, Status

from apps.catalog import selectors as catalog_selectors
from apps.catalog.storefront_api import ErrorOut, Lang, error_body
from apps.core.throttling import ClientRateThrottle

from . import selectors, services

router = Router(tags=["المتجر"], auth=None, throttle=[ClientRateThrottle("store", "120/m")])

MAX_QUANTITY = 50  # نسخة من MAX_LINE_QUANTITY في apps/checkout/cart.py


class ReadyDateOut(Schema):
    ready_on: date | None  # null: لا يتسع الأفق


@router.get("", response={200: ReadyDateOut, 404: ErrorOut, 422: ErrorOut})
def ready_date(
    request: HttpRequest,
    template: str,
    material_id: int,
    quantity: int = Query(1, ge=1, le=MAX_QUANTITY),
    lang: Lang = "ar",
):
    """لو دخل البند الطابور الآن وحده؛ ما في السلة يُحسب عندها وعند الدفع."""
    product = catalog_selectors.template_by_slug(template)
    if product is None:
        return Status(404, error_body("not_found", lang))
    if not catalog_selectors.storefront_materials(product).filter(pk=material_id).exists():
        return Status(422, error_body("material_not_offered", lang))
    now = timezone.localtime()
    services.ensure_summary(now.date())
    minutes = selectors.template_minutes(product, material_id, quantity)
    return Status(200, {"ready_on": selectors.earliest_ready(minutes, now=now)})
