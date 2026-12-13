from django.http import HttpResponse
from django.template import loader
from django.urls import reverse

from usermanager.views import ProtectedView

from catalogue.forms import EstimableItemQuickForm


class MaterialCatalogue(ProtectedView):
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.template = loader.get_template('catalogue/catalogue.html')
        self.new_item_form = EstimableItemQuickForm(
            x_model='newItemDraft',
            user=request.user,
            catalogue='material'
        )
        self.edit_item_form = EstimableItemQuickForm(
            x_model='editDraft',
            user=request.user,
            catalogue='material'
        )

    def get(self, request):
        context = {
            'fetch_url': reverse('catalogue_api:material_catalogue'),
            'fetch_category_url': reverse(
                'catalogue_api:catalogue_category',
                kwargs={'catalogue_type': 'material'},
            ),
            'header': 'Material Catalogue',
            'unit_name': 'Unit',
            'markup_name': 'Markup Multiplier',
            'new_item_form': self.new_item_form,
            'edit_item_form': self.edit_item_form,
        }
        return HttpResponse(self.template.render(context, request))


class ProductionProcessCatalogue(ProtectedView):
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.template = loader.get_template('catalogue/catalogue.html')
        self.new_item_form = EstimableItemQuickForm(
            x_model='newItemDraft',
            user=request.user,
            catalogue='production'
        )
        self.edit_item_form = EstimableItemQuickForm(
            x_model='editDraft',
            user=request.user,
            catalogue='production'
        )

    def get(self, request):
        context = {
            'fetch_url': reverse('catalogue_api:work_catalogue'),
            'fetch_category_url': reverse(
                'catalogue_api:catalogue_category',
                kwargs={'catalogue_type': 'production'},
            ),
            'header': 'Production Processes',
            'unit_name': 'Hour',
            'markup_name': 'Rate Multiplier',
            'new_item_form': self.new_item_form,
            'edit_item_form': self.edit_item_form,
        }
        return HttpResponse(self.template.render(context, request))
