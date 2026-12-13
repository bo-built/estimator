from decimal import Decimal

from django.db.models import Sum
from django.utils.functional import cached_property


class UserMetrics:
    ''' Non-database class for returning performance calculations for
        collection of user's completed projects
    '''

    def __init__(self, user):
        self.user = user
