from django.db import models
from django.contrib.auth.models import AbstractUser

"""
统一说明：
- 一个应用
- 一个 models.py
- 包含：用户、员工、客户、开票资料、订单、审批、PDF附件
"""


# =========================
# 用户（登录用）
# =========================
class User(AbstractUser):
    """
    系统用户
    普通用户 / 管理员
    """
    is_admin = models.BooleanField(default=False)

    def __str__(self):
        return self.username


# =========================
# 员工
# =========================
class Employee(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='employee'
    )
    name = models.CharField('姓名', max_length=50)
    phone = models.CharField('电话', max_length=20)
    position = models.CharField('职位', max_length=50)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


# =========================
# 开票资料
# =========================
class InvoiceInfo(models.Model):
    company_name = models.CharField('公司名称', max_length=100)
    tax_no = models.CharField('税号', max_length=50)
    company_address = models.CharField('公司地址', max_length=200)
    company_phone = models.CharField('公司电话', max_length=30)

    def __str__(self):
        return self.company_name


class Customer(models.Model):
    LEVEL_CHOICES = (
        ('A', 'A级'),
        ('B', 'B级'),
        ('C', 'C级'),
    )

    name = models.CharField('客户名称', max_length=50)
    contact_person = models.CharField('联系人', max_length=50)
    phone = models.CharField('联系电话', max_length=20)
    address = models.CharField('地址', max_length=200)
    payment_method = models.CharField('付款方式', max_length=50)
    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        verbose_name='员工'
    )
    level = models.CharField(
        '客户等级',
        max_length=2,
        choices=LEVEL_CHOICES,
        default='C'
    )

    invoice_info = models.ForeignKey(
        InvoiceInfo,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='开票资料'
    )

    total_amount = models.DecimalField(
        '消费总金额',
        max_digits=12,
        decimal_places=2,
        default=0
    )

    def __str__(self):
        return self.name


class OrderAttachment(models.Model):
    FILE_TYPE_CHOICES = (
        ('pdf', 'PDF'),
        ('image', '图片'),
        ('word', 'Word'),
        ('other', '其他'),
    )

    file = models.FileField(upload_to='order_files/')
    name = models.CharField(max_length=255)

    file_type = models.CharField(
        max_length=20,
        choices=FILE_TYPE_CHOICES,
        default='other'
    )

    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Order(models.Model):
    STATUS_CHOICES = (
        ('draft', '草稿'),
        ('pending', '审核中'),
        ('approved', '已审核'),
        ('completed', '已完成'),
        ('rejected', '驳回'),
    )
    
    order_no = models.CharField(max_length=50)
    flow_no = models.CharField('流水号', max_length=50, unique=True)
    
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    
    product = models.CharField('产品', max_length=100)
    price = models.DecimalField('单价', max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField('数量')
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft'
    )
    
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_orders'
    )
    
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_orders'
    )
    
    attachments = models.ManyToManyField(
        OrderAttachment,
        blank=True
    )
    
    submitted_at = models.DateTimeField(null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    @property
    def total_price(self):
        return self.price * self.quantity
