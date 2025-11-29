from rest_framework import serializers
from .models import Category, MenuItem, Order, OrderItem, Cart
from django.contrib.auth.models import Group
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"

class MenuItemSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only = True)
    category_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = MenuItem
        fields = ['id','title', 'price', 'category', 'category_id', 'featured']

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Price must not be lesser than 0.")
        return value
    
    def validate_title(self, value):
        if not value or value.strip() == "":
            raise serializers.ValidationError("Title must exist.")
        return value
    
    def validate_category_id(self, value):
        if not Category.objects.filter(id=value).exists():
            raise serializers.ValidationError("Category does not exist.")
        return value
    
    def validate_featured(self, value):
        if not isinstance(value, bool):
            raise serializers.ValidationError("Featured must be True or False.")
        return value 
    
    def create(self, validated_data):
        category_id = validated_data.pop("category_id")
        category = Category.objects.get(id=category_id)
        return MenuItem.objects.create(category=category, **validated_data)

    def update(self, instance, validated_data):
        if "category_id" in validated_data:
            category_id = validated_data.pop("category_id")
            instance.category = Category.objects.get(id=category_id)
        return super().update(instance, validated_data)
    
class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['id', 'menuitem', 'quantity', 'unit_price', 'price']
        read_only_fields = ['unit_price', 'price']

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError("Quantity must be greater than 0.")
        return value
    def create(self, validated_data):
        menuitem = validated_data['menuitem']
        quantity = validated_data['quantity']

        validated_data['unit_price'] = menuitem.price
        validated_data['price'] = menuitem.price * quantity

        return super().create(validated_data)


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    class Meta:
        model = Order
        fields = ['id', 'user', 'delivery_crew', 'total', 'status', 'date', 'items']
        read_only_fields = ['id', 'user', 'total', 'date']
    def validate_delivery_crew(self, value):
        if value:
            try:
                group = Group.objects.get(name='Delivery Crew')
            except Group.DoesNotExist:
                raise serializers.ValidationError("Delivery Crew group does not exist. Create it first.")

            if not group.user_set.filter(id=value.id).exists():
                raise serializers.ValidationError("User is not in Delivery Crew group.")

        return value
    
class CartSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cart
        fields = ['id', 'menuitem', 'quantity', 'unit_price', 'price']
        read_only_fields = ['id', 'unit_price', 'price']

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError("Quantity must be greater than 0.")
        return value

    def validate(self, attrs):
        user = self.context['request'].user
        menuitem = attrs['menuitem']
        if Cart.objects.filter(user=user, menuitem=menuitem).exists():
            raise serializers.ValidationError("Item already in cart.")
        return attrs
    
    def create(self, validated_data):
        user = self.context['request'].user
        menuitem = validated_data['menuitem']
        quantity = validated_data['quantity']

        validated_data['user'] = user
        validated_data['unit_price'] = menuitem.price
        validated_data['price'] = menuitem.price * quantity

        return super().create(validated_data)