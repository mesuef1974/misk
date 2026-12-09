"""بذر المناسبات الست في المواصفة (§4: المجموعات). idempotent: ما وُجد بمعرّفه لا يُمس، فتعديلات المالك تبقى.

الموسم المبذور لليوم الوطني وحده (18 ديسمبر ثابت): من 1 ديسمبر إليه، والمالك يعدّله من الإدارة. رمضان والعيد
يتنقّلان بالتقويم الهجري فيُتركان بلا موسم يضبطه المالك كل سنة، والبقية على مدار السنة.
"""

from django.db import migrations

OCCASIONS = [
    # (slug, name, name_en, sort, season: (بداية شهر، يوم، نهاية شهر، يوم) أو None)
    ("newborn", "مواليد", "Newborn", 10, None),
    ("weddings", "أعراس", "Weddings", 20, None),
    ("graduation", "تخرّج", "Graduation", 30, None),
    ("ramadan-eid", "رمضان والعيد", "Ramadan & Eid", 40, None),
    ("national-day", "اليوم الوطني", "National Day", 50, (12, 1, 12, 18)),
    ("corporate", "شركات", "Corporate", 60, None),
]


def seed(apps, schema_editor):
    Occasion = apps.get_model("designs", "Occasion")
    for slug, name, name_en, sort, season in OCCASIONS:
        start_month, start_day, end_month, end_day = season or (None, None, None, None)
        Occasion.objects.get_or_create(
            slug=slug,
            defaults={
                "name": name,
                "name_en": name_en,
                "sort": sort,
                "season_start_month": start_month,
                "season_start_day": start_day,
                "season_end_month": end_month,
                "season_end_day": end_day,
            },
        )


class Migration(migrations.Migration):
    dependencies = [("designs", "0005_occasions")]

    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
