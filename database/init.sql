CREATE TABLE IF NOT EXISTS employees (
  id SERIAL PRIMARY KEY,
  employee_id VARCHAR(64) UNIQUE NOT NULL,
  name VARCHAR(80) NOT NULL,
  department VARCHAR(120) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS point_rules (
  id SERIAL PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  rule_type VARCHAR(32) NOT NULL,
  points INTEGER NOT NULL,
  description TEXT DEFAULT '',
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS point_accounts (
  id SERIAL PRIMARY KEY,
  employee_id INTEGER UNIQUE NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
  balance INTEGER DEFAULT 0,
  total_earned INTEGER DEFAULT 0,
  total_spent INTEGER DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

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

CREATE TABLE IF NOT EXISTS operation_records (
  id SERIAL PRIMARY KEY,
  module_name VARCHAR(120) NOT NULL,
  owner_name VARCHAR(80) NOT NULL,
  status VARCHAR(40) NOT NULL,
  metric VARCHAR(40) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO employees (employee_id, name, department) VALUES
('EMP001', '张三', '技术部'),
('EMP002', '李四', '产品部'),
('EMP003', '王五', '运营部'),
('EMP004', '赵六', '人力资源部'),
('EMP005', '钱七', '财务部')
ON CONFLICT (employee_id) DO NOTHING;

INSERT INTO point_rules (name, rule_type, points, description, is_active) VALUES
('考勤全勤奖', 'attendance', 100, '当月考勤全勤，无迟到早退缺勤记录', TRUE),
('月度绩效优秀', 'performance', 200, '月度绩效考核评定为优秀', TRUE),
('入职一周年', 'anniversary', 300, '入职满一周年纪念奖励', TRUE),
('入职三周年', 'anniversary', 500, '入职满三周年纪念奖励', TRUE),
('端午节福利', 'festival', 150, '2024年端午节员工福利', TRUE),
('中秋节福利', 'festival', 150, '2024年中秋节员工福利', TRUE),
('春节福利', 'festival', 500, '2025年春节员工福利', TRUE),
('推荐新人入职', 'other', 300, '成功推荐新员工入职满3个月', TRUE)
ON CONFLICT DO NOTHING;

INSERT INTO point_accounts (employee_id, balance, total_earned, total_spent)
SELECT id, 0, 0, 0 FROM employees
ON CONFLICT (employee_id) DO NOTHING;

INSERT INTO operation_records (module_name, owner_name, status, metric)
VALUES ('积分发放规则配置', '运营组', 'ready', '100%')
ON CONFLICT DO NOTHING;
