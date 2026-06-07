-- ============================================================
-- 企业福利积分商城系统 - 数据库表结构参考
-- 注意：实际部署时使用 Django migrations 自动建表和初始化数据
-- 本文件仅作为 schema 参考文档，不自动执行
-- ============================================================

-- 员工表
CREATE TABLE IF NOT EXISTS employees (
  id SERIAL PRIMARY KEY,
  employee_id VARCHAR(64) UNIQUE NOT NULL,
  name VARCHAR(80) NOT NULL,
  department VARCHAR(120) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 积分规则表
CREATE TABLE IF NOT EXISTS point_rules (
  id SERIAL PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  rule_type VARCHAR(32) NOT NULL,
  points INTEGER NOT NULL,
  description TEXT DEFAULT '',
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 积分账户表
CREATE TABLE IF NOT EXISTS point_accounts (
  id SERIAL PRIMARY KEY,
  employee_id INTEGER UNIQUE NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
  balance INTEGER DEFAULT 0,
  total_earned INTEGER DEFAULT 0,
  total_spent INTEGER DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 积分流水表
CREATE TABLE IF NOT EXISTS point_transactions (
  id SERIAL PRIMARY KEY,
  account_id INTEGER NOT NULL REFERENCES point_accounts(id) ON DELETE CASCADE,
  transaction_type VARCHAR(16) NOT NULL,
  points INTEGER NOT NULL,
  balance_after INTEGER NOT NULL,
  rule_id INTEGER REFERENCES point_rules(id) ON DELETE SET NULL,
  source_description VARCHAR(255) NOT NULL,
  operator VARCHAR(80) DEFAULT '',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_point_transactions_account_created
  ON point_transactions(account_id, created_at DESC);

-- 运营记录表（原有）
CREATE TABLE IF NOT EXISTS operation_records (
  id SERIAL PRIMARY KEY,
  module_name VARCHAR(120) NOT NULL,
  owner_name VARCHAR(80) NOT NULL,
  status VARCHAR(40) NOT NULL,
  metric VARCHAR(40) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
