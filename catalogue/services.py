import csv
from decimal import Decimal
from django.db import transaction

from catalogue.models import MaterialType, ProductionProcessType, CatalogueCategory


def search_catalogue_items(*, user, model, search_term) -> list:
    # TODO write test
    search_term = search_term.strip().lower()

    if len(search_term) < 3:
        return []

    queryset = model.objects.filter(user=user)
    results = queryset.filter(
        name__icontains=search_term
    ).order_by('name')

    return results


@transaction.atomic
def load_estimate_catalogue_from_file(
    *,
    file_path,
    user,
    catalogue_item_model,
    type,
    flush=False,
    replace=True
) -> list:

    catalogue_items = []
    if flush:
        catalogue_item_model.objects.filter(user=user).all().delete()

    with open(
        file_path,
        mode="r",
        newline="",
        encoding="utf-8"
    ) as file:
        reader = csv.DictReader(file)
        lines = list(reader)
        current_category_name = ''
        for line in lines:
            if current_category_name != line['category']:
                category, created = CatalogueCategory.objects.get_or_create(
                    user=user,
                    name=line['category'],
                    catalogue=type,
                )

            catalogue_item = None
            code = line['code']
            exists = catalogue_item_model.objects.filter(code=code, user=user).first()
            if exists and replace:
                catalogue_item = exists
            elif not exists:
                catalogue_item = catalogue_item_model(user=user, code=code)

            if catalogue_item:
                catalogue_item.name = line['name']
                catalogue_item.description = line['description']
                catalogue_item.cost_rate = Decimal(line['cost_rate'])
                catalogue_item.charge_multiplier = Decimal(line['charge_multiplier'] or 2)
                catalogue_item.category = category
                catalogue_item.save()
                catalogue_items.append(catalogue_item)
    return catalogue_items


def preload_production_process_catalogue(*, user, flush=False, replace=True):
    production_process_items = load_estimate_catalogue_from_file(
        user=user,
        file_path="data/Estimator Starter Catalogues - Production Processes.csv",
        catalogue_item_model=ProductionProcessType,
        type='production',
        flush=flush,
        replace=replace
    )
    return production_process_items


def preload_materials_catalogue(*, user, flush=False, replace=True):
    material_items = load_estimate_catalogue_from_file(
        user=user,
        file_path="data/Estimator Starter Catalogues - Materials.csv",
        catalogue_item_model=MaterialType,
        type='material',
        flush=flush,
        replace=replace
    )
    return material_items


@transaction.atomic
def generate_misc_categories_for_user(*, user):
    for catalogue in ['material', 'process']:
        CatalogueCategory.objects.create(
            user=user,
            catalogue=catalogue,
            name='Miscellaneous',
        )
