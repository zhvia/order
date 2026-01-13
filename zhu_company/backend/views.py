import datetime
import json
import random

from rest_framework.exceptions import ValidationError
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from .models import *
from .serializers import *
from .permissions import IsAdminOrReadSelf


class EmployeeViewSet(ModelViewSet):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReadSelf]

    def get_serializer_class(self):
        if self.action == 'create':
            return EmployeeSerializer
        elif self.action in ['update', 'partial_update']:
            return EmployeeUpdateSerializer
        return EmployeeUpdateSerializer

    def get_queryset(self):
        user = self.request.user

        if user.is_superuser:
            return Employee.objects.all()

        return Employee.objects.filter(user=user)

    @action(detail=True, methods=['post'])
    def disable(self, request, pk=None):
        emp = self.get_object()
        emp.is_active = False
        emp.save()

        emp.user.is_active = False
        emp.user.save()

        return Response({'msg': '员工已禁用'})

    @action(detail=True, methods=['post'])
    def enable(self, request, pk=None):
        emp = self.get_object()
        emp.is_active = True
        emp.save()

        emp.user.is_active = True
        emp.user.save()

        return Response({'msg': '员工已启用'})

    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def reset_password(self, request, pk=None):
        employee = self.get_object()
        new_password = request.data.get('password')

        if not new_password:
            return Response({'error': '密码不能为空'}, status=400)

        employee.user.set_password(new_password)
        employee.user.save()
        return Response({'msg': '密码已重置'})
    

class CustomerViewSet(ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:
            return Customer.objects.all()
        return Customer.objects.filter(employee=user.employee)
    
    
class OrderAttachmentViewSet(ModelViewSet):
    queryset = OrderAttachment.objects.all()
    serializer_class = OrderAttachmentSerializer

    def perform_create(self, serializer):
        serializer.save(uploaded_by=self.request.user)


def generate_flow_no(prefix='ORD'):
    now = datetime.datetime.now()
    time_part = now.strftime('%Y%m%d%H%M%S') + f'{int(now.microsecond / 1000):03d}'
    rand_part = f'{random.randint(0, 999):03d}'
    return f'{prefix}{time_part}{rand_part}'


class OrderViewSet(ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:
            return Order.objects.all()
        return Order.objects.filter(employee__user=user)

    @action(detail=True, methods=['post'])
    def submit(self, request, pk=None):
        order = self.get_object()
        if order.status != 'draft':
            return Response({'error': '状态错误'}, status=400)
        order.status = 'pending'
        order.submitted_at = datetime.datetime.now()
        order.save()
        return Response({'msg': '提交成功'})

    @action(detail=True, methods=['post'], permission_classes=[IsAdminOrReadSelf])
    def approve(self, request, pk=None):
        order = self.get_object()
        order.status = 'approved'
        order.approved_by = request.user
        order.save()
        customer = order.customer
        customer.total_amount += order.total_price
        return Response({'msg': '审核通过'})

    @action(detail=True, methods=['post'], permission_classes=[IsAdminOrReadSelf])
    def reject(self, request, pk=None):
        order = self.get_object()
        order.status = 'rejected'
        order.save()
        return Response({'msg': '已驳回'})

    @action(detail=True, methods=['post'], permission_classes=[IsAdminOrReadSelf])
    def complete(self, request, pk=None):
        order = self.get_object()
        order.status = 'completed'
        order.save()

        customer = order.customer
        customer.total_amount += order.total_price
        customer.save()

        return Response({'msg': '订单完成'})
    
    def perform_update(self, serializer):
        user = self.request.user
        order = self.get_object()
        data = self.request.POST
        attachments = json.loads(data.get('attachments'))
        attachment_ids_list = [i.get('uid') for i in attachments]
        attachment_ids = self.request.FILES
        if attachment_ids:
            for k, v in attachment_ids.lists():
                file_data = json.loads(self.request.POST.get(k))
                file_data['file'] = v[0]
                file_data['uploaded_by'] = user
                obj = OrderAttachment.objects.create(**file_data)
                attachment_ids_list.append(obj.id)
        order.attachments.set(attachment_ids_list)
        # 审核中不可编辑
        if order.status == 'pending':
            raise ValidationError('审核中的订单不可修改')

        serializer.save()
    
    def perform_create(self, serializer):
        user = self.request.user
        order = serializer.save(
            created_by=user,
            employee=user.employee if not user.is_superuser else serializer.validated_data.get('employee'),
            flow_no=generate_flow_no()
        )
        attachment_ids = self.request.FILES
        if attachment_ids:
            attachment_ids_list = []
            for k, v in attachment_ids.lists():
                file_data = json.loads(self.request.POST.get(k))
                file_data['file'] = v[0]
                file_data['uploaded_by'] = user
                obj = OrderAttachment.objects.create(**file_data)
                attachment_ids_list.append(obj)
            # attachments = OrderAttachment.objects.filter(id__in=attachment_ids)
            order.attachments.set(attachment_ids_list)

    # 新增：查询所有 pending 状态的订单
    @action(detail=False, methods=['get'], url_path='pending')
    def pending_orders(self, request):
        """
        获取当前用户可见的、状态为 'pending' 的订单列表
        - 超级用户：查看所有 pending 订单
        - 普通员工：只看自己创建的 pending 订单
        """
        user = request.user

        queryset = Order.objects.filter(status='pending')

        if not user.is_superuser:
            # 普通用户只能看到自己员工关联的订单
            queryset = queryset.filter(employee__user=user)

        # 可选：按提交时间倒序排列
        queryset = queryset.order_by('-submitted_at')

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    

class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response({
            "id": user.id,
            "username": user.username,
            "is_staff": user.is_staff,
            "is_superuser": user.is_superuser
        })