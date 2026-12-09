from rest_framework import serializers
from catalogue.models import (
    ProductionProcessType,
    MaterialType,
)


class BaseItemTypeSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        fields = [
            'pk',
            'code',
            'name',
            'description',
            'cost_rate',
            'charge_multiplier',
            'charge_rate',
            'api_url',
        ]


class ProductionProcessTypeSerializer(BaseItemTypeSerializer):
    class Meta(BaseItemTypeSerializer.Meta):
        model = ProductionProcessType


class MaterialTypeSerializer(BaseItemTypeSerializer):
    class Meta(BaseItemTypeSerializer.Meta):
        model = MaterialType
