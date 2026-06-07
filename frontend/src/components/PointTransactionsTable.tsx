import {
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Chip,
  Typography,
  Box,
  IconButton,
  Tooltip,
} from "@mui/material";
import TrendingUpIcon from "@mui/icons-material/TrendingUp";
import TrendingDownIcon from "@mui/icons-material/TrendingDown";
import InfoOutlinedIcon from "@mui/icons-material/InfoOutlined";
import type { PointTransaction } from "../types";

interface PointTransactionsTableProps {
  transactions: PointTransaction[];
  days?: number;
}

function formatDateTime(isoString: string): string {
  const date = new Date(isoString);
  return date.toLocaleString("zh-CN", {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function getRuleTypeColor(ruleType: string | null): string {
  const colorMap: Record<string, string> = {
    attendance: "success",
    performance: "primary",
    anniversary: "warning",
    festival: "secondary",
    other: "default",
  };
  return ruleType ? (colorMap[ruleType] as string) : "default";
}

export function PointTransactionsTable({ transactions, days = 30 }: PointTransactionsTableProps) {
  return (
    <Box>
      <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center", mb: 2 }}>
        <Typography variant="h6" sx={{ fontWeight: 600 }}>
          近{days}天收支流水
        </Typography>
        <Chip label={`共 ${transactions.length} 条记录`} size="small" variant="outlined" />
      </Box>

      <TableContainer component={Paper} elevation={0} sx={{ bgcolor: "background.paper" }}>
        <Table size="small">
          <TableHead>
            <TableRow sx={{ "& th": { fontWeight: 600, bgcolor: "rgba(106, 78, 178, 0.06)" } }}>
              <TableCell>时间</TableCell>
              <TableCell>类型</TableCell>
              <TableCell>积分</TableCell>
              <TableCell>来源规则</TableCell>
              <TableCell>说明</TableCell>
              <TableCell align="right">变动后余额</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {transactions.length === 0 ? (
              <TableRow>
                <TableCell colSpan={6} align="center" sx={{ py: 4 }}>
                  <Typography color="text.secondary">暂无收支记录</Typography>
                </TableCell>
              </TableRow>
            ) : (
              transactions.map((tx) => (
                <TableRow
                  key={tx.id}
                  sx={{
                    "&:hover": { bgcolor: "rgba(106, 78, 178, 0.03)" },
                    transition: "background-color 0.2s",
                  }}
                >
                  <TableCell sx={{ fontSize: "0.875rem" }}>
                    {formatDateTime(tx.created_at)}
                  </TableCell>
                  <TableCell>
                    <Chip
                      icon={tx.transaction_type === "earn" ? <TrendingUpIcon sx={{ fontSize: 14 }} /> : <TrendingDownIcon sx={{ fontSize: 14 }} />}
                      label={tx.transaction_type_label}
                      color={tx.transaction_type === "earn" ? "success" : "error"}
                      size="small"
                      variant="filled"
                    />
                  </TableCell>
                  <TableCell
                    sx={{
                      fontWeight: 700,
                      fontSize: "1rem",
                      color: tx.transaction_type === "earn" ? "success.main" : "error.main",
                    }}
                  >
                    {tx.transaction_type === "earn" ? "+" : "-"}{tx.points}
                  </TableCell>
                  <TableCell>
                    {tx.rule_name ? (
                      <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
                        <Chip
                          label={tx.rule_type_label}
                          size="small"
                          color={getRuleTypeColor(tx.rule_type) as any}
                          variant="outlined"
                        />
                        <Typography variant="body2">{tx.rule_name}</Typography>
                      </Box>
                    ) : (
                      <Typography variant="body2" color="text.secondary">-</Typography>
                    )}
                  </TableCell>
                  <TableCell sx={{ maxWidth: 280 }}>
                    <Box sx={{ display: "flex", alignItems: "center", gap: 0.5 }}>
                      <Typography variant="body2" noWrap sx={{ maxWidth: 240 }}>
                        {tx.source_description}
                      </Typography>
                      {tx.source_description.length > 20 && (
                        <Tooltip title={tx.source_description} placement="top">
                          <IconButton size="small" sx={{ p: 0.2 }}>
                            <InfoOutlinedIcon sx={{ fontSize: 14 }} />
                          </IconButton>
                        </Tooltip>
                      )}
                    </Box>
                  </TableCell>
                  <TableCell align="right" sx={{ fontWeight: 600 }}>
                    {tx.balance_after.toLocaleString()}
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </TableContainer>
    </Box>
  );
}
