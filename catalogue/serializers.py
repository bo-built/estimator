from rest_framework import serializers
from catalogue.models import (
    CatalogueCategory,
    ProductionProcessType,
    MaterialType,
)


class CatalogueCategorySerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = CatalogueCategory
        fields = [
            'pk',
            'catalogue',
            'name',
        ]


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
