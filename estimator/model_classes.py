from decimal import Decimal
from django.db import models
from django.db.models import F, Sum

from catalogue.models import CatalogueCategory


class VarianceCalculatorMixin(object):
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


class AggregateCalculationModel(models.Model, VarianceCalculatorMixin):
    """ This Model Class holds all of the aggregated calculations for a Project.
        It calculates the totals of e.g. all linked material estimates into a
        single sum.

        These values could just be properties of Project defined in the model,
        but this future proofs the application for planned features where project
        totals can be directly queried.
    """
    class Meta:
        abstract = True

    project = models.OneToOneField('Project', on_delete=models.CASCADE)
    estimated_quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
    )
    actual_quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
    )
    estimated_charge = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
    )
    estimated_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
    )
    estimated_profit = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
    )
    realized_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
    )
    realized_profit = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
    )

    @property
    def queryset(self):
        raise NotImplementedError(
            f'{self.__class__.__name__} must implement the "queryset"'
            ' property.'
        )

    @classmethod
    def completed_aggregate_for_user(cls, user, field):
        project_set = user.project_set.filter(state='complete')
        aggregate_qs = cls.objects.filter(project__in=project_set).aggregate(
            total=Sum(field))
        return aggregate_qs['total'] or 0

    def aggregate_values(self):
        self.set_estimated_cost()
        self.set_estimated_charge()
        self.set_estimated_profit()
        self.set_realized_cost()
        self.set_realized_profit()
        self.set_estimated_quantity()
        self.set_actual_quantity()
        self.save()

    def set_estimated_quantity(self):
        sum = self.queryset.aggregate(total=Sum('estimated_quantity'))
        self.estimated_quantity = sum['total'] or 0

    def set_actual_quantity(self):
        sum = self.queryset.aggregate(total=Sum('actual_quantity'))
        self.actual_quantity = sum['total'] or 0

    def set_estimated_cost(self):
        sum = self.queryset.aggregate(total=Sum('estimated_cost'))
        self.estimated_cost = sum['total'] or 0

    def set_estimated_charge(self):
        sum = self.queryset.aggregate(total=Sum('estimated_charge'))
        self.estimated_charge = sum['total'] or 0

    def set_estimated_profit(self):
        sum = self.queryset.aggregate(total=Sum('estimated_profit'))
        self.estimated_profit = sum['total'] or 0

    def set_realized_cost(self):
        sum = self.queryset.aggregate(total=Sum('realized_cost'))
        self.realized_cost = sum['total'] or 0

    def set_realized_profit(self):
        sum = self.queryset.aggregate(total=Sum('realized_profit'))
        self.realized_profit = sum['total'] or 0


class EstimatableCalculationModel(models.Model, VarianceCalculatorMixin):
    """ This Model Class represents single instances of e.g. a material or
        production process, which needs to be estimated in order to calculate a
        total  estimate for a project.

        Properties from the source catalogue item are copied to the estimable item
        instance so that they can be tailored for a specific project.

        An instance with no source item is considered to be a "one off" item
        for the given project.
    """
    class Meta:
        abstract = True

    def __str__(self):
        return '<pk: {}> {} // {}'.format(
            self.pk,
            self.source.name,
            self.project
        )

    project = models.ForeignKey('Project', on_delete=models.CASCADE)

    name = models.CharField(max_length=255, blank=True, null=True)
    category = models.ForeignKey(
        CatalogueCategory,
        blank=True,
        null=True,
        on_delete=models.SET_NULL
    )
    description = models.TextField(blank=True)

    estimated_quantity = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    cost_rate = models.DecimalField(
        help_text="Override the source value if needed",
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )
    charge_multiplier = models.DecimalField(
        help_text="Override the source value if needed",
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )

    actual_quantity = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    estimated_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    estimated_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    estimated_profit = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    realized_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    realized_profit = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def update_calculations(self):
        self.set_estimated_cost()
        self.set_estimated_charge()
        self.set_estimated_profit()
        self.set_realized_cost()
        self.set_realized_profit()

    def set_estimated_cost(self):
        self.estimated_cost = (
            (self.cost_rate or Decimal("0")) *
            (self.estimated_quantity or Decimal("0"))
        )

    def set_estimated_charge(self):
        self.estimated_charge = (
            (self.cost_rate or Decimal("0")) *
            (self.charge_multiplier or Decimal("0")) *
            (self.estimated_quantity or Decimal("0"))
        )

    def set_estimated_profit(self):
        self.estimated_profit = (
            (self.estimated_charge or Decimal("0")) - (self.estimated_cost or Decimal("0"))
        )

    def set_realized_cost(self):
        if self.actual_quantity:
            quantity_for_calculation = self.actual_quantity
        else:
            quantity_for_calculation = self.estimated_quantity
        self.realized_cost = (
            (quantity_for_calculation or Decimal("0")) *
            (self.cost_rate or Decimal("0"))
        )

    def set_realized_profit(self):
        if self.realized_cost:
            quantity_for_calculation = self.realized_cost
        else:
            quantity_for_calculation = self.estimated_cost

        self.realized_profit = (
            (self.estimated_charge or Decimal("0")) -
            (quantity_for_calculation or Decimal("0"))
        )

    @classmethod
    def get_accurate_estimate_count_for_user(cls, user):
        return cls.objects.filter(
            project__in=user.project_set.filter(state='complete').all(),
            estimated_quantity=F('actual_quantity')
        ).count()

    @classmethod
    def get_actual_quantity_under_estimate_count_for_user(cls, user):
        return cls.objects.filter(
            project__in=user.project_set.filter(state='complete').all(),
            actual_quantity__lt=F('estimated_quantity')
        ).count()

    @classmethod
    def get_actual_quantity_over_estimate_count_for_user(cls, user):
        return cls.objects.filter(
            project__in=user.project_set.filter(state='complete').all(),
            actual_quantity__gt=F('estimated_quantity')
        ).count()

    @property
    def cost_ratio(self):
        if not self.estimated_cost:
            return None

        return self.realized_cost / self.estimated_cost

    @property
    def cost_variance_percentage(self):
        if self.cost_ratio is None:
            return None

        return (self.cost_ratio - 1) * 100
