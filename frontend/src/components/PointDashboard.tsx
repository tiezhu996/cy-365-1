import { useState, useEffect } from "react";
import {
  Box,
  Typography,
  Tabs,
  Tab,
  TextField,
  MenuItem,
  CircularProgress,
  Alert,
  Grid,
  Paper,
} from "@mui/material";
import RefreshIcon from "@mui/icons-material/Refresh";
import { PointAccountCard } from "./PointAccountCard";
import { PointTransactionsTable } from "./PointTransactionsTable";
import { PointGrantForm } from "./PointGrantForm";
import { fetchPointAccount, fetchPointTransactions, fetchPointRules } from "../api/client";
import type {
  PointAccount,
  PointTransaction,
  PointRule,
  GrantPointsResponse,
} from "../types";

const MOCK_EMPLOYEES = [
  { id: "EMP001", name: "张三" },
  { id: "EMP002", name: "李四" },
  { id: "EMP003", name: "王五" },
  { id: "EMP004", name: "赵六" },
  { id: "EMP005", name: "钱七" },
];

interface TabPanelProps {
  children?: React.ReactNode;
  value: number;
  index: number;
}

function TabPanel({ children, value, index }: TabPanelProps) {
  if (value !== index) return null;
  return <Box sx={{ py: 3 }}>{children}</Box>;
}

export function PointDashboard() {
  const [activeTab, setActiveTab] = useState(0);
  const [selectedEmployee, setSelectedEmployee] = useState("EMP001");
  const [account, setAccount] = useState<PointAccount | null>(null);
  const [transactions, setTransactions] = useState<PointTransaction[]>([]);
  const [rules, setRules] = useState<PointRule[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadAccountData = async (employeeId: string) => {
    setLoading(true);
    setError(null);
    try {
      const [accountRes, transactionsRes] = await Promise.all([
        fetchPointAccount(employeeId),
        fetchPointTransactions(employeeId, 30),
      ]);
      setAccount(accountRes.data);
      setTransactions(transactionsRes.data);
    } catch (e) {
      setError(e instanceof Error ? e.message : "加载数据失败");
    } finally {
      setLoading(false);
    }
  };

  const loadRules = async () => {
    try {
      const res = await fetchPointRules();
      setRules(res.data);
    } catch (e) {
      console.error("加载规则失败", e);
    }
  };

  useEffect(() => {
    loadRules();
  }, []);

  useEffect(() => {
    loadAccountData(selectedEmployee);
  }, [selectedEmployee]);

  const handleGrantSuccess = (_result: GrantPointsResponse) => {
    loadAccountData(selectedEmployee);
  };

  const handleRefresh = () => {
    loadAccountData(selectedEmployee);
    loadRules();
  };

  return (
    <Box>
      <Box
        sx={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          mb: 3,
          flexWrap: "wrap",
          gap: 2,
        }}
      >
        <Box>
          <Typography variant="h5" sx={{ fontWeight: 700, mb: 0.5 }}>
            积分账户看板
          </Typography>
          <Typography variant="body2" color="text.secondary">
            查看账户余额和积分收支明细
          </Typography>
        </Box>
        <Box sx={{ display: "flex", gap: 2, alignItems: "center" }}>
          <TextField
            select
            label="查看员工"
            value={selectedEmployee}
            onChange={(e) => setSelectedEmployee(e.target.value)}
            size="small"
            sx={{ minWidth: 180 }}
          >
            {MOCK_EMPLOYEES.map((emp) => (
              <MenuItem key={emp.id} value={emp.id}>
                {emp.name} ({emp.id})
              </MenuItem>
            ))}
          </TextField>
          <button
            onClick={handleRefresh}
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 6,
              padding: "8px 16px",
              border: "1px solid #e4ddf4",
              borderRadius: 8,
              background: "white",
              cursor: "pointer",
              fontSize: 14,
            }}
          >
            <RefreshIcon sx={{ fontSize: 16 }} />
            刷新
          </button>
        </Box>
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {loading && !account ? (
        <Box sx={{ display: "flex", justifyContent: "center", py: 8 }}>
          <CircularProgress />
        </Box>
      ) : (
        <>
          <Grid container spacing={3}>
            <Grid item xs={12} md={5} lg={4}>
              {account && <PointAccountCard account={account} />}
            </Grid>
            <Grid item xs={12} md={7} lg={8}>
              <Paper elevation={0} sx={{ p: 3, height: "100%", minHeight: 280 }}>
                <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>
                  积分规则说明
                </Typography>
                <Box sx={{ display: "flex", flexWrap: "wrap", gap: 2 }}>
                  {rules.map((rule) => (
                    <Box
                      key={rule.id}
                      sx={{
                        p: 2,
                        borderRadius: 2,
                        border: "1px solid #e4ddf4",
                        minWidth: 200,
                        flex: 1,
                      }}
                    >
                      <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center", mb: 1 }}>
                        <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
                          {rule.name}
                        </Typography>
                        <Typography
                          variant="subtitle1"
                          sx={{ fontWeight: 700, color: "success.main" }}
                        >
                          +{rule.points}
                        </Typography>
                      </Box>
                      <Typography variant="caption" color="text.secondary">
                        {rule.rule_type_label}
                      </Typography>
                      <Typography variant="body2" sx={{ mt: 1, color: "text.secondary" }}>
                        {rule.description}
                      </Typography>
                    </Box>
                  ))}
                </Box>
              </Paper>
            </Grid>
          </Grid>

          <Box sx={{ mt: 3 }}>
            <Paper elevation={0} sx={{ bgcolor: "transparent" }}>
              <Tabs
                value={activeTab}
                onChange={(_, newValue) => setActiveTab(newValue)}
                sx={{
                  "& .MuiTab-root": { textTransform: "none", fontWeight: 600 },
                }}
              >
                <Tab label="收支流水" />
                <Tab label="积分发放" />
              </Tabs>
            </Paper>

            <TabPanel value={activeTab} index={0}>
              <PointTransactionsTable transactions={transactions} days={30} />
            </TabPanel>

            <TabPanel value={activeTab} index={1}>
              <Grid container spacing={3}>
                <Grid item xs={12} md={6}>
                  <PointGrantForm rules={rules} onSuccess={handleGrantSuccess} />
                </Grid>
                <Grid item xs={12} md={6}>
                  <Paper elevation={0} sx={{ p: 3, height: "100%" }}>
                    <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>
                      发放说明
                    </Typography>
                    <Box sx={{ display: "flex", flexDirection: "column", gap: 2 }}>
                      <Box sx={{ display: "flex", gap: 2, alignItems: "flex-start" }}>
                        <Box
                          sx={{
                            width: 24,
                            height: 24,
                            borderRadius: "50%",
                            bgcolor: "primary.main",
                            color: "white",
                            display: "flex",
                            alignItems: "center",
                            justifyContent: "center",
                            fontSize: 14,
                            fontWeight: 700,
                            flexShrink: 0,
                          }}
                        >
                          1
                        </Box>
                        <Box>
                          <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
                            选择员工和规则
                          </Typography>
                          <Typography variant="body2" color="text.secondary">
                            从列表中选择要发放积分的员工和对应的积分规则
                          </Typography>
                        </Box>
                      </Box>
                      <Box sx={{ display: "flex", gap: 2, alignItems: "flex-start" }}>
                        <Box
                          sx={{
                            width: 24,
                            height: 24,
                            borderRadius: "50%",
                            bgcolor: "primary.main",
                            color: "white",
                            display: "flex",
                            alignItems: "center",
                            justifyContent: "center",
                            fontSize: 14,
                            fontWeight: 700,
                            flexShrink: 0,
                          }}
                        >
                          2
                        </Box>
                        <Box>
                          <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
                            系统自动更新余额
                          </Typography>
                          <Typography variant="body2" color="text.secondary">
                            点击确认后，系统将使用数据库事务同时更新账户余额
                          </Typography>
                        </Box>
                      </Box>
                      <Box sx={{ display: "flex", gap: 2, alignItems: "flex-start" }}>
                        <Box
                          sx={{
                            width: 24,
                            height: 24,
                            borderRadius: "50%",
                            bgcolor: "primary.main",
                            color: "white",
                            display: "flex",
                            alignItems: "center",
                            justifyContent: "center",
                            fontSize: 14,
                            fontWeight: 700,
                            flexShrink: 0,
                          }}
                        >
                          3
                        </Box>
                        <Box>
                          <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
                            同步记录流水
                          </Typography>
                          <Typography variant="body2" color="text.secondary">
                            每笔发放都会记录详细的流水信息，包括来源规则、操作人、时间等，保证数据一致性和可追溯性
                          </Typography>
                        </Box>
                      </Box>
                    </Box>
                  </Paper>
                </Grid>
              </Grid>
            </TabPanel>
          </Box>
        </>
      )}
    </Box>
  );
}
