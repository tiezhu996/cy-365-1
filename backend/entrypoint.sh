#!/bin/bash
set -euo pipefail

log() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $1"
}

log "============================================"
log "  企业福利积分商城系统 - 后端启动"
log "============================================"

PORT=${PORT:-29505}

if [ -n "${DB_HOST:-}" ]; then
    log "等待数据库就绪 (host: $DB_HOST, port: ${DB_PORT:-5432})..."
    MAX_RETRIES=30
    RETRY_COUNT=0
    while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
        if python -c "
import sys
import psycopg2
try:
    conn = psycopg2.connect(
        host='$DB_HOST',
        port='${DB_PORT:-5432}',
        dbname='${DB_NAME:-app}',
        user='${DB_USER:-app}',
        password='${DB_PASSWORD:-app_pwd}',
        connect_timeout=2
    )
    conn.close()
    sys.exit(0)
except Exception as e:
    sys.exit(1)
" 2>/dev/null; then
            log "数据库连接成功！"
            break
        fi
        RETRY_COUNT=$((RETRY_COUNT + 1))
        log "数据库未就绪，重试中 ($RETRY_COUNT/$MAX_RETRIES)..."
        sleep 2
    done

    if [ $RETRY_COUNT -eq $MAX_RETRIES ]; then
        log "错误：无法连接到数据库，已超时"
        exit 1
    fi
else
    log "使用本地 SQLite 数据库"
fi

log "执行数据库迁移..."
python manage.py migrate --noinput
MIGRATE_EXIT=$?

if [ $MIGRATE_EXIT -ne 0 ]; then
    log "错误：数据库迁移失败"
    exit 1
fi
log "数据库迁移完成"

log "检查初始化数据..."
python -c "
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()
from domain.models import Employee, PointRule, PointAccount

emp_count = Employee.objects.count()
rule_count = PointRule.objects.filter(is_active=True).count()
acc_count = PointAccount.objects.count()

print(f'  员工数: {emp_count}')
print(f'  活跃规则数: {rule_count}')
print(f'  积分账户数: {acc_count}')
"

log "============================================"
log "  启动服务: 0.0.0.0:$PORT"
log "============================================"
exec gunicorn config.wsgi:application --bind "0.0.0.0:$PORT" --workers 2 --timeout 120
