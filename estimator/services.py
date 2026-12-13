import csv
from django.utils import timezone
from decimal import Decimal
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
def create_project(user, project_name, description=None, state='prospective'):
    project = Project.objects.create(
        user=user,
        project_name=project_name.strip(),
        description=description,
        state=state,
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
def complete_project(project):
    ''' Sets any None value actual_quanitites to their estimated quantity
        Should let 0 stay 0.
    '''
    for item in project.materialitemestimate_set.filter(actual_quantity__isnull=True):
        item.actual_quantity = item.estimated_quantity
        item.save()

    for item in project.productionprocess_set.filter(actual_quantity__isnull=True):
        item.actual_quantity = item.estimated_quantity
        item.save()

    if project.invoiced_charge is None:
        project.invoiced_charge = project.estimated_charge

    project.set_calculated_totals()
    project.state = 'complete'
    project.completed_at = timezone.now()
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
    actual_quantity=None,
) -> object:
    estimate_item = _class.objects.create(
        project=project,
        source=source_item,
        category=source_item.category,
        name=name or source_item.name,
        description=description or source_item.name,
        cost_rate=cost_rate or source_item.cost_rate,
        charge_multiplier=charge_multiplier or source_item.charge_multiplier,
        estimated_quantity=estimated_quantity,
        actual_quantity=actual_quantity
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


def preload_demo_projects(*, user) -> list:
    with open(
        "data/Estimator Starter Catalogues - Projects.csv",
        mode="r",
        newline="",
        encoding="utf-8"
    ) as file:
        projects = []
        reader = csv.DictReader(file)
        lines = list(reader)
        current_project_name = ''
        current_project = None
        current_item_type_name = 'material'
        for line in lines:
            project_name = line['name']
            line_item_type = line['estimate item type'].strip() or None
            current_item_type_name = line_item_type or current_item_type_name
            completed_at = line['completed_at'].strip() or None
            if project_name and project_name != current_project_name:
                current_project = create_project(
                    user=user,
                    project_name=project_name,
                    description=line['description'],
                    state=line['state'],
                )
                # line_invoiced_charge = line['invoiced_charge'].strip() or None
                # if line_invoiced_charge:
                #     update_project(project=current_project, invoiced_charge=Decimal(
                #         line_invoiced_charge)
                #     )
                if completed_at:
                    current_project.completed_at = completed_at
                    current_project.save()
                projects.append(current_project)
                current_project_name = project_name
            actual_quantity = line['actual_quantity'].strip() or None
            if actual_quantity is not None:
                actual_quantity = Decimal(actual_quantity)

            if current_item_type_name == 'material':
                source_item = user.materialtype_set.get(code=line['code'])
                add_estimate_item_to_project(
                    project=current_project,
                    _class=MaterialItemEstimate,
                    source_item=source_item,
                    estimated_quantity=Decimal(line['estimated_quantity']),
                    actual_quantity=actual_quantity
                )
            elif current_item_type_name == 'production_process':
                source_item = user.productionprocesstype_set.get(code=line['code'])
                add_estimate_item_to_project(
                    project=current_project,
                    _class=ProductionProcess,
                    source_item=source_item,
                    estimated_quantity=Decimal(line['estimated_quantity']),
                    actual_quantity=actual_quantity
                )
    for project in projects:
        project.refresh_from_db
        if project.state != 'prospective' and project.invoiced_charge is None:
            update_project(project=project, invoiced_charge=project.estimated_charge)
    return projects
