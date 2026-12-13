from rest_framework import serializers

from estimator import services

from estimator.models import (
    Project,
    ProductionProcess,
    MaterialItemEstimate,
    WorkAggregate,
    MaterialAggregate,
)

from catalogue.serializers import CatalogueCategorySerializer


class AggregateEstimateBaseSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        fields = [
            'estimated_charge',
            'estimated_cost',
            'estimated_profit',
            'realized_cost',
            'realized_profit',
            'cost_variance',
            'cost_ratio',
            'cost_variance_percentage',
        ]


class AggregateWorkCalculationSerializer(AggregateEstimateBaseSerializer):
    class Meta(AggregateEstimateBaseSerializer.Meta):
        model = WorkAggregate


class AggregateMaterialCalculationSerializer(AggregateEstimateBaseSerializer):
    class Meta(AggregateEstimateBaseSerializer.Meta):
        model = MaterialAggregate


class EstimableItemBaseSerializer(serializers.HyperlinkedModelSerializer):
    category = CatalogueCategorySerializer()

    class Meta:
        fields = [
            'pk',
            'api_url',
            'estimate_type',
            'name',
            'category',
            'description',
            'estimated_quantity',
            'cost_rate',
            'charge_multiplier',
            'actual_quantity',
            'estimated_cost',
            'estimated_charge',
            'estimated_profit',
            'realized_cost',
            'realized_profit',
            'cost_variance',
            'cost_ratio',
            'cost_variance_percentage',
        ]


class ProductionProcessSerializer(EstimableItemBaseSerializer):
    class Meta(EstimableItemBaseSerializer.Meta):
        model = ProductionProcess


class MaterialItemEstimateSerializer(EstimableItemBaseSerializer):
    class Meta(EstimableItemBaseSerializer.Meta):
        model = MaterialItemEstimate


class ProjectDetailSerializer(serializers.HyperlinkedModelSerializer):
    work_calculation = AggregateWorkCalculationSerializer(
        source='workaggregate',
    )
    materials_calculation = AggregateMaterialCalculationSerializer(
        source='materialaggregate',
    )

    class Meta:
        model = Project
        fields = [
            'pk',
            'api_url',
            'materials_api_url',
            'production_process_api_url',
            'project_name',
            'description',
            'state',
            'estimated_charge',
            'invoiced_charge',
            'estimated_cost',
            'realized_cost',
            'estimated_profit',
            'realized_profit',
            'cost_variance',
            'cost_ratio',
            'cost_variance_percentage',
            'work_calculation',
            'materials_calculation',
        ]


class ProjectSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Project
        fields = [
            'pk',
            'api_url',
            'materials_api_url',
            'production_process_api_url',
            'project_name',
            'completed_at',
            'description',
            'state',
            'estimated_charge',
            'invoiced_charge',
            'estimated_cost',
            'realized_cost',
            'estimated_profit',
            'realized_profit',
            'cost_variance',
            'cost_ratio',
            'cost_variance_percentage',
        ]


class ProjectInfoSerializer(serializers.Serializer):
    pk = serializers.IntegerField(read_only=True, required=False)
    project_name = serializers.CharField(max_length=150, required=True)
    description = serializers.CharField(max_length=1000, required=True)
    invoiced_charge = serializers.DecimalField(
        max_digits=8,
        decimal_places=2,
        required=False
    )
    state = serializers.CharField(max_length=12, required=False)

    def validate_project_name(self, value):
        if not services.project_name_is_unique(
            user=self.context.get("user"),
            project_name=value,
            exclude_project=self.context.get("project")
        ):
            raise serializers.ValidationError(
                "A project in your user space with this name already exists."
            )
        return value
