#!/usr/bin/env python3
"""
积分账户系统 - 自动化测试用例
测试内容：
1. 首次部署验证
2. 员工查余额
3. 近30天流水查询
4. 发放积分后流水同步
5. 数据一致性验证
"""

import json
import urllib.request
import urllib.error
import sys
from datetime import datetime, timedelta

BASE_URL = "http://localhost:29505/api"
TEST_EMPLOYEE_ID = "EMP001"
TEST_EMPLOYEE_NAME = "张三"


class bcolors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


test_results = []


def api_request(method, path, data=None):
    url = f"{BASE_URL}{path}"
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    body = json.dumps(data).encode() if data else None
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            resp_body = resp.read().decode()
            return resp.status, json.loads(resp_body) if resp_body else {}
    except urllib.error.HTTPError as e:
        err_body = e.read().decode()
        return e.code, json.loads(err_body) if err_body else {"error": str(e)}


def assert_equal(actual, expected, description):
    passed = actual == expected
    status = f"{bcolors.OKGREEN}✓ PASS{bcolors.ENDC}" if passed else f"{bcolors.FAIL}✗ FAIL{bcolors.ENDC}"
    test_results.append((description, passed, actual, expected))
    if not passed:
        print(f"  {status} {description}")
        print(f"    期望: {expected}")
        print(f"    实际: {actual}")
    else:
        print(f"  {status} {description}")
    return passed


def assert_true(condition, description):
    return assert_equal(condition, True, description)


def assert_in(item, container, description):
    return assert_equal(item in container, True, description)


def run_tests():
    print(f"\n{bcolors.BOLD}{bcolors.HEADER}============================================")
    print(f"  积分账户系统 - 自动化测试")
    print(f"============================================{bcolors.ENDC}")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"测试接口: {BASE_URL}")

    print(f"\n{bcolors.BOLD}{bcolors.OKBLUE}--- 测试用例 0: 健康检查 ---{bcolors.ENDC}")
    status, data = api_request("GET", "/health")
    assert_equal(status, 200, "健康检查接口返回200")

    print(f"\n{bcolors.BOLD}{bcolors.OKBLUE}--- 测试用例 1: 首次部署验证 ---{bcolors.ENDC}")
    status, data = api_request("GET", "/points/rules")
    assert_equal(status, 200, "规则列表接口返回200")
    assert_equal(data["success"], True, "规则列表返回success=true")
    assert_equal(len(data["data"]), 8, "初始化8条积分规则")

    rule_ids = [r["id"] for r in data["data"]]
    rule_names = [r["name"] for r in data["data"]]
    assert_in("考勤全勤奖", rule_names, "包含考勤全勤奖规则")
    assert_in("月度绩效优秀", rule_names, "包含月度绩效优秀规则")
    assert_in("春节福利", rule_names, "包含春节福利规则")

    print(f"\n{bcolors.BOLD}{bcolors.OKBLUE}--- 测试用例 2: 员工查账户余额 ---{bcolors.ENDC}")
    status, data = api_request("GET", f"/points/account/{TEST_EMPLOYEE_ID}")
    assert_equal(status, 200, "余额查询接口返回200")
    assert_equal(data["success"], True, "余额查询返回success=true")
    assert_equal(data["data"]["employee_id"], TEST_EMPLOYEE_ID, "员工ID正确")
    assert_equal(data["data"]["employee_name"], TEST_EMPLOYEE_NAME, "员工姓名正确")
    assert_equal(data["data"]["department"], "技术部", "部门正确")
    assert_equal(data["data"]["balance"], 0, "初始余额为0")
    assert_equal(data["data"]["total_earned"], 0, "累计收入初始为0")
    assert_equal(data["data"]["total_spent"], 0, "累计支出初始为0")
    assert_equal(data["data"]["recent_30d_earned"], 0, "近30天收入初始为0")
    assert_equal(data["data"]["recent_30d_spent"], 0, "近30天支出初始为0")

    print(f"\n{bcolors.BOLD}{bcolors.OKBLUE}--- 测试用例 3: 近30天流水查询（初始状态） ---{bcolors.ENDC}")
    status, data = api_request("GET", f"/points/transactions/{TEST_EMPLOYEE_ID}")
    assert_equal(status, 200, "流水查询接口返回200")
    assert_equal(data["success"], True, "流水查询返回success=true")
    assert_equal(data["total"], 0, "初始流水记录为0条")
    assert_equal(len(data["data"]), 0, "流水列表为空")

    print(f"\n{bcolors.BOLD}{bcolors.OKBLUE}--- 测试用例 4: 发放积分后流水同步 ---{bcolors.ENDC}")
    rule_attendance = next(r for r in data["data"] if r["name"] == "考勤全勤奖") if "data" in locals() and data["data"] else None
    if not rule_attendance:
        status, rules_data = api_request("GET", "/points/rules")
        rule_attendance = next(r for r in rules_data["data"] if r["name"] == "考勤全勤奖")
    rule_performance = next(r for r in rules_data["data"] if r["name"] == "月度绩效优秀")

    print("  发放第1笔：考勤全勤奖(100分)")
    status, grant1 = api_request("POST", "/points/grant", {
        "employee_id": TEST_EMPLOYEE_ID,
        "rule_id": rule_attendance["id"],
        "operator": "测试脚本"
    })
    assert_equal(status, 201, "发放第1笔返回201")
    assert_equal(grant1["success"], True, "发放第1笔success=true")
    assert_equal(grant1["points_granted"], 100, "发放积分100")
    assert_equal(grant1["new_balance"], 100, "发放后余额100")
    assert_equal(grant1["rule_name"], "考勤全勤奖", "来源规则正确")

    print("  发放第2笔：月度绩效优秀(200分)")
    status, grant2 = api_request("POST", "/points/grant", {
        "employee_id": TEST_EMPLOYEE_ID,
        "rule_id": rule_performance["id"],
        "operator": "测试脚本"
    })
    assert_equal(status, 201, "发放第2笔返回201")
    assert_equal(grant2["success"], True, "发放第2笔success=true")
    assert_equal(grant2["points_granted"], 200, "发放积分200")
    assert_equal(grant2["new_balance"], 300, "发放后余额300")

    print(f"\n{bcolors.BOLD}{bcolors.OKBLUE}--- 测试用例 5: 数据一致性验证 ---{bcolors.ENDC}")
    status, account_data = api_request("GET", f"/points/account/{TEST_EMPLOYEE_ID}")
    assert_equal(account_data["data"]["balance"], 300, "余额应等于100+200=300")
    assert_equal(account_data["data"]["total_earned"], 300, "累计收入等于300")
    assert_equal(account_data["data"]["recent_30d_earned"], 300, "近30天收入等于300")

    status, tx_data = api_request("GET", f"/points/transactions/{TEST_EMPLOYEE_ID}")
    assert_equal(tx_data["total"], 2, "流水记录应为2条")
    assert_equal(len(tx_data["data"]), 2, "流水列表有2条记录")

    tx1 = tx_data["data"][0]
    tx2 = tx_data["data"][1]

    assert_equal(tx1["transaction_type"], "earn", "最新流水类型为收入")
    assert_equal(tx1["points"], 200, "最新流水金额200")
    assert_equal(tx1["balance_after"], 300, "最新流水余额300")
    assert_equal(tx1["rule_name"], "月度绩效优秀", "最新流水来源规则正确")
    assert_equal(tx1["rule_type_label"], "绩效奖励", "最新流水规则类型正确")
    assert_equal(tx1["operator"], "测试脚本", "操作人正确")

    assert_equal(tx2["transaction_type"], "earn", "第2条流水类型为收入")
    assert_equal(tx2["points"], 100, "第2条流水金额100")
    assert_equal(tx2["balance_after"], 100, "第2条流水余额100")
    assert_equal(tx2["rule_name"], "考勤全勤奖", "第2条流水来源规则正确")
    assert_equal(tx2["rule_type_label"], "考勤奖励", "第2条流水规则类型正确")

    print(f"\n{bcolors.BOLD}{bcolors.OKBLUE}--- 测试用例 6: 事务一致性（模拟多员工发放） ---{bcolors.ENDC}")
    employees = ["EMP002", "EMP003", "EMP004", "EMP005"]
    for emp_id in employees:
        status, result = api_request("POST", "/points/grant", {
            "employee_id": emp_id,
            "rule_id": rule_attendance["id"],
            "operator": "批量发放"
        })
        assert_equal(status, 201, f"员工{emp_id}发放成功")
        assert_equal(result["new_balance"], 100, f"员工{emp_id}余额为100")

    for emp_id in employees:
        status, acc = api_request("GET", f"/points/account/{emp_id}")
        assert_equal(acc["data"]["balance"], 100, f"验证员工{emp_id}余额正确")
        status, tx = api_request("GET", f"/points/transactions/{emp_id}")
        assert_equal(tx["total"], 1, f"验证员工{emp_id}流水记录正确")

    print(f"\n{bcolors.BOLD}{bcolors.OKBLUE}--- 测试用例 7: 错误处理验证 ---{bcolors.ENDC}")
    status, err1 = api_request("POST", "/points/grant", {
        "employee_id": "INVALID",
        "rule_id": rule_attendance["id"]
    })
    assert_equal(status, 404, "不存在员工返回404")

    status, err2 = api_request("POST", "/points/grant", {
        "employee_id": TEST_EMPLOYEE_ID,
        "rule_id": 99999
    })
    assert_equal(status, 404, "不存在规则返回404")

    status, err3 = api_request("POST", "/points/grant", {})
    assert_equal(status, 400, "缺少参数返回400")

    print(f"\n{bcolors.BOLD}{bcolors.HEADER}============================================")
    print(f"  测试结果汇总")
    print(f"============================================{bcolors.ENDC}")

    passed = sum(1 for _, p, _, _ in test_results if p)
    total = len(test_results)
    success_rate = (passed / total * 100) if total > 0 else 0

    print(f"\n总用例数: {total}")
    print(f"通过: {bcolors.OKGREEN}{passed}{bcolors.ENDC}")
    print(f"失败: {bcolors.FAIL}{total - passed}{bcolors.ENDC}")
    print(f"通过率: {bcolors.BOLD}{success_rate:.1f}%{bcolors.ENDC}")

    if passed == total:
        print(f"\n{bcolors.OKGREEN}{bcolors.BOLD}🎉 所有测试用例全部通过！{bcolors.ENDC}")
        return 0
    else:
        print(f"\n{bcolors.FAIL}{bcolors.BOLD}❌ 存在失败的测试用例{bcolors.ENDC}")
        print("\n失败详情:")
        for desc, p, actual, expected in test_results:
            if not p:
                print(f"  ✗ {desc}")
                print(f"    期望: {expected}, 实际: {actual}")
        return 1


if __name__ == "__main__":
    try:
        sys.exit(run_tests())
    except Exception as e:
        print(f"{bcolors.FAIL}测试执行异常: {e}{bcolors.ENDC}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
