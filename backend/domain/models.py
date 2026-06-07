from django.db import models
from django.utils import timezone


class Employee(models.Model):
    employee_id = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=80)
    department = models.CharField(max_length=120)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "employees"

    def __str__(self):
        return f"{self.name} ({self.employee_id})"


class PointRule(models.Model):
    RULE_TYPE_CHOICES = [
        ("attendance", "考勤奖励"),
        ("performance", "绩效奖励"),
        ("anniversary", "入职周年"),
        ("festival", "节日福利"),
        ("other", "其他奖励"),
    ]

    name = models.CharField(max_length=120)
    rule_type = models.CharField(max_length=32, choices=RULE_TYPE_CHOICES)
    points = models.IntegerField()
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "point_rules"

    def __str__(self):
        return f"{self.name} (+{self.points}分)"


class PointAccount(models.Model):
    employee = models.OneToOneField(Employee, on_delete=models.CASCADE, related_name="point_account")
    balance = models.IntegerField(default=0)
    total_earned = models.IntegerField(default=0)
    total_spent = models.IntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "point_accounts"

    def __str__(self):
        return f"{self.employee.name} - 余额: {self.balance}"


class PointTransaction(models.Model):
    TRANSACTION_TYPE_CHOICES = [
        ("earn", "收入"),
        ("spend", "支出"),
    ]

    account = models.ForeignKey(PointAccount, on_delete=models.CASCADE, related_name="transactions")
    transaction_type = models.CharField(max_length=16, choices=TRANSACTION_TYPE_CHOICES)
    points = models.IntegerField()
    balance_after = models.IntegerField()
    rule = models.ForeignKey(PointRule, on_delete=models.SET_NULL, null=True, blank=True)
    source_description = models.CharField(max_length=255)
    operator = models.CharField(max_length=80, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "point_transactions"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["account", "-created_at"]),
        ]

    def __str__(self):
        sign = "+" if self.transaction_type == "earn" else "-"
        return f"{sign}{self.points} - {self.source_description}"
