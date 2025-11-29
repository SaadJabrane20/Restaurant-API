from django.shortcuts import render
from rest_framework import viewsets
from .models import Category, MenuItem, Order, OrderItem, Cart
from .serializers import CategorySerializer, MenuItemSerializer, OrderSerializer, OrderItemSerializer, CartSerializer
from .permissions import IsManager, IsDeliveryCrew, IsManagerOrDeliveryCrew, IsOrderOwnerOrDeliveryCrew, IsCustomer
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAuthenticatedOrReadOnly
# Create your views here.

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    def get_permissions(self):
        if self.request.method in ['GET', 'HEAD', 'OPTIONS']:
            return [AllowAny()]
        return [IsManager()]

class MenuItemViewSet(viewsets.ModelViewSet):
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer
    def get_permissions(self):
        if self.request.method in ['GET', 'HEAD', 'OPTIONS']:
            return [AllowAny()]
        return [IsManager()]
    
class CartViewSet(viewsets.ModelViewSet):
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated, IsCustomer]

    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer

    def get_permissions(self):
        if self.request.method in ['GET', 'HEAD', 'OPTIONS']:
            return [IsAuthenticated()]
        elif self.request.method in ['POST']:
            return [IsAuthenticated(), IsCustomer()]
        else:
            return [IsAuthenticated(), IsManagerOrDeliveryCrew()]

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='Managers').exists():
            return Order.objects.all()
        elif user.groups.filter(name='Delivery Crew').exists():
            return Order.objects.filter(delivery_crew=user)
        else:
            return Order.objects.filter(user=user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class OrderItemViewSet(viewsets.ModelViewSet):
    serializer_class = OrderItemSerializer
    permission_classes = [IsAuthenticated, IsOrderOwnerOrDeliveryCrew]

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='Managers').exists():
            return OrderItem.objects.all()
        elif user.groups.filter(name='Delivery Crew').exists():
            return OrderItem.objects.filter(order__delivery_crew=user)
        else:
            return OrderItem.objects.filter(order__user=user)