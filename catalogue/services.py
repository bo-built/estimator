import csv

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

    with open("data/material-catalogue-starter.csv", mode="r", newline="", encoding="utf-8") as file:  # noqa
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
                material_type.cost_rate = line['cost_rate']
                material_type.charge_multiplier = line['charge_multiplier'] or 2

                material_type.save()


def preload_work_catalogue(*, user, flush=False, replace=True):
    if flush:
        ProductionProcessType.objects.filter(user=user).all().delete()

    with open("data/work-catalogue-starter.csv", mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        lines = list(reader)
        for line in lines:
            work_type = None
            code = line['code']
            exists = ProductionProcessType.objects.filter(code=code, user=user).first()
            if exists and replace:
                work_type = exists
            elif not exists:
                work_type = ProductionProcessType(user=user, code=code)

            if work_type:
                work_type.name = line['name']
                work_type.description = line['description']
                work_type.cost_rate = line['cost_rate']
                work_type.charge_multiplier = line['charge_multiplier'] or 2

                work_type.save()
