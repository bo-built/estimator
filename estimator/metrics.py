from django.db.models import Sum
from estimator.utils import get_variance_pct
from estimator.serializers import ProjectSerializer


class UserMetrics:
    ''' Non-database class for returning performance calculations for
        collection of user's completed projects
    '''

    def __init__(self, user):
        self.user = user
        self.data = {}

        self.project_set = self.user.project_set.filter(state='complete')
        self.set_financial_performance_metrics()
        self.set_project_statistics()
        self.set_dictionary_for_serialization()

    def set_dictionary_for_serialization(self):
        self.data = {
            'financial_performance': {
                'completed_projects_count': self.project_count,
                'revenue': self.invoiced,
                'estimated_costs': self.estimated_costs,
                'realized_costs': self.realized_costs,
                'realized_profit': self.realized_profit,
                'realized_profit_margin': self.realized_profit_margin,
                'cost_variance': self.cost_variance,
                'cost_variance_pct': self.cost_variance_pct,
            },
            'overall_estimate_performance': {
                'overestimated_projects': {
                    'count': len(self.over_estimated_projects),
                    'percent': self.pct_of_total_projects(self.over_estimated_projects)
                    # 'projects': self.over_estimated_projects,
                },
                'under_estimated_projects': {
                    'count': len(self.under_estimated_projects),
                    'percent': self.pct_of_total_projects(self.under_estimated_projects)
                    # 'projects': self.under_estimated_projects,
                },
                'accurate_estimated_projects':  {
                    'count': len(self.accurate_estimated_projects),
                    'percent': self.pct_of_total_projects(self.accurate_estimated_projects)
                    # 'projects': self.accurate_estimated_projects,
                },
            },
            'material_estimate_performance': {
                'estimated_costs': self.total_material_estimate_costs,
                'realized_costs': self.total_material_realized_costs,
                'costs_variance': self.material_cost_variance,
                'costs_variance_pct': self.material_cost_variance_pct,
                'overestimated_projects': {
                    'count': len(self.material_over_estimated_projects),
                    'percent': self.pct_of_total_projects(self.material_over_estimated_projects)
                    # 'projects': self.material_over_estimated_projects,
                },
                'under_estimated_projects': {
                    'count': len(self.material_under_estimated_projects),
                    'percent': self.pct_of_total_projects(self.material_under_estimated_projects)
                    # 'projects': self.material_under_estimated_projects,
                },
                'accurate_estimated_projects':  {
                    'count': len(self.material_accurate_estimated_projects),
                    'percent': self.pct_of_total_projects(self.material_accurate_estimated_projects)
                    # 'projects': self.material_accurate_estimated_projects,
                },
            },
            'work_estimate_performance': {
                'estimated_costs': self.total_work_estimate_costs,
                'realized_costs': self.total_work_realized_costs,
                'estimated_hours': self.total_estimated_hours,
                'actual_hours': self.total_realized_hours,
                'hours_variance': self.hours_variance,
                'hours_variance_pct': self.hours_variance_pct,
                'overestimated_projects': {
                    'count': len(self.work_over_estimated_projects),
                    'percent': self.pct_of_total_projects(self.work_over_estimated_projects)
                    # 'projects': self.work_over_estimated_projects,
                },
                'under_estimated_projects': {
                    'count': len(self.work_under_estimated_projects),
                    'percent': self.pct_of_total_projects(self.work_under_estimated_projects)
                    # 'projects': self.work_under_estimated_projects,
                },
                'accurate_estimated_projects':  {
                    'count': len(self.work_accurate_estimated_projects),
                    'percent': self.pct_of_total_projects(self.work_accurate_estimated_projects)
                    # 'projects': self.work_accurate_estimated_projects,
                },
            },
        }

    def pct_of_total_projects(self, numerator):
        if not self.project_count or self.project_count == 0:
            return 0
        return round(len(numerator) / self.project_count * 100, 2)

    def completed_aggregate_for_user(self, field):
        aggregate_qs = self.project_set.aggregate(
            total=Sum(field))
        return aggregate_qs['total'] or 0

    def set_project_statistics(self):
        self.over_estimated_projects = []
        self.accurate_estimated_projects = []
        self.under_estimated_projects = []

        self.material_over_estimated_projects = []
        self.material_accurate_estimated_projects = []
        self.material_under_estimated_projects = []

        self.work_over_estimated_projects = []
        self.work_accurate_estimated_projects = []
        self.work_under_estimated_projects = []

        self.total_work_estimate_costs = 0
        self.total_work_realized_costs = 0
        self.total_estimated_hours = 0
        self.total_realized_hours = 0

        self.total_material_estimate_costs = 0
        self.total_material_realized_costs = 0

        for project in self.project_set.all():
            project_data = ProjectSerializer(project).data
            self.total_work_estimate_costs += project.workaggregate.estimated_cost
            self.total_work_realized_costs += project.workaggregate.realized_cost
            self.total_estimated_hours += project.workaggregate.estimated_quantity
            self.total_realized_hours += project.workaggregate.actual_quantity

            self.total_material_estimate_costs += project.materialaggregate.estimated_cost
            self.total_material_realized_costs += project.materialaggregate.realized_cost

            if project.cost_variance_percentage > 15:
                self.under_estimated_projects.append(project_data)
            elif project.cost_variance_percentage < -15:
                self.over_estimated_projects.append(project_data)
            else:
                self.accurate_estimated_projects.append(project_data)

            if project.workaggregate.cost_variance_percentage > 15:
                self.work_under_estimated_projects.append(project_data)
            elif project.workaggregate.cost_variance_percentage < -15:
                self.work_over_estimated_projects.append(project_data)
            else:
                self.work_accurate_estimated_projects.append(project_data)

            if project.materialaggregate.cost_variance_percentage > 15:
                self.material_under_estimated_projects.append(project_data)
            elif project.materialaggregate.cost_variance_percentage < -15:
                self.material_over_estimated_projects.append(project_data)
            else:
                self.material_accurate_estimated_projects.append(project_data)

        self.hours_variance = self.total_realized_hours - self.total_estimated_hours
        self.hours_variance_pct = get_variance_pct(
            self.total_realized_hours, self.total_estimated_hours)

        self.material_cost_variance = (
            self.total_material_realized_costs -
            self.total_material_estimate_costs
        )
        self.material_cost_variance_pct = get_variance_pct(
            self.total_material_realized_costs, self.total_material_estimate_costs)

    def set_financial_performance_metrics(self):
        self.project_count = self.project_set.count()

        self.invoiced = self.completed_aggregate_for_user(
            'invoiced_charge',
        )

        self.estimated_costs = self.completed_aggregate_for_user(
            'estimated_cost',
        )

        self.realized_costs = self.completed_aggregate_for_user(
            'realized_cost',
        )

        self.estimated_profit = self.completed_aggregate_for_user(
            'estimated_profit',
        )

        self.estimated_revenue = self.completed_aggregate_for_user(
            'invoiced_charge',
        )

        self.realized_profit = self.completed_aggregate_for_user(
            'realized_profit',
        )

        self.realized_profit_margin = (
            round(self.realized_profit / self.invoiced, 4) * 100
            if self.invoiced else None
        )

        self.cost_variance = self.realized_costs - self.estimated_costs
        self.cost_variance_pct = get_variance_pct(self.realized_costs, self.estimated_costs)
