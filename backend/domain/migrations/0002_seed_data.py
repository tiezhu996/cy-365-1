from django.db import migrations


def seed_initial_data(apps, schema_editor):
    Employee = apps.get_model("domain", "Employee")
    PointRule = apps.get_model("domain", "PointRule")
    PointAccount = apps.get_model("domain", "PointAccount")

    employees = [
        Employee(employee_id="EMP001", name="张三", department="技术部"),
        Employee(employee_id="EMP002", name="李四", department="产品部"),
        Employee(employee_id="EMP003", name="王五", department="运营部"),
        Employee(employee_id="EMP004", name="赵六", department="人力资源部"),
        Employee(employee_id="EMP005", name="钱七", department="财务部"),
    ]
    Employee.objects.bulk_create(employees, ignore_conflicts=True)

    rules = [
        PointRule(name="考勤全勤奖", rule_type="attendance", points=100, description="当月考勤全勤，无迟到早退缺勤记录", is_active=True),
        PointRule(name="月度绩效优秀", rule_type="performance", points=200, description="月度绩效考核评定为优秀", is_active=True),
        PointRule(name="入职一周年", rule_type="anniversary", points=300, description="入职满一周年纪念奖励", is_active=True),
        PointRule(name="入职三周年", rule_type="anniversary", points=500, description="入职满三周年纪念奖励", is_active=True),
        PointRule(name="端午节福利", rule_type="festival", points=150, description="2024年端午节员工福利", is_active=True),
        PointRule(name="中秋节福利", rule_type="festival", points=150, description="2024年中秋节员工福利", is_active=True),
        PointRule(name="春节福利", rule_type="festival", points=500, description="2025年春节员工福利", is_active=True),
        PointRule(name="推荐新人入职", rule_type="other", points=300, description="成功推荐新员工入职满3个月", is_active=True),
    ]
    PointRule.objects.bulk_create(rules, ignore_conflicts=True)

    for emp in Employee.objects.all():
        PointAccount.objects.get_or_create(
            employee=emp,
            defaults={"balance": 0, "total_earned": 0, "total_spent": 0}
        )


class Migration(migrations.Migration):

    dependencies = [
        ("domain", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_initial_data),
    ]
