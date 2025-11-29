from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsManager(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_authenticated and request.user.groups.filter(name='Managers').exists()
    
class IsDeliveryCrew(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_authenticated and request.user.groups.filter(name='Delivery Crew').exists()

class IsManagerOrDeliveryCrew(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        is_manager = request.user.is_authenticated and request.user.groups.filter(name='Managers').exists()
        is_delivery_crew = request.user.is_authenticated and request.user.groups.filter(name='Delivery Crew').exists()
        return is_manager or is_delivery_crew
    
class IsOrderOwnerOrDeliveryCrew(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        is_delivery_crew = request.user.is_authenticated and request.user.groups.filter(name='Delivery Crew').exists()
        is_owner = obj.user == request.user
        return is_owner or is_delivery_crew

class IsCustomer(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        is_customer = request.user.is_authenticated \
              and not request.user.groups.filter(name__in=['Managers', 'Delivery Crew']).exists()\
              and not request.user.is_staff
        return is_customer