from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet

from .models import *


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'is_admin', 'is_superuser']
        

class EmployeeSerializer(serializers.ModelSerializer):
    # 创建/修改账号用（可选）
    username = serializers.CharField(write_only=True, required=False)
    password = serializers.CharField(write_only=True, required=False)

    # 返回用
    user_name = serializers.CharField(
        source='user.username',
        read_only=True
    )

    class Meta:
        model = Employee
        fields = (
            'id',
            'name',
            'phone',
            'position',
            'user_name',
            'username',
            'password',
            'is_active',
        )

    def perform_create(self, serializer):
        if self.request.user.is_superuser:
            serializer.save()
        else:
            serializer.save(employee=self.request.user.employee)

    def create(self, validated_data):
        request = self.context['request']

        if not request.user.is_superuser:
            raise serializers.ValidationError('只有管理员可以创建员工')

        username = validated_data.pop('username', None)
        password = validated_data.pop('password', None)

        if not username or not password:
            raise serializers.ValidationError('创建员工必须提供账号和密码')

        # 1️⃣ 创建 User
        user = User.objects.create_user(
            username=username,
            password=password
        )

        # 2️⃣ 创建 Employee
        employee = Employee.objects.create(
            user=user,
            **validated_data
        )

        return employee


class EmployeeUpdateSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Employee
        fields = ('id', 'name', 'phone', 'position', 'user_name', 'is_active')


class InvoiceInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = InvoiceInfo
        fields = '__all__'


class CustomerSerializer(serializers.ModelSerializer):
    has_done_order = serializers.SerializerMethodField()
    employee_name = serializers.CharField(
        source='employee.name',
        read_only=True
    )

    class Meta:
        model = Customer
        fields = '__all__'
        read_only_fields = ('total_amount', )

    def create(self, validated_data):
        request = self.context['request']

        # 自动绑定当前员工
        if not request.user.is_superuser:
            validated_data['employee'] = request.user.employee

        # invoice_info 允许为空
        if 'invoice_info' not in validated_data:
            validated_data['invoice_info'] = None

        return super().create(validated_data)

    def get_has_done_order(self, obj):
        return obj.order_set.filter(status='done').exists()
    

class OrderAttachmentSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()
    uploaded_by_name = serializers.CharField(
        source='uploaded_by.username',
        read_only=True
    )

    class Meta:
        model = OrderAttachment
        fields = (
            'id',
            'name',
            'file',
            'file_url',
            'file_type',
            'uploaded_by_name',
            'uploaded_at'
        )

    def get_file_url(self, obj):
        request = self.context.get('request')
        return request.build_absolute_uri(obj.file.url)


class OrderSerializer(serializers.ModelSerializer):
    attachments = OrderAttachmentSerializer(many=True, read_only=True)
    total_price = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = Order
        fields = '__all__'
        read_only_fields = ('flow_no', 'created_by')

