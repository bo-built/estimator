from django.contrib.auth.models import User
from django.test import TestCase
from decimal import Decimal

from catalogue.services import preload_materials_catalogue, preload_production_process_catalogue

from estimator.models import MaterialItemEstimate, ProductionProcess
from estimator.services import (
    create_project,
    complete_project,
    add_estimate_item_to_project,
    update_project_estimate_item,
    update_project,
    remove_estimate_item_from_project,
    add_one_off_estimate_item_to_project,
    preload_demo_projects,
)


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


class PreloadCatalogueTestCase(AutheniticatedUserTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        preload_materials_catalogue(user=cls.user)
        preload_production_process_catalogue(user=cls.user)


class TestCreateProjectService(AutheniticatedUserTestCase):
    def test_create_project_service_saves_project_and_initializes_aggregates(self):
        """ Verify that the create_project service correctly creates a new project for
            the given user, and initiates a WorkAggregate and MaterialAggregate for the project.
        """
        project = create_project(self.user, "New Test Project")
        self.assertIsNotNone(project)
        self.assertEqual(project.user, self.user)
        self.assertTrue(project.workaggregate)
        self.assertTrue(project.materialaggregate)


class EstimateItemTestMixin:
    estimate_class = None

    def get_source_item(self):
        raise NotImplementedError("Subclasses must return a source item")

    def test_adding_estimate_item_service_recalculates_aggregates(self):
        project = create_project(self.user, "New Test Project")
        source_item = self.get_source_item()
        estimate_count = 5

        estimable_item = add_estimate_item_to_project(
            _class=self.estimate_class,
            project=project,
            source_item=source_item,
            estimated_quantity=estimate_count,
        )

        expected_estimated_cost = source_item.cost_rate * estimate_count
        self.assertEqual(expected_estimated_cost, estimable_item.estimated_cost)

    def test_adding_estimate_item_to_project_with_overrides_calculates_correctly(self):
        project = create_project(self.user, "New Test Project")
        source_item = self.get_source_item()

        estimate_count = 5
        override_cost_rate = source_item.cost_rate * 2
        override_charge_multiplier = source_item.charge_multiplier * 2
        override_name = "Overridden Name"
        override_description = "Overridden Description"

        estimable_item = add_estimate_item_to_project(
            _class=self.estimate_class,
            project=project,
            source_item=source_item,
            estimated_quantity=estimate_count,
            cost_rate=override_cost_rate,
            charge_multiplier=override_charge_multiplier,
            name=override_name,
            description=override_description,
        )

        self.assertEqual(override_name, estimable_item.name)
        self.assertEqual(override_description, estimable_item.description)
        self.assertEqual(override_cost_rate, estimable_item.cost_rate)
        self.assertEqual(override_charge_multiplier, estimable_item.charge_multiplier)

        expected_estimated_cost = override_cost_rate * estimate_count
        expected_estimated_charge = expected_estimated_cost * override_charge_multiplier
        self.assertEqual(expected_estimated_cost, estimable_item.estimated_cost)
        self.assertEqual(expected_estimated_charge, estimable_item.estimated_charge)


class TestCompleteProjectService(PreloadCatalogueTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        preload_demo_projects(user=cls.user)

    def _set_up_items_for_meaningful_testing(self, queryset):
        i = 0
        for item in queryset:
            if i % 3 == 0:
                item.actual_quantity = 0
                item.save()
                self.zero_actuals.append(item)
            elif i % 3 == 1:
                item.actual_quantity = None
                item.save()
                self.unset_actuals.append(item)
            else:
                item.actual_quantity = item.estimated_quantity + 3
                item.save()
                self.set_actuals.append(item)
            i += 1

    def test_complete_project_sets_unset_material_actuals_to_estimated_quantities(self):
        project_to_close = self.user.project_set.filter(state='in progress').first()
        self.unset_actuals = []
        self.zero_actuals = []
        self.set_actuals = []
        self._set_up_items_for_meaningful_testing(project_to_close.materialitemestimate_set.all())
        complete_project(project_to_close)

        for item in self.unset_actuals:

            item.refresh_from_db()
            self.assertEqual(item.estimated_quantity, item.actual_quantity)

        for item in self.zero_actuals:
            item.refresh_from_db()
            self.assertEqual(0, item.actual_quantity)

        for item in self.set_actuals:
            item.refresh_from_db()
            self.assertEqual(item.estimated_quantity + 3, item.actual_quantity)

        project_to_close.refresh_from_db()
        self.assertEqual(project_to_close.state, 'complete')

    def test_complete_project_sets_unset_production_actuals_to_estimated_quantities(self):
        project_to_close = self.user.project_set.filter(state='complete').first()
        self.unset_actuals = []
        self.zero_actuals = []
        self.set_actuals = []
        self._set_up_items_for_meaningful_testing(project_to_close.productionprocess_set.all())
        complete_project(project_to_close)

        for item in self.unset_actuals:

            item.refresh_from_db()
            self.assertEqual(item.estimated_quantity, item.actual_quantity)

        for item in self.zero_actuals:
            item.refresh_from_db()
            self.assertEqual(0, item.actual_quantity)

        for item in self.set_actuals:
            item.refresh_from_db()
            self.assertEqual(item.estimated_quantity + 3, item.actual_quantity)

        project_to_close.refresh_from_db()
        self.assertEqual(project_to_close.state, 'complete')

    def test_complete_project_sets_unset_invioiced_charge_to_estimate(self):
        project_to_close = self.user.project_set.filter(state='complete').first()
        project_to_close.invoiced_charge = None
        project_to_close.save()
        complete_project(project_to_close)
        project_to_close.refresh_from_db()
        self.assertEqual(project_to_close.invoiced_charge, project_to_close.estimated_charge)

    def test_complete_project_leaves_zero_invoice(self):
        project_to_close = self.user.project_set.filter(state='complete').first()
        project_to_close.invoiced_charge = 0
        project_to_close.save()
        complete_project(project_to_close)
        project_to_close.refresh_from_db()
        self.assertEqual(project_to_close.invoiced_charge, 0)

    def test_complete_project_preserves_invoiced_charge(self):
        project_to_close = self.user.project_set.filter(state='complete').first()
        project_to_close.invoiced_charge = 5000
        project_to_close.save()
        complete_project(project_to_close)
        project_to_close.refresh_from_db()
        self.assertEqual(project_to_close.invoiced_charge, 5000)


class TestAddMaterialEstimateItemToProject(EstimateItemTestMixin, PreloadCatalogueTestCase):
    estimate_class = MaterialItemEstimate

    def get_source_item(self):
        return self.user.materialtype_set.all()[3]


class TestAddLaborEstimateItemToProject(EstimateItemTestMixin, PreloadCatalogueTestCase):
    estimate_class = ProductionProcess

    def get_source_item(self):
        return self.user.productionprocesstype_set.all()[3]


class TestAggregateTotals(PreloadCatalogueTestCase):
    def setUp(self):
        super().setUp()
        self.project = create_project(self.user, "New Test Project")

        self.total_estimated_material_cost = Decimal(0)
        self.total_estimated_material_charge = Decimal(0)

        self.total_estimated_work_cost = Decimal(0)
        self.total_estimated_work_charge = Decimal(0)

        for i in range(3):
            # Add a material estimate item
            estimate_item = add_estimate_item_to_project(
                _class=MaterialItemEstimate,
                project=self.project,
                source_item=self.user.materialtype_set.all()[i],
                estimated_quantity=5,
            )
            self.total_estimated_material_cost += estimate_item.estimated_cost
            self.total_estimated_material_charge += estimate_item.estimated_charge

            estimate_item = add_estimate_item_to_project(
                _class=ProductionProcess,
                project=self.project,
                source_item=self.user.productionprocesstype_set.all()[i],
                estimated_quantity=5,
            )
            self.total_estimated_work_cost += estimate_item.estimated_cost
            self.total_estimated_work_charge += estimate_item.estimated_charge

    def test_aggregate_totals_calculated_correctly_with_multiple_estimate_items(self):
        self.assertEqual(
            self.total_estimated_material_cost,
            self.project.materialaggregate.estimated_cost
        )
        self.assertEqual(
            self.total_estimated_material_charge,
            self.project.materialaggregate.estimated_charge
        )
        self.assertEqual(
            self.total_estimated_work_cost,
            self.project.workaggregate.estimated_cost
        )
        self.assertEqual(
            self.total_estimated_work_charge,
            self.project.workaggregate.estimated_charge
        )

    def test_project_calculated_totals_with_multiple_estimate_items(self):
        self.total_project_estimated_cost = (
            self.total_estimated_material_cost +
            self.total_estimated_work_cost
        )
        self.total_project_estimated_charge = (
            self.total_estimated_material_charge +
            self.total_estimated_work_charge
        )

        self.assertEqual(
            self.project.estimated_cost,
            self.total_project_estimated_cost
        )

        self.assertEqual(
            self.project.estimated_charge,
            self.total_project_estimated_charge
        )

        self.assertEqual(
            self.project.estimated_profit,
            self.total_project_estimated_charge - self.total_project_estimated_cost
        )

    def test_project_correctly_calculates_totals_with_specified_invoice_values(self):
        invoiced_charge = 3000
        project = update_project(self.project, invoiced_charge=invoiced_charge)
        expected_realized_profit = project.invoiced_charge - project.realized_cost
        self.assertEqual(expected_realized_profit, project.realized_profit)

    def test_project_correctly_calculates_totals_with_actual_counts_on_estimate_items(self):
        material_estimate = self.project.materialitemestimate_set.first()
        work_estimate = self.project.productionprocess_set.first()
        actual_counts = 7
        material_estimate = update_project_estimate_item(
            material_estimate,
            actual_quantity=actual_counts
        )
        work_estimate = update_project_estimate_item(
            work_estimate,
            actual_quantity=actual_counts
        )
        work_diff = work_estimate.estimated_cost - work_estimate.realized_cost
        material_diff = material_estimate.estimated_cost - material_estimate.realized_cost
        expected_diff = work_diff + material_diff
        project_diff = self.project.estimated_profit - self.project.realized_profit
        self.assertEqual(abs(expected_diff), abs(project_diff))

    def test_project_totals_after_removing_some_estimate_items(self):
        initial_work_estimated_cost = self.project.workaggregate.estimated_cost
        initial_work_estimated_charge = self.project.workaggregate.estimated_charge

        initial_material_estimated_cost = self.project.materialaggregate.estimated_cost
        initial_material_estimated_charge = self.project.materialaggregate.estimated_charge

        # Remove a material estimate item
        material_estimate_to_delete = self.project.materialitemestimate_set.all()[1]
        work_estimate_to_delete = self.project.productionprocess_set.all()[2]

        expected_material_estimated_cost = (
            initial_material_estimated_cost -
            material_estimate_to_delete.estimated_cost
        )
        expected_material_estimated_charge = (
            initial_material_estimated_charge -
            material_estimate_to_delete.estimated_charge
        )
        expected_work_estimated_cost = (
            initial_work_estimated_cost -
            work_estimate_to_delete.estimated_cost
        )
        expected_work_estimated_charge = (
            initial_work_estimated_charge -
            work_estimate_to_delete.estimated_charge
        )

        expected_project_estimated_cost = (
            self.project.estimated_cost -
            material_estimate_to_delete.estimated_cost -
            work_estimate_to_delete.estimated_cost
        )

        expected_project_estimated_charge = (
            self.project.estimated_charge -
            material_estimate_to_delete.estimated_charge -
            work_estimate_to_delete.estimated_charge
        )

        remove_estimate_item_from_project(material_estimate_to_delete)
        remove_estimate_item_from_project(work_estimate_to_delete)

        self.project.refresh_from_db()

        self.assertEqual(
            expected_material_estimated_cost.quantize(Decimal('0.01')),
            self.project.materialaggregate.estimated_cost
        )
        self.assertEqual(
            expected_material_estimated_charge.quantize(Decimal('0.01')),
            self.project.materialaggregate.estimated_charge
        )

        self.assertEqual(
            expected_work_estimated_cost.quantize(Decimal('0.01')),
            self.project.workaggregate.estimated_cost
        )
        self.assertEqual(
            expected_work_estimated_charge.quantize(Decimal('0.01')),
            self.project.workaggregate.estimated_charge
        )

        self.assertEqual(
            expected_project_estimated_cost.quantize(Decimal('0.01')),
            self.project.estimated_cost
        )
        self.assertEqual(
            expected_project_estimated_charge.quantize(Decimal('0.01')),
            self.project.estimated_charge
        )

    def test_project_totals_after_removing_all_estimate_items(self):

        update_project(self.project, invoiced_charge=3000)
        # Remove all material estimate items
        for material_estimate in self.project.materialitemestimate_set.all():
            remove_estimate_item_from_project(material_estimate)

        # Remove all work estimate items
        for work_estimate in self.project.productionprocess_set.all():
            remove_estimate_item_from_project(work_estimate)

        self.project.refresh_from_db()

        self.assertEqual(self.project.materialaggregate.estimated_cost, Decimal(0))
        self.assertEqual(self.project.materialaggregate.estimated_charge, Decimal(0))
        self.assertEqual(self.project.materialaggregate.estimated_profit, Decimal(0))
        self.assertEqual(self.project.materialaggregate.realized_cost, Decimal(0))
        self.assertEqual(self.project.materialaggregate.realized_profit, Decimal(0))

        self.assertEqual(self.project.workaggregate.estimated_cost, Decimal(0))
        self.assertEqual(self.project.workaggregate.estimated_charge, Decimal(0))
        self.assertEqual(self.project.workaggregate.estimated_profit, Decimal(0))
        self.assertEqual(self.project.workaggregate.realized_cost, Decimal(0))
        self.assertEqual(self.project.workaggregate.realized_profit, Decimal(0))

        self.assertEqual(self.project.estimated_cost, Decimal(0))
        self.assertEqual(self.project.estimated_charge, Decimal(0))
        self.assertEqual(self.project.realized_cost, Decimal(0))
        self.assertEqual(self.project.estimated_profit, Decimal(0))
        self.assertEqual(self.project.realized_profit, Decimal(3000))

    def test_adding_one_off_item_to_project_updates_estimate(self):
        one_off_name = 'One Off Item'
        one_off_estimated_quantity = 5
        one_off_cost_rate = 25
        one_off_charge_multiplier = 3
        one_off_class = MaterialItemEstimate

        expected_estimate_charge = (
            one_off_estimated_quantity *
            one_off_cost_rate *
            one_off_charge_multiplier
        )

        expected_project_estimate = self.project.estimated_charge + expected_estimate_charge

        one_off_item = add_one_off_estimate_item_to_project(
            _class=one_off_class,
            project=self.project,
            name=one_off_name,
            estimated_quantity=one_off_estimated_quantity,
            cost_rate=one_off_cost_rate,
            charge_multiplier=one_off_charge_multiplier
        )

        self.project.refresh_from_db

        self.assertEqual(self.project.estimated_charge, expected_project_estimate)

        items = self.project.materialitemestimate_set.all()

        self.assertTrue(one_off_item in items)
