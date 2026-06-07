import { API_BASE_URL } from "../constants/app";
import type {
  OverviewResponse,
  PointAccountResponse,
  PointTransactionsResponse,
  PointRulesResponse,
  GrantPointsRequest,
  GrantPointsResponse,
} from "../types";

export async function fetchOverview(): Promise<OverviewResponse> {
  const response = await fetch(`${API_BASE_URL}/overview`, {
    headers: { Accept: "application/json" },
  });

  if (!response.ok) {
    throw new Error(`Overview request failed: ${response.status}`);
  }

  return response.json() as Promise<OverviewResponse>;
}

export async function fetchPointAccount(employeeId: string): Promise<PointAccountResponse> {
  const response = await fetch(`${API_BASE_URL}/points/account/${employeeId}`, {
    headers: { Accept: "application/json" },
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({ error: "查询失败" }));
    throw new Error(errorData.error || `账户查询失败: ${response.status}`);
  }

  return response.json() as Promise<PointAccountResponse>;
}

export async function fetchPointTransactions(
  employeeId: string,
  days: number = 30
): Promise<PointTransactionsResponse> {
  const response = await fetch(
    `${API_BASE_URL}/points/transactions/${employeeId}?days=${days}`,
    {
      headers: { Accept: "application/json" },
    }
  );

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({ error: "查询失败" }));
    throw new Error(errorData.error || `流水查询失败: ${response.status}`);
  }

  return response.json() as Promise<PointTransactionsResponse>;
}

export async function fetchPointRules(): Promise<PointRulesResponse> {
  const response = await fetch(`${API_BASE_URL}/points/rules`, {
    headers: { Accept: "application/json" },
  });

  if (!response.ok) {
    throw new Error(`规则查询失败: ${response.status}`);
  }

  return response.json() as Promise<PointRulesResponse>;
}

export async function grantPoints(request: GrantPointsRequest): Promise<GrantPointsResponse> {
  const response = await fetch(`${API_BASE_URL}/points/grant`, {
    method: "POST",
    headers: {
      Accept: "application/json",
      "Content-Type": "application/json",
    },
    body: JSON.stringify(request),
  });

  const data = await response.json();
  if (!response.ok || !data.success) {
    throw new Error(data.error || `发放失败: ${response.status}`);
  }

  return data as Promise<GrantPointsResponse>;
}
