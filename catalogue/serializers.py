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
    category = CatalogueCategorySerializer(read_only=True)

    category_pk = serializers.PrimaryKeyRelatedField(
        queryset=CatalogueCategory.objects.all(),
        source='category'
    )

    class Meta:
        fields = [
            'pk',
            'code',
            'name',
            'category_pk',
            'category',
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
