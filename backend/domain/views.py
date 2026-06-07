import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .services import (
    get_overview,
    get_account_balance,
    get_recent_transactions,
    grant_points,
    spend_points,
    list_active_rules,
)
from .errors import (
    EmployeeNotFoundError,
    RuleNotFoundError,
    InsufficientPointsError,
    InvalidTransactionError,
)


def health(_request):
    return JsonResponse({"status": "ok"})


def overview(_request):
    return JsonResponse(get_overview())


def _error_response(message: str, status: int = 400):
    return JsonResponse({"success": False, "error": message}, status=status)


@require_http_methods(["GET"])
def point_account_balance(request, employee_id):
    try:
        balance = get_account_balance(employee_id)
        return JsonResponse({"success": True, "data": balance})
    except EmployeeNotFoundError as e:
        return _error_response(str(e), 404)
    except Exception as e:
        return _error_response(f"查询失败: {str(e)}", 500)


@require_http_methods(["GET"])
def point_transactions(request, employee_id):
    try:
        days = int(request.GET.get("days", 30))
        transactions = get_recent_transactions(employee_id, days)
        return JsonResponse({
            "success": True,
            "data": transactions,
            "total": len(transactions)
        })
    except EmployeeNotFoundError as e:
        return _error_response(str(e), 404)
    except Exception as e:
        return _error_response(f"查询失败: {str(e)}", 500)


@csrf_exempt
@require_http_methods(["POST"])
def grant_points_view(request):
    try:
        body = json.loads(request.body)
        employee_id = body.get("employee_id")
        rule_id = body.get("rule_id")
        operator = body.get("operator", "system")

        if not employee_id or not rule_id:
            return _error_response("缺少必要参数: employee_id 或 rule_id", 400)

        result = grant_points(employee_id, rule_id, operator)
        return JsonResponse(result, status=201)
    except json.JSONDecodeError:
        return _error_response("请求体格式错误", 400)
    except EmployeeNotFoundError as e:
        return _error_response(str(e), 404)
    except RuleNotFoundError as e:
        return _error_response(str(e), 404)
    except Exception as e:
        return _error_response(f"发放失败: {str(e)}", 500)


@csrf_exempt
@require_http_methods(["POST"])
def spend_points_view(request):
    try:
        body = json.loads(request.body)
        employee_id = body.get("employee_id")
        points = body.get("points")
        description = body.get("description", "")
        operator = body.get("operator", "system")

        if not employee_id or not points:
            return _error_response("缺少必要参数: employee_id 或 points", 400)

        result = spend_points(employee_id, int(points), description, operator)
        return JsonResponse(result, status=201)
    except json.JSONDecodeError:
        return _error_response("请求体格式错误", 400)
    except EmployeeNotFoundError as e:
        return _error_response(str(e), 404)
    except InsufficientPointsError as e:
        return _error_response(str(e), 400)
    except InvalidTransactionError as e:
        return _error_response(str(e), 400)
    except Exception as e:
        return _error_response(f"消费失败: {str(e)}", 500)


@require_http_methods(["GET"])
def point_rules(_request):
    try:
        rules = list_active_rules()
        return JsonResponse({"success": True, "data": rules})
    except Exception as e:
        return _error_response(f"查询失败: {str(e)}", 500)
