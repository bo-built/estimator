# TO DO
from django.contrib.auth.models import User
from django.test import TestCase

from catalogue import services


class AutheniticatedUserTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username='glenns@cloud9.com',
            email='glenns@cloud9.com',
            password='sup3rs@f3',
            first_name='Glenn',
            last_name='Sturgis'
        )


class TestPreloadCatalogue(AutheniticatedUserTestCase):
    def test_preload_materials(self):
        loaded_catalogue_items = services.preload_materials_catalogue(
            user=self.user,
            flush=False,
            replace=False
        )
        self.assertTrue(len(loaded_catalogue_items) > 0)

    def test_preload_production_processes(self):
        loaded_catalogue_items = services.preload_production_process_catalogue(
            user=self.user,
            flush=False,
            replace=False
        )
        self.assertTrue(len(loaded_catalogue_items) > 0)
