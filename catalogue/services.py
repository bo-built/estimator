import csv
from decimal import Decimal

from catalogue.models import MaterialType, ProductionProcessType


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


def preload_materials_catalogue(*, user, flush=False, replace=True):
    # TODO bring up to speed with new naming conventions
    # TODO write test
    if flush:
        MaterialType.objects.filter(user=user).all().delete()

    with open("data/Estimator Starter Catalogues - Materials.csv", mode="r", newline="", encoding="utf-8") as file:  # noqa
        reader = csv.DictReader(file)
        lines = list(reader)
        for line in lines:
            material_type = None
            code_fields = ['code1', 'code2', 'code3']
            codes = [
                line[code_field].strip() for code_field in code_fields if line[code_field].strip()
            ]

            code = ('-').join(codes)
            exists = MaterialType.objects.filter(code=code, user=user).first()
            if exists and replace:
                material_type = exists
            elif not exists:
                material_type = MaterialType(user=user, code=code)

            if material_type:
                material_type.name = line['name']
                material_type.description = line['description']
                material_type.cost_rate = Decimal(line['cost_rate'] or 0)
                material_type.charge_multiplier = Decimal(line['charge_multiplier'] or 2)

                material_type.save()


def preload_production_process_catalogue(*, user, flush=False, replace=True):
    if flush:
        ProductionProcessType.objects.filter(user=user).all().delete()

    with open(
        "data/Estimator Starter Catalogues - Production Processes.csv",
        mode="r",
        newline="",
        encoding="utf-8"
    ) as file:
        reader = csv.DictReader(file)
        lines = list(reader)
        for line in lines:
            production_process_type = None
            code = line['code']
            exists = ProductionProcessType.objects.filter(code=code, user=user).first()
            if exists and replace:
                production_process_type = exists
            elif not exists:
                production_process_type = ProductionProcessType(user=user, code=code)

            if production_process_type:
                production_process_type.name = line['name']
                production_process_type.description = line['description']
                production_process_type.cost_rate = line['cost_rate']
                production_process_type.charge_multiplier = line['charge_multiplier'] or 2

                production_process_type.save()
