import { Card, CardContent, Typography, Box, Chip, Divider } from "@mui/material";
import TrendingUpIcon from "@mui/icons-material/TrendingUp";
import TrendingDownIcon from "@mui/icons-material/TrendingDown";
import AccountBalanceWalletIcon from "@mui/icons-material/AccountBalanceWallet";
import type { PointAccount } from "../types";

interface PointAccountCardProps {
  account: PointAccount;
}

export function PointAccountCard({ account }: PointAccountCardProps) {
  return (
    <Card elevation={0} sx={{ background: "linear-gradient(135deg, #6a4eb2 0%, #8b6fd1 100%)", color: "white" }}>
      <CardContent sx={{ p: 3 }}>
        <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", mb: 2 }}>
          <Box>
            <Typography variant="subtitle2" sx={{ opacity: 0.9, mb: 0.5 }}>
              {account.department}
            </Typography>
            <Typography variant="h6" sx={{ fontWeight: 600 }}>
              {account.employee_name}
            </Typography>
            <Typography variant="caption" sx={{ opacity: 0.8 }}>
              工号: {account.employee_id}
            </Typography>
          </Box>
          <Box sx={{ p: 1.5, bgcolor: "rgba(255,255,255,0.15)", borderRadius: 2 }}>
            <AccountBalanceWalletIcon sx={{ fontSize: 32 }} />
          </Box>
        </Box>

        <Divider sx={{ borderColor: "rgba(255,255,255,0.2)", my: 2 }} />

        <Box sx={{ mb: 2 }}>
          <Typography variant="subtitle2" sx={{ opacity: 0.9, mb: 0.5 }}>
            当前积分余额
          </Typography>
          <Typography variant="h3" sx={{ fontWeight: 800 }}>
            {account.balance.toLocaleString()}
          </Typography>
        </Box>

        <Box sx={{ display: "flex", gap: 2, mt: 3 }}>
          <Box sx={{ flex: 1 }}>
            <Chip
              icon={<TrendingUpIcon sx={{ fontSize: 16 }} />}
              label={`+${account.recent_30d_earned.toLocaleString()}`}
              sx={{
                bgcolor: "rgba(187, 247, 208, 0.25)",
                color: "#bbf7d0",
                fontWeight: 600,
                mb: 1,
              }}
              size="small"
            />
            <Typography variant="caption" sx={{ opacity: 0.8 }}>
              近30天收入
            </Typography>
          </Box>
          <Box sx={{ flex: 1 }}>
            <Chip
              icon={<TrendingDownIcon sx={{ fontSize: 16 }} />}
              label={`-${account.recent_30d_spent.toLocaleString()}`}
              sx={{
                bgcolor: "rgba(254, 202, 202, 0.25)",
                color: "#fecaca",
                fontWeight: 600,
                mb: 1,
              }}
              size="small"
            />
            <Typography variant="caption" sx={{ opacity: 0.8 }}>
              近30天支出
            </Typography>
          </Box>
        </Box>

        <Box sx={{ display: "flex", justifyContent: "space-between", mt: 3, pt: 2, borderTop: "1px solid rgba(255,255,255,0.1)" }}>
          <Box>
            <Typography variant="caption" sx={{ opacity: 0.7 }}>累计获得</Typography>
            <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>{account.total_earned.toLocaleString()}</Typography>
          </Box>
          <Box>
            <Typography variant="caption" sx={{ opacity: 0.7 }}>累计消费</Typography>
            <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>{account.total_spent.toLocaleString()}</Typography>
          </Box>
        </Box>
      </CardContent>
    </Card>
  );
}
