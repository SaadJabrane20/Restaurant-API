from rest_framework import serializers
from .models import Category, MenuItem, Order, OrderItem, Cart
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


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    class Meta:
        model = Order
        fields = ['id', 'user', 'delivery_crew', 'total', 'status', 'date', 'items']
        read_only_fields = ['id', 'user', 'total', 'date']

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
    