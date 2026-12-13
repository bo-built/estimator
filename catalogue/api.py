from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from rest_framework import status

from estimator.api_utils import AuthenticatedApiView

from catalogue.models import ProductionProcessType, MaterialType
from catalogue import serializers, services


class CatalogueCategoryApi(AuthenticatedApiView):
    def get(self, request, catalogue_type):
        categories = request.user.cataloguecategory_set.filter(catalogue=catalogue_type).all()
        serializer = serializers.CatalogueCategorySerializer(categories, many=True)
        return Response(serializer.data)


class CatalogueItemApi(AuthenticatedApiView):
    """ Base API Class for both Material Type Items and Work Type Items
    """
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.serializer_class = None
        self.model = None
        self.queryset = None

    def get(self, request):
        """ Lists all catalogue [type] items for requesting user
        """
        if request.GET.get('search'):
            items = services.search_catalogue_items(
                user=request.user,
                search_term=request.GET.get('search'),
                model=self.model
            )
        else:
            items = self.queryset.all()

        serializer = self.serializer_class(items, many=True)

        return Response(serializer.data)

    def patch(self, request, item_pk):
        """ Updates a catalogue item of given item_pk
        """
        item = get_object_or_404(
            self.queryset,
            pk=item_pk
        )
        try:
            serializer = self.serializer_class(
                item,
                data=request.data,
                partial=True
            )

            if serializer.is_valid():
                serializer.save()
                return Response(
                    {
                        'status': 'ok',
                        'message': 'Item updated',
                        'data': serializer.data,
                    }
                )
            else:
                return Response(
                    {
                        'status': 'error',
                        'message': 'Data error',
                        'errors': serializer.errors,
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
        except:  # noqa TO DO
            return Response(
                {
                    'status': 'error',
                    'message': 'Data error',
                    'errors': 'Unknown Error',
                },
                status=status.HTTP_418_IM_A_TEAPOT
            )

    def delete(self, request, item_pk):
        """ Delete an item from the catalogue
        """
        item = get_object_or_404(
            request.user.materialtype_set,
            pk=item_pk
        )
        try:
            item.delete()
            return Response(
                {
                    'status': 'ok',
                    'message': 'Item deleted',
                }
            )
        except:  # noqa TO DO
            return Response(
                {
                    'status': 'error',
                    'message': 'Data error',
                    'errors': 'Unknown Error',
                },
                status=status.HTTP_418_IM_A_TEAPOT
            )

    def post(self, request):
        """ Create a new catalogue item
        """
        try:
            new_item = self.model(user=request.user)
            serializer = self.serializer_class(
                new_item,
                data=request.data,
                partial=True
            )
            if serializer.is_valid():
                serializer.save()
                return Response(
                    {
                        'status': 'ok',
                        'message': 'Item created',
                        'item': serializer.data,
                    },
                )
            else:
                return Response(
                    {
                        'status': 'error',
                        'message': 'Error saving',
                        'errors': serializer.errors,
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
        except Exception as exc:  # noqa TO DO

            import pdb
            pdb.set_trace()
            return Response(
                {
                    'status': 'error',
                    'message': 'POST error',
                },
                status=status.HTTP_418_IM_A_TEAPOT
            )


class WorkItemsApi(CatalogueItemApi):
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.serializer_class = serializers.ProductionProcessTypeSerializer
        self.queryset = request.user.productionprocesstype_set
        self.model = ProductionProcessType


class MaterialItemsApi(CatalogueItemApi):
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.serializer_class = serializers.MaterialTypeSerializer
        self.queryset = request.user.materialtype_set
        self.model = MaterialType
