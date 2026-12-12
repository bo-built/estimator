from django.test import TestCase
from django.contrib.auth.models import User

from usermanager.models import AppUser
from usermanager import services


class UserServicesTestBase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.existing_user_data = [
            {
                'email': 'User1@test.com',
                'username': 'UserOne',
            },
            {
                'email': 'User2@test.com',
                'username': 'UserTwo',
            },
            {
                'email': 'User3@test.com',
                'username': 'UserThree',
            },
        ]

        cls.existing_user_instances = []

        cls.new_user_data = {
                'email': 'User4@test.com',
                'username': 'UserFour',
                'first_name': 'Glenn',
                'last_name': 'Sturgis',
                'password': '$up3rSafePW0RD',
            }

        for user in cls.existing_user_data:
            new_user = User.objects.create_user(
                email=user['email'],
                username=user['username']
            )
            AppUser.objects.create(
                user=new_user,
                indexed_email=new_user.email,
                indexed_username=new_user.username,
            )
            cls.existing_user_instances.append(new_user)


class TestUserManagerValidatorServices(UserServicesTestBase):

    def test_email_is_unique(self):
        known_duplicate_result = services.email_is_unique(self.existing_user_data[1]['email'])
        self.assertFalse(known_duplicate_result)

        known_new_result = services.email_is_unique(self.new_user_data['email'])
        self.assertTrue(known_new_result)

    def test_email_is_unique_is_case_insensitive(self):
        known_duplicate_result_lower = services.email_is_unique(
            self.existing_user_data[1]['email'].lower()
        )
        self.assertFalse(known_duplicate_result_lower)

        known_duplicate_result_upper = services.email_is_unique(
            self.existing_user_data[1]['email'].upper()
            )
        self.assertFalse(known_duplicate_result_upper)

    def test_email_is_unique_excludes_specified_user(self):
        exclude_user = self.existing_user_instances[0]
        excluded_user_result = services.email_is_unique(
            self.existing_user_data[0]['email'],
            exclude_user=exclude_user
        )
        self.assertTrue(excluded_user_result)

    def test_username_is_unique(self):
        known_duplicate_result = services.username_is_unique(self.existing_user_data[1]['username'])
        self.assertFalse(known_duplicate_result)

        known_new_result = services.username_is_unique(self.new_user_data['username'])
        self.assertTrue(known_new_result)

    def test_username_is_unique_is_case_insensitive(self):
        known_duplicate_result_lower = services.username_is_unique(
            self.existing_user_data[1]['username'].lower()
        )
        self.assertFalse(known_duplicate_result_lower)

        known_duplicate_result_upper = services.username_is_unique(
            self.existing_user_data[1]['username'].upper()
            )
        self.assertFalse(known_duplicate_result_upper)

    def test_username_is_unique_excludes_specified_user(self):
        exclude_user = self.existing_user_instances[0]
        excluded_user_result = services.username_is_unique(
            self.existing_user_data[0]['username'],
            exclude_user=exclude_user
        )
        self.assertTrue(excluded_user_result)

    def test_find_user_by_username(self):
        known_user = services.find_user_by_username(self.existing_user_instances[0].username)
        self.assertEqual(known_user, self.existing_user_instances[0])

        known_user_case_insensitive = services.find_user_by_username(
            self.existing_user_instances[1].username.upper())
        self.assertEqual(known_user_case_insensitive, self.existing_user_instances[1])

        unknown_user = services.find_user_by_username('iamnotauser')
        self.assertIsNone(unknown_user)

    def test_find_user_by_email(self):
        known_user = services.find_user_by_email(self.existing_user_instances[0].email)
        self.assertEqual(known_user, self.existing_user_instances[0])

        known_user_case_insensitive = services.find_user_by_email(
            self.existing_user_instances[1].email.upper())
        self.assertEqual(known_user_case_insensitive, self.existing_user_instances[1])

        unknown_user = services.find_user_by_email('iamnotauser@gmail.com')
        self.assertIsNone(unknown_user)


class TestUserManagerUserCreationServices(UserServicesTestBase):
    def test_create_user_with_email_as_username(self):
        new_user = services.create_user_with_email(
            first_name=self.new_user_data['first_name'],
            last_name=self.new_user_data['last_name'],
            email=self.new_user_data['email'],
            password=self.new_user_data['password'],
        )

        self.assertIsNotNone(new_user)
        self.assertEqual(
            new_user.appuser.indexed_email,
            self.new_user_data['email'].lower(),
        )
        self.assertEqual(
            new_user.appuser.indexed_username,
            self.new_user_data['email'].lower(),
        )

        self.assertTrue(new_user.check_password(self.new_user_data['password']))

    def test_create_user_with_username(self):
        new_user = services.create_user_with_username(
            first_name=self.new_user_data['first_name'],
            last_name=self.new_user_data['last_name'],
            email=self.new_user_data['email'],
            username=self.new_user_data['username'],
            password=self.new_user_data['password'],
        )

        self.assertIsNotNone(new_user)
        self.assertEqual(
            new_user.appuser.indexed_email,
            self.new_user_data['email'].lower(),
        )
        self.assertEqual(
            new_user.appuser.indexed_username,
            self.new_user_data['username'].lower(),
        )

        self.assertTrue(new_user.check_password(self.new_user_data['password']))


class DemoUserTestCase(TestCase):
    def test_generate_test_user(self):
        demo_user = services.generate_demo_user()
        self.assertTrue(demo_user.project_set.count() > 1)
        self.assertTrue(demo_user.materialtype_set.count() > 1)
        self.assertTrue(demo_user.productionprocesstype_set.count() > 1)
        self.assertTrue(demo_user.appuser.is_demo)
        self.assertIsNotNone(demo_user.appuser.expiration)
