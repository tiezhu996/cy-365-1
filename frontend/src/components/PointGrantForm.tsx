import { useState } from "react";
import {
  Card,
  CardContent,
  Typography,
  Box,
  TextField,
  MenuItem,
  Button,
  Alert,
  CircularProgress,
  Chip,
  Divider,
} from "@mui/material";
import SendIcon from "@mui/icons-material/Send";
import CheckCircleOutlineIcon from "@mui/icons-material/CheckCircleOutline";
import type { PointRule, GrantPointsResponse } from "../types";
import { grantPoints } from "../api/client";

interface PointGrantFormProps {
  rules: PointRule[];
  onSuccess?: (result: GrantPointsResponse) => void;
}

const MOCK_EMPLOYEES = [
  { id: "EMP001", name: "张三 - 技术部" },
  { id: "EMP002", name: "李四 - 产品部" },
  { id: "EMP003", name: "王五 - 运营部" },
  { id: "EMP004", name: "赵六 - 人力资源部" },
  { id: "EMP005", name: "钱七 - 财务部" },
];

export function PointGrantForm({ rules, onSuccess }: PointGrantFormProps) {
  const [employeeId, setEmployeeId] = useState("");
  const [ruleId, setRuleId] = useState<number | "">("");
  const [operator, setOperator] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<GrantPointsResponse | null>(null);

  const handleSubmit = async () => {
    if (!employeeId || !ruleId) return;

    setLoading(true);
    setError(null);
    setSuccess(null);

    try {
      const result = await grantPoints({
        employee_id: employeeId,
        rule_id: Number(ruleId),
        operator: operator || "HR管理员",
      });
      setSuccess(result);
      setEmployeeId("");
      setRuleId("");
      onSuccess?.(result);
    } catch (e) {
      setError(e instanceof Error ? e.message : "发放失败");
    } finally {
      setLoading(false);
    }
  };

  const selectedRule = rules.find((r) => r.id === ruleId);

  return (
    <Card elevation={0} sx={{ height: "100%" }}>
      <CardContent sx={{ p: 3 }}>
        <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>
          积分发放
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
          选择员工和发放规则，系统将自动更新账户余额并记录流水
        </Typography>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        {success && (
          <Alert
            severity="success"
            icon={<CheckCircleOutlineIcon />}
            sx={{ mb: 2 }}
          >
            <Box>
              <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
                发放成功！
              </Typography>
              <Typography variant="body2">
                {success.employee_name} 获得 {success.points_granted} 积分
                （{success.rule_name}），当前余额：{success.new_balance}
              </Typography>
            </Box>
          </Alert>
        )}

        <Box sx={{ display: "flex", flexDirection: "column", gap: 2 }}>
          <TextField
            select
            label="选择员工"
            value={employeeId}
            onChange={(e) => setEmployeeId(e.target.value)}
            size="small"
            fullWidth
          >
            {MOCK_EMPLOYEES.map((emp) => (
              <MenuItem key={emp.id} value={emp.id}>
                {emp.name}
              </MenuItem>
            ))}
          </TextField>

          <TextField
            select
            label="选择发放规则"
            value={ruleId}
            onChange={(e) => setRuleId(e.target.value ? Number(e.target.value) : "")}
            size="small"
            fullWidth
          >
            {rules.map((rule) => (
              <MenuItem key={rule.id} value={rule.id}>
                <Box sx={{ display: "flex", alignItems: "center", gap: 1, width: "100%" }}>
                  <Chip
                    label={rule.rule_type_label}
                    size="small"
                    variant="outlined"
                    color="primary"
                  />
                  <span>{rule.name}</span>
                  <Chip
                    label={`+${rule.points}分`}
                    size="small"
                    color="success"
                    sx={{ ml: "auto" }}
                  />
                </Box>
              </MenuItem>
            ))}
          </TextField>

          {selectedRule && (
            <Box
              sx={{
                p: 2,
                bgcolor: "rgba(106, 78, 178, 0.06)",
                borderRadius: 1,
              }}
            >
              <Typography variant="body2" color="text.secondary">
                规则说明：{selectedRule.description || selectedRule.name}
              </Typography>
            </Box>
          )}

          <TextField
            label="操作人（可选）"
            value={operator}
            onChange={(e) => setOperator(e.target.value)}
            size="small"
            placeholder="默认为 HR管理员"
            fullWidth
          />

          <Divider sx={{ my: 1 }} />

          <Button
            variant="contained"
            onClick={handleSubmit}
            disabled={!employeeId || !ruleId || loading}
            startIcon={loading ? <CircularProgress size={16} /> : <SendIcon />}
            fullWidth
            sx={{ py: 1.2 }}
          >
            {loading ? "发放中..." : "确认发放"}
          </Button>

          <Typography variant="caption" color="text.secondary" sx={{ textAlign: "center" }}>
            发放完成后，系统将自动同步更新账户余额和流水记录
          </Typography>
        </Box>
      </CardContent>
    </Card>
  );
}
