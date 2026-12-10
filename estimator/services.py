import decimal
from django.db import transaction

from estimator.models import (
    Project,
    WorkAggregate,
    MaterialAggregate,
    MaterialItemEstimate,
    ProductionProcess,
)


def project_name_is_unique(*, user, project_name, exclude_project=None) -> bool:
    # TODO write test
    queryset = Project.objects.filter(
        user=user,
        project_name__iexact=project_name.lower().strip()
    )
    if exclude_project:
        queryset = queryset.exclude(pk=exclude_project.pk)
    return not queryset.exists()


@transaction.atomic
def create_project(user, project_name, description=None):
    project = Project.objects.create(
        user=user,
        project_name=project_name.strip(),
        description=description
    )
    WorkAggregate.objects.create(project=project)
    MaterialAggregate.objects.create(project=project)
    project.set_calculated_totals()
    project.save()
    return project


@transaction.atomic
def update_project(project, **kwargs):
    for key, value in kwargs.items():
        setattr(project, key, value)
    project.set_calculated_totals()
    project.save()
    return project


@transaction.atomic
def add_estimate_item_to_project(
    _class,
    project,
    source_item,
    estimated_quantity,
    name=None,
    description=None,
    cost_rate=None,
    charge_multiplier=None,
) -> object:
    estimate_item = _class.objects.create(
        project=project,
        source=source_item,
        name=name or source_item.name,
        description=description or source_item.name,
        cost_rate=cost_rate or source_item.cost_rate,
        charge_multiplier=charge_multiplier or source_item.charge_multiplier,
        estimated_quantity=estimated_quantity
    )
    estimate_item.update_calculations()
    estimate_item.save()
    estimate_item.project.workaggregate.aggregate_values()
    estimate_item.project.materialaggregate.aggregate_values()
    estimate_item.project.set_calculated_totals()
    estimate_item.project.save()
    return estimate_item


@transaction.atomic
def add_one_off_estimate_item_to_project(
    _class,
    project,
    name,
    estimated_quantity,
    cost_rate,
    charge_multiplier,
) -> object:
    estimate_item = _class.objects.create(
        project=project,
        name=name,
        cost_rate=cost_rate,
        charge_multiplier=charge_multiplier,
        estimated_quantity=estimated_quantity
    )
    estimate_item.update_calculations()
    estimate_item.save()
    estimate_item.project.workaggregate.aggregate_values()
    estimate_item.project.materialaggregate.aggregate_values()
    estimate_item.project.set_calculated_totals()
    estimate_item.project.save()
    return estimate_item


@transaction.atomic
def update_project_estimate_item(estimate_item, **kwargs) -> object:
    for key, value in kwargs.items():
        setattr(estimate_item, key, value)
    estimate_item.update_calculations()
    estimate_item.save()
    estimate_item.project.workaggregate.aggregate_values()
    estimate_item.project.materialaggregate.aggregate_values()
    estimate_item.project.set_calculated_totals()
    estimate_item.project.save()
    return estimate_item


@transaction.atomic
def remove_estimate_item_from_project(estimate_item) -> Project:
    project = estimate_item.project
    estimate_item.delete()
    project.workaggregate.aggregate_values()
    project.materialaggregate.aggregate_values()
    project.set_calculated_totals()
    project.save()
    return project


def preload_demo_project(*, user) -> Project:
    project_name = 'Bookseller Market Cart'
    description = (
        'A knockdown book stand for small bookshop seller to take to markets. Use exterior grade '
        'plywood, hardwood face framing to hide any raw edges, and laser etched branding elements. '
    )
    project = create_project(user=user, project_name=project_name, description=description)

    materials = {
        'bbply-48-34': 3,
        'finish-marinecoat': 1.5,
        'lmbr-white-oak-54': 12,
        'mdf12': 1,
    }

    production_processes = {
        'cadcam-1': 20,
        'cadcam-3': 3,
        'cadcam-2': 1,
        'millwork-1': 1,
        'laser-1': 3,
        'assembly-1': 3,
        'assembly-2': 3,
        'finishing-1': 5,
    }

    for code, quantity in materials.items():
        source_item = user.materialtype_set.get(code=code)
        _class = MaterialItemEstimate
        add_estimate_item_to_project(
            project=project,
            _class=_class,
            source_item=source_item,
            estimated_quantity=decimal.Decimal(quantity)
        )

    for code, quantity in production_processes.items():
        source_item = user.productionprocesstype_set.get(code=code)
        _class = ProductionProcess
        add_estimate_item_to_project(
            project=project,
            _class=_class,
            source_item=source_item,
            estimated_quantity=decimal.Decimal(quantity)
        )
    return project
