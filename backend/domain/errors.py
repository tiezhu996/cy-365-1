class AppError(Exception):
    pass


class EmployeeNotFoundError(AppError):
    pass


class AccountNotFoundError(AppError):
    pass


class RuleNotFoundError(AppError):
    pass


class InsufficientPointsError(AppError):
    pass


class InvalidTransactionError(AppError):
    pass


ERROR_MESSAGES = {
    "overview_unavailable": "Overview data is unavailable",
}
