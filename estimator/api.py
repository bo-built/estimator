from django.db import IntegrityError
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from rest_framework import status

from catalogue.models import (
    ProductionProcessType,
    MaterialType,
)

from estimator.api_utils import AuthenticatedApiView
from estimator.models import (
    Project,
    MaterialItemEstimate,
    ProductionProcess,
    MaterialAggregate,
    WorkAggregate,
)
from estimator.utils import get_variance_pct

from estimator import serializers

from estimator import services


class ProjectApi(AuthenticatedApiView):
    def get(self, request, project_pk=None):
        if project_pk:
            project = get_object_or_404(
                Project,
                user=request.user,
                pk=project_pk
            )
            serializer = serializers.ProjectDetailSerializer(project)
        else:
            projects = request.user.project_set.all()
            serializer = serializers.ProjectSerializer(projects, many=True)
        return Response(
            serializer.data
        )

    def post(self, request):
        serializer = serializers.ProjectInfoSerializer(
            data=request.data,
            context={'user': request.user}
        )
        if not serializer.is_valid():
            return Response(
                {
                    'status': 'error',
                    'message': serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        project_name = serializer.validated_data.get('project_name')
        description = serializer.validated_data.get('description')

        try:
            project = services.create_project(
                user=request.user,
                project_name=project_name,
                description=description
            )
            serializer = serializers.ProjectSerializer(project)
            return Response(
                {
                    'status': 'Ok',
                    'project': serializer.data,
                }
            )
        except IntegrityError:
            return Response(
                {
                    'status': 'error',
                    'message': 'project_name must be unique',
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as exc:  # noqa TO DO
            return Response(
                {
                    'status': 'error',
                    'message': 'POST error',
                },
                status=status.HTTP_418_IM_A_TEAPOT
            )

    def patch(self, request, project_pk=None):
        project = get_object_or_404(
            Project,
            user=request.user,
            pk=project_pk
        )
        serializer = serializers.ProjectInfoSerializer(
            data=request.data,
            context={'user': request.user, 'project': project},
            partial=True
        )
        if not serializer.is_valid():
            return Response(
                {
                    'status': 'error',
                    'message': serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        project_name = serializer.validated_data.get('project_name')
        description = serializer.validated_data.get('description')
        invoiced_charge = serializer.validated_data.get(
            'invoiced_charge',
            project.invoiced_charge
        )

        try:
            project = services.update_project(
                project=project,
                project_name=project_name,
                description=description,
                invoiced_charge=invoiced_charge,
            )
            serializer = serializers.ProjectSerializer(project)
            return Response(
                {
                    'status': 'Ok',
                    'project': serializer.data,
                }
            )
        except IntegrityError:
            return Response(
                {
                    'status': 'error',
                    'message': 'project_name must be unique',
                },
                status=status.HTTP_400_BAD_REQUEST
            )


class ProjectStateAPI(AuthenticatedApiView):
    def patch(self, request, project_pk):
        project = get_object_or_404(
            Project,
            user=request.user,
            pk=project_pk
        )
        new_state = request.data.get('state')

        try:
            if new_state == 'complete':
                try:
                    project = services.complete_project(project)
                except Exception as exc:  # noqa TO DO
                    return Response(
                        {
                            'status': 'error',
                            'message': 'POST error',
                        },
                        status=status.HTTP_418_IM_A_TEAPOT
                    )
            elif new_state == 'in progress':
                project.state = 'in progress'
                project.save()
            elif new_state == 'prospective':
                project.state = 'prospective'
                project.save()

            project.refresh_from_db()
            serializer = serializers.ProjectSerializer(project)
            return Response(
                {
                    'status': 'Ok',
                    'project': serializer.data,
                }
            )
        except Exception as exc:  # noqa TO DO
            return Response(
                {
                    'status': 'error',
                    'message': 'POST error',
                },
                status=status.HTTP_418_IM_A_TEAPOT
            )


class DeleteProjectApi(AuthenticatedApiView):
    def delete(self, request, project_pk=None):
        project = get_object_or_404(
            request.user.project_set,
            pk=project_pk
        )
        project.delete()
        return Response(
            {
                'status': 'Ok',
                'deleted_project_pk': project_pk,
            }
        )


class ProjectEstimateItemApi(AuthenticatedApiView):
    def setup(self, request, project_pk, item_pk=None):
        super().setup(request)
        self.source_model = None
        self.model = None
        self.serializer = None

        self.project = get_object_or_404(
            Project,
            user=request.user,
            pk=project_pk
        )

    def add_one_off_item(self, request):
        serializer = self.serializer(
            data=request.data,
            partial=True
        )
        if serializer.is_valid():
            try:
                new_estimate_item = services.add_one_off_estimate_item_to_project(
                    _class=self.model,
                    project=self.project,
                    name=serializer.validated_data.get('name'),
                    estimated_quantity=serializer.validated_data.get('estimated_quantity'),
                    cost_rate=serializer.validated_data.get('cost_rate'),
                    charge_multiplier=serializer.validated_data.get('charge_multiplier')
                )

                return_serializer = self.serializer(new_estimate_item)

                return Response(
                    {
                        'status': 'Ok',
                        'message': 'One off estimate item added to project',
                        'estimate_item': return_serializer.data,
                    }
                )

            except Exception as exc:  # noqa TO DO
                return Response(
                    {
                        'status': 'error',
                        'message': 'POST error',
                    },
                    status=status.HTTP_418_IM_A_TEAPOT
                )

    def add_item_from_source(self, request):

        serializer = self.serializer(
            data=request.data.get('estimate_item'),
            partial=True
        )

        source_item = get_object_or_404(
            self.source_model,
            user=request.user,
            pk=request.data.get('source_item_pk')
        )

        if serializer.is_valid():
            try:
                new_estimate_item = services.add_estimate_item_to_project(
                    _class=self.model,
                    project=self.project,
                    source_item=source_item,
                    estimated_quantity=serializer.validated_data.get('estimated_quantity'),
                    name=serializer.validated_data.get('name'),
                    description=serializer.validated_data.get('description'),
                    cost_rate=serializer.validated_data.get('cost_rate'),
                    charge_multiplier=serializer.validated_data.get('charge_multiplier')
                )

                return_serializer = self.serializer(new_estimate_item)

                return Response(
                    {
                        'status': 'Ok',
                        'message': 'Estimate item added to project',
                        'estimate_item': return_serializer.data,
                    }
                )

            except Exception as exc:  # noqa TO DO
                return Response(
                    {
                        'status': 'error',
                        'message': 'POST error',
                    },
                    status=status.HTTP_418_IM_A_TEAPOT
                )

    def get(self, request, project_pk, item_pk=None):
        if item_pk:
            estimate_item = get_object_or_404(
                self.model,
                project=self.project,
                pk=item_pk
            )
            serializer = self.serializer(estimate_item)
            return Response(serializer.data)
        else:
            estimate_items = self.model.objects.filter(project=self.project)
            serializer = self.serializer(estimate_items, many=True)
            return Response(serializer.data)

    def patch(self, request, project_pk, item_pk):
        estimate_item = get_object_or_404(
            self.model,
            project=self.project,
            pk=item_pk
        )
        serializer = self.serializer(
            data=request.data,
            partial=True
        )
        if serializer.is_valid():
            # todo: try/catch
            updated_item = services.update_project_estimate_item(
                estimate_item,
                **serializer.validated_data
            )
            return_serializer = self.serializer(updated_item)
            return Response(
                {
                    'status': 'Ok',
                    'message': 'Estimate item updated',
                    'estimate_item': return_serializer.data,
                }
            )
        else:
            return Response(
                {
                    'status': 'error',
                    'message': serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST
            )

    def post(self, request, project_pk):
        if request.data.get('source_item_pk'):
            return self.add_item_from_source(request)
        else:
            return self.add_one_off_item(request)

    def delete(self, request, project_pk, item_pk):
        estimate_item = get_object_or_404(
            self.model,
            project=self.project,
            pk=item_pk
        )
        try:
            services.remove_estimate_item_from_project(estimate_item)
            return Response(
                    {
                        'status': 'Ok',
                        'message': 'Estimate item deleted from project',
                    }
                )
        except Exception as exc:  # noqa TO DO
            return Response(
                {
                    'status': 'error',
                    'message': 'DELETE error',
                },
                status=status.HTTP_418_IM_A_TEAPOT
            )


class ProjectMaterialEstimateApi(ProjectEstimateItemApi):
    def setup(self, request, project_pk, item_pk=None):
        super().setup(request, project_pk, item_pk)
        self.source_model = MaterialType
        self.model = MaterialItemEstimate
        self.serializer = serializers.MaterialItemEstimateSerializer


class ProductionProcessApi(ProjectEstimateItemApi):
    def setup(self, request, project_pk, item_pk=None):
        super().setup(request, project_pk, item_pk)
        self.source_model = ProductionProcessType
        self.model = ProductionProcess
        self.serializer = serializers.ProductionProcessSerializer


class FinancialOverviewApi(AuthenticatedApiView):
    ''' This is an API that can create an overall financial view, from aggregates
        of all completed projects.

        In the future, this should be represented by a model, probably.
    '''
    def get(self, request):
        completed_project_count = request.user.project_set.filter(state='complete').count()
        prospective_project_count = request.user.project_set.filter(state='prospective').count()
        inprogress_project_count = request.user.project_set.filter(state='in progress').count()

        invoiced = Project.completed_aggregate_for_user(
            request.user,
            'invoiced_charge',
        )

        estimated_cost = Project.completed_aggregate_for_user(
            request.user,
            'estimated_cost',
        )
        realized_cost = Project.completed_aggregate_for_user(
            request.user,
            'realized_cost',
        )

        estimated_profit = Project.completed_aggregate_for_user(
            request.user,
            'estimated_profit',
        )

        estimated_revenue = Project.completed_aggregate_for_user(
            request.user,
            'estimated_charge',
        )

        realized_profit = Project.completed_aggregate_for_user(
            request.user,
            'realized_profit',
        )

        realized_profit_margin = (
            round(realized_profit / invoiced, 4) * 100
            if invoiced else None
        )

        cost_variance = realized_cost - estimated_cost
        profit_variance = realized_profit - estimated_profit
        revenue_variance = invoiced - estimated_revenue

        cost_variance_pct = get_variance_pct(realized_cost, estimated_cost)
        profit_variance_pct = get_variance_pct(realized_profit, estimated_profit)

        material_estimated_cost = MaterialAggregate.completed_aggregate_for_user(
            request.user,
            'estimated_cost'
        )

        material_realized_cost = MaterialAggregate.completed_aggregate_for_user(
            request.user,
            'realized_cost'
        )

        material_cost_variance = material_realized_cost - material_estimated_cost
        material_cost_variance_pct = get_variance_pct(
            material_realized_cost, material_estimated_cost)

        material_estimated_profit = MaterialAggregate.completed_aggregate_for_user(
            request.user,
            'estimated_profit'
        )

        material_realized_profit = MaterialAggregate.completed_aggregate_for_user(
            request.user,
            'realized_profit'
        )
        material_profit_variance = material_realized_profit - material_estimated_profit
        material_profit_variance_pct = get_variance_pct(
            material_realized_profit, material_estimated_profit)

        estimated_material_units = WorkAggregate.completed_aggregate_for_user(
            request.user,
            'estimated_quantity'
        )

        actual_material_units = WorkAggregate.completed_aggregate_for_user(
            request.user,
            'actual_quantity'
        )

        production_estimated_cost = WorkAggregate.completed_aggregate_for_user(
            request.user,
            'estimated_cost'
        )

        production_realized_cost = WorkAggregate.completed_aggregate_for_user(
            request.user,
            'realized_cost'
        )

        production_cost_variance = production_realized_cost - production_estimated_cost
        production_cost_variance_pct = get_variance_pct(
            production_realized_cost, production_estimated_cost)

        production_estimated_profit = WorkAggregate.completed_aggregate_for_user(
            request.user,
            'estimated_profit'
        )

        production_realized_profit = WorkAggregate.completed_aggregate_for_user(
            request.user,
            'realized_profit'
        )

        production_profit_variance = production_realized_profit - production_estimated_profit
        production_profit_variance_pct = get_variance_pct(
            production_realized_profit, production_estimated_profit)

        production_estimated_hours = WorkAggregate.completed_aggregate_for_user(
            request.user,
            'estimated_quantity'
        )

        production_actual_hours = WorkAggregate.completed_aggregate_for_user(
            request.user,
            'actual_quantity'
        )

        hours_variance = production_actual_hours - production_estimated_hours
        hours_variance_pct = get_variance_pct(
                    production_actual_hours, production_estimated_hours)

        return Response(
            {
                'completed_project_count': completed_project_count,
                'prospective_project_count': prospective_project_count,
                'in_progress_project_count': inprogress_project_count,
                'estimated_costs': estimated_cost,
                'realized_costs': realized_cost,
                'estimated_profit': estimated_profit,
                'realized_profit': realized_profit,
                'revenue': invoiced,
                'realized_profit_margin': realized_profit_margin,
                'cost_variance': cost_variance,
                'cost_variance_pct': cost_variance_pct,
                'profit_variance': profit_variance,
                'profit_variance_pct': profit_variance_pct,
                'revenue_variance': revenue_variance,
                'material_estimates': {
                    'estimated_costs': material_estimated_cost,
                    'realized_costs': material_realized_cost,
                    'estimated_profit': material_estimated_profit,
                    'realized_profit': material_realized_profit,
                    'estimated_material_units': estimated_material_units,
                    'actual_material_units': actual_material_units,
                    'cost_variance': material_cost_variance,
                    'cost_variance_pct': material_cost_variance_pct,
                    'profit_variance': material_profit_variance,
                    'profit_variance_pct': material_profit_variance_pct,
                },
                'production_estimates': {
                    'estimated_costs': production_estimated_cost,
                    'realized_costs': production_realized_cost,
                    'estimated_profit': production_estimated_profit,
                    'realized_profit': production_realized_profit,
                    'estimated_hours': production_estimated_hours,
                    'actual_hours': production_actual_hours,
                    'cost_variance': production_cost_variance,
                    'cost_variance_pct': production_cost_variance_pct,
                    'profit_variance': production_profit_variance,
                    'profit_variance_pct': production_profit_variance_pct,
                    'hours_variance': hours_variance,
                    'hours_variance_pct': hours_variance_pct,
                }
            },
        )
