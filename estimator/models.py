from decimal import Decimal

from django.db import models
from django.db.models import Sum
from django.contrib.auth.models import User
from django.urls import reverse

from estimator.model_classes import AggregateCalculationModel, EstimatableCalculationModel
from catalogue.models import (MaterialType, ProductionProcessType)


class Project(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    project_name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)

    estimated_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    # override the estimated charge if desired:
    invoiced_charge = models.DecimalField(
        help_text='Set this if the invoiced amount is different from the estimated charge.',
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
    )

    estimated_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    realized_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    estimated_profit = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    realized_profit = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    state = models.CharField(
        max_length=12,
        choices=(
            ('prospective', 'prospective'),
            ('in progress', 'in progress'),
            ('complete', 'complete'),
        ),
        default='prospective',
        db_index=True,
    )

    completed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        unique_together = ('user', 'project_name')
        ordering = ('completed_at', 'project_name')

    def __str__(self):
        return '<pk: {}> {} // {}'.format(
            self.pk,
            self.project_name,
            self.user.username
        )

    @property
    def api_url(self):
        return reverse('estimator_api:project_detail', kwargs={'project_pk': self.pk})

    @property
    def materials_api_url(self):
        return reverse('estimator_api:project_materials', kwargs={'project_pk': self.pk})

    @property
    def production_process_api_url(self):
        return reverse('estimator_api:project_production', kwargs={'project_pk': self.pk})

    @classmethod
    def completed_aggregate_for_user(cls, user, field):
        project_set = user.project_set.filter(state='complete')
        aggregate_qs = project_set.aggregate(
            total=Sum(field))
        return aggregate_qs['total'] or 0

    @property
    def cost_ratio(self):
        if not self.estimated_cost:
            return None

        return self.realized_cost / self.estimated_cost

    @property
    def cost_variance(self):
        if not self.estimated_cost:
            return None
        return self.realized_cost - self.estimated_cost

    @property
    def cost_variance_percentage(self):
        if self.cost_ratio is None:
            return None

        return (round(self.cost_ratio, 1) - 1) * 100

    def set_calculated_totals(self, save=False):
        self.set_estimated_charge()
        self.set_estimated_cost()
        self.set_realized_cost()
        self.set_estimated_profit()
        self.set_realized_profit()

    def set_estimated_charge(self):
        self.estimated_charge = (
            (self.materialaggregate.estimated_charge or Decimal('0')) +
            (self.workaggregate.estimated_charge or Decimal('0'))
        )

    def set_estimated_cost(self):
        self.estimated_cost = (
            (self.materialaggregate.estimated_cost or Decimal('0')) +
            (self.workaggregate.estimated_cost or Decimal('0'))
        )

    def set_realized_cost(self):
        self.realized_cost = (
            (self.materialaggregate.realized_cost or Decimal('0')) +
            (self.workaggregate.realized_cost or Decimal('0'))
        )

    def set_estimated_profit(self):
        self.estimated_profit = (
            (self.materialaggregate.estimated_profit or Decimal('0')) +
            (self.workaggregate.estimated_profit or Decimal('0'))
        )

    def set_realized_profit(self):
        if self.invoiced_charge:
            calcation_value = self.invoiced_charge
        else:
            calcation_value = self.estimated_charge
        self.realized_profit = (calcation_value or Decimal('0')) - self.realized_cost


class WorkAggregate(AggregateCalculationModel):

    def __str__(self):
        return "Work Aggregate Calculation <pk: {}> Project: {}".format(
            self.pk, self.project
        )

    @property
    def queryset(self):
        return self.project.productionprocess_set


class MaterialAggregate(AggregateCalculationModel):

    def __str__(self):
        return "Material Aggregate Calculation <pk: {}> Project: {}".format(
            self.pk, self.project
        )

    @property
    def queryset(self):
        return self.project.materialitemestimate_set


class ProductionProcess(EstimatableCalculationModel):
    source = models.ForeignKey(
        ProductionProcessType,
        blank=True,
        null=True,
        on_delete=models.SET_NULL
    )

    @property
    def estimate_type(self):
        return 'prod_process'

    @property
    def api_url(self):
        return reverse(
            'estimator_api:project_production_detail',
            kwargs={
                'project_pk': self.project.pk,
                'item_pk': self.pk,
            }
        )


class MaterialItemEstimate(EstimatableCalculationModel):
    source = models.ForeignKey(
        MaterialType,
        blank=True,
        null=True,
        on_delete=models.SET_NULL
    )

    @property
    def estimate_type(self):
        return 'material'

    @property
    def api_url(self):
        return reverse(
            'estimator_api:project_material_detail',
            kwargs={
                'project_pk': self.project.pk,
                'item_pk': self.pk,
            }
        )
