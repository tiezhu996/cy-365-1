from django.db import transaction, models
from django.utils import timezone
from datetime import timedelta
from .models import Employee, PointAccount, PointTransaction, PointRule
from .errors import (
    EmployeeNotFoundError,
    AccountNotFoundError,
    RuleNotFoundError,
    InsufficientPointsError,
    InvalidTransactionError,
)


def get_or_create_account(employee_id: str) -> PointAccount:
    try:
        employee = Employee.objects.get(employee_id=employee_id)
    except Employee.DoesNotExist:
        raise EmployeeNotFoundError(f"员工不存在: {employee_id}")

    account, created = PointAccount.objects.get_or_create(
        employee=employee,
        defaults={"balance": 0, "total_earned": 0, "total_spent": 0}
    )
    return account


def get_account_balance(employee_id: str) -> dict:
    account = get_or_create_account(employee_id)
    thirty_days_ago = timezone.now() - timedelta(days=30)

    recent_earned = account.transactions.filter(
        transaction_type="earn",
        created_at__gte=thirty_days_ago
    ).aggregate(total=models.Sum("points"))["total"] or 0

    recent_spent = account.transactions.filter(
        transaction_type="spend",
        created_at__gte=thirty_days_ago
    ).aggregate(total=models.Sum("points"))["total"] or 0

    return {
        "employee_id": account.employee.employee_id,
        "employee_name": account.employee.name,
        "department": account.employee.department,
        "balance": account.balance,
        "total_earned": account.total_earned,
        "total_spent": account.total_spent,
        "recent_30d_earned": recent_earned,
        "recent_30d_spent": recent_spent,
        "updated_at": account.updated_at.isoformat() if account.updated_at else None,
    }


def get_recent_transactions(employee_id: str, days: int = 30) -> list:
    account = get_or_create_account(employee_id)
    cutoff = timezone.now() - timedelta(days=days)

    transactions = account.transactions.filter(created_at__gte=cutoff)

    result = []
    for tx in transactions:
        result.append({
            "id": tx.id,
            "transaction_type": tx.transaction_type,
            "transaction_type_label": dict(PointTransaction.TRANSACTION_TYPE_CHOICES).get(tx.transaction_type, tx.transaction_type),
            "points": tx.points,
            "balance_after": tx.balance_after,
            "source_description": tx.source_description,
            "rule_name": tx.rule.name if tx.rule else None,
            "rule_type": tx.rule.rule_type if tx.rule else None,
            "rule_type_label": dict(PointRule.RULE_TYPE_CHOICES).get(tx.rule.rule_type, None) if tx.rule else None,
            "operator": tx.operator,
            "created_at": tx.created_at.isoformat(),
        })
    return result


@transaction.atomic
def grant_points(employee_id: str, rule_id: int, operator: str = "system") -> dict:
    try:
        rule = PointRule.objects.get(id=rule_id, is_active=True)
    except PointRule.DoesNotExist:
        raise RuleNotFoundError(f"积分规则不存在或未启用: {rule_id}")

    account = get_or_create_account(employee_id)

    account.balance += rule.points
    account.total_earned += rule.points
    account.save()

    transaction = PointTransaction.objects.create(
        account=account,
        transaction_type="earn",
        points=rule.points,
        balance_after=account.balance,
        rule=rule,
        source_description=rule.description or rule.name,
        operator=operator,
    )

    return {
        "success": True,
        "transaction_id": transaction.id,
        "employee_name": account.employee.name,
        "rule_name": rule.name,
        "points_granted": rule.points,
        "new_balance": account.balance,
        "created_at": transaction.created_at.isoformat(),
    }


@transaction.atomic
def spend_points(employee_id: str, points: int, description: str, operator: str = "system") -> dict:
    if points <= 0:
        raise InvalidTransactionError("积分数量必须大于0")

    account = get_or_create_account(employee_id)

    if account.balance < points:
        raise InsufficientPointsError(
            f"积分不足，当前余额: {account.balance}, 需要: {points}"
        )

    account.balance -= points
    account.total_spent += points
    account.save()

    transaction = PointTransaction.objects.create(
        account=account,
        transaction_type="spend",
        points=points,
        balance_after=account.balance,
        rule=None,
        source_description=description,
        operator=operator,
    )

    return {
        "success": True,
        "transaction_id": transaction.id,
        "employee_name": account.employee.name,
        "points_spent": points,
        "new_balance": account.balance,
        "created_at": transaction.created_at.isoformat(),
    }


def list_active_rules() -> list:
    rules = PointRule.objects.filter(is_active=True).order_by("-created_at")
    return [
        {
            "id": rule.id,
            "name": rule.name,
            "rule_type": rule.rule_type,
            "rule_type_label": dict(PointRule.RULE_TYPE_CHOICES).get(rule.rule_type, rule.rule_type),
            "points": rule.points,
            "description": rule.description,
        }
        for rule in rules
    ]


OVERVIEW = {
  "appName": "企业福利积分商城系统",
  "appCode": "ldwelfaremall",
  "description": "面向企业HR部门，提供员工福利积分发放、积分商城兑换和福利账单管理的一站式平台。",
  "features": [
    {
      "id": 1,
      "title": "积分发放规则配置",
      "description": "HR配置积分获取规则，如考勤全勤、绩效优秀、入职周年、节日福利等，系统自动计算并发放积分到员工账户。",
      "status": "已上线",
      "metric": "88%"
    },
    {
      "id": 2,
      "title": "积分商城商品上架",
      "description": "管理员上架可兑换商品（实物/虚拟卡券/服务），设置所需积分、库存数量和兑换限制（如每人限兑数量）。",
      "status": "排期中",
      "metric": "31 单"
    },
    {
      "id": 3,
      "title": "秒杀与限时兑换",
      "description": "设置限时秒杀活动，指定活动时段和库存，员工在活动期间抢购，先到先得，增强福利趣味性。",
      "status": "巡检中",
      "metric": "10 项"
    },
    {
      "id": 4,
      "title": "积分抽奖转盘",
      "description": "员工消耗积分参与抽奖，配置奖项概率和奖品池（积分/实物/谢谢参与），记录每次抽奖结果和中奖名单。",
      "status": "优化中",
      "metric": "4 级"
    },
    {
      "id": 5,
      "title": "订单发货与福利账单",
      "description": "兑换成功后生成订单，管理员处理发货并更新物流状态，HR可查看月度福利积分支出账单和兑换统计。",
      "status": "可导出",
      "metric": "28 条"
    }
  ],
  "kpis": [
    {
      "label": "今日处理",
      "value": "104",
      "trend": "+12%",
      "tone": "primary"
    },
    {
      "label": "预约/订单",
      "value": "40",
      "trend": "+8%",
      "tone": "warm"
    },
    {
      "label": "履约率",
      "value": "92%",
      "trend": "+3%",
      "tone": "cool"
    },
    {
      "label": "待处理",
      "value": "9",
      "trend": "需跟进",
      "tone": "neutral"
    }
  ],
  "records": [
    {
      "key": "ldwelfaremall-1",
      "name": "积分发放规则配置",
      "owner": "运营组",
      "status": "已上线",
      "metric": "88%",
      "priority": "高"
    },
    {
      "key": "ldwelfaremall-2",
      "name": "积分商城商品上架",
      "owner": "管理员",
      "status": "排期中",
      "metric": "31 单",
      "priority": "中"
    },
    {
      "key": "ldwelfaremall-3",
      "name": "秒杀与限时兑换",
      "owner": "服务台",
      "status": "巡检中",
      "metric": "10 项",
      "priority": "低"
    },
    {
      "key": "ldwelfaremall-4",
      "name": "积分抽奖转盘",
      "owner": "财务组",
      "status": "优化中",
      "metric": "4 级",
      "priority": "高"
    },
    {
      "key": "ldwelfaremall-5",
      "name": "订单发货与福利账单",
      "owner": "审核组",
      "status": "可导出",
      "metric": "28 条",
      "priority": "中"
    }
  ]
}

def get_overview():
    return OVERVIEW
