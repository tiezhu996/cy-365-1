export interface FeatureItem {
  id: number;
  title: string;
  description: string;
  status: string;
  metric: string;
}

export interface KpiItem {
  label: string;
  value: string;
  trend: string;
  tone: string;
}

export interface OperationRecord {
  key: string;
  name: string;
  owner: string;
  status: string;
  metric: string;
  priority: string;
}

export interface OverviewResponse {
  appName: string;
  appCode: string;
  description: string;
  features: FeatureItem[];
  kpis: KpiItem[];
  records: OperationRecord[];
}

export interface PointAccount {
  employee_id: string;
  employee_name: string;
  department: string;
  balance: number;
  total_earned: number;
  total_spent: number;
  recent_30d_earned: number;
  recent_30d_spent: number;
  updated_at: string | null;
}

export interface PointRule {
  id: number;
  name: string;
  rule_type: string;
  rule_type_label: string;
  points: number;
  description: string;
}

export interface PointTransaction {
  id: number;
  transaction_type: "earn" | "spend";
  transaction_type_label: string;
  points: number;
  balance_after: number;
  source_description: string;
  rule_name: string | null;
  rule_type: string | null;
  rule_type_label: string | null;
  operator: string;
  created_at: string;
}

export interface PointAccountResponse {
  success: boolean;
  data: PointAccount;
  error?: string;
}

export interface PointTransactionsResponse {
  success: boolean;
  data: PointTransaction[];
  total: number;
  error?: string;
}

export interface PointRulesResponse {
  success: boolean;
  data: PointRule[];
  error?: string;
}

export interface GrantPointsRequest {
  employee_id: string;
  rule_id: number;
  operator?: string;
}

export interface GrantPointsResponse {
  success: boolean;
  transaction_id: number;
  employee_name: string;
  rule_name: string;
  points_granted: number;
  new_balance: number;
  created_at: string;
  error?: string;
}
