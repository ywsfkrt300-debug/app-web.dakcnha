import sqlite3
import os
from datetime import datetime

DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'app.db')

def init_database():
    """إنشاء قاعدة البيانات والجداول الأساسية"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # جدول الأجهزة
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS devices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id TEXT UNIQUE NOT NULL,
            device_name TEXT NOT NULL,
            device_model TEXT,
            android_version TEXT,
            owner_telegram_id INTEGER,
            status TEXT DEFAULT 'active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # جدول التطبيقات
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            package_name TEXT UNIQUE NOT NULL,
            app_name TEXT NOT NULL,
            category TEXT,
            is_system_app BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # جدول سجلات الاستخدام
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usage_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id TEXT NOT NULL,
            package_name TEXT NOT NULL,
            app_name TEXT NOT NULL,
            action TEXT NOT NULL,
            duration_seconds INTEGER DEFAULT 0,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (device_id) REFERENCES devices(device_id),
            FOREIGN KEY (package_name) REFERENCES applications(package_name)
        )
    ''')
    
    # جدول القواعد والقيود
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS rules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id TEXT NOT NULL,
            package_name TEXT NOT NULL,
            rule_type TEXT NOT NULL,
            action TEXT NOT NULL,
            value TEXT,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (device_id) REFERENCES devices(device_id),
            FOREIGN KEY (package_name) REFERENCES applications(package_name)
        )
    ''')
    
    # جدول أوامر التحكم
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS control_commands (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id TEXT NOT NULL,
            package_name TEXT NOT NULL,
            command_type TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            executed_at TIMESTAMP,
            FOREIGN KEY (device_id) REFERENCES devices(device_id),
            FOREIGN KEY (package_name) REFERENCES applications(package_name)
        )
    ''')
    
    # جدول إعدادات المشرف
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id INTEGER UNIQUE NOT NULL,
            admin_name TEXT,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # جدول الإشعارات
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id TEXT NOT NULL,
            telegram_id INTEGER NOT NULL,
            notification_type TEXT NOT NULL,
            message TEXT,
            is_read BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (device_id) REFERENCES devices(device_id)
        )
    ''')
    
    conn.commit()
    conn.close()

def get_db_connection():
    """الحصول على اتصال قاعدة البيانات"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def add_device(device_id, device_name, device_model, android_version, owner_telegram_id):
    """إضافة جهاز جديد"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO devices (device_id, device_name, device_model, android_version, owner_telegram_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (device_id, device_name, device_model, android_version, owner_telegram_id))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def get_device(device_id):
    """الحصول على معلومات جهاز"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM devices WHERE device_id = ?', (device_id,))
    device = cursor.fetchone()
    conn.close()
    return device

def update_device_last_seen(device_id):
    """تحديث وقت آخر ظهور للجهاز"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE devices SET last_seen = CURRENT_TIMESTAMP WHERE device_id = ?
    ''', (device_id,))
    conn.commit()
    conn.close()

def add_usage_log(device_id, package_name, app_name, action, duration_seconds=0):
    """إضافة سجل استخدام"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO usage_logs (device_id, package_name, app_name, action, duration_seconds)
        VALUES (?, ?, ?, ?, ?)
    ''', (device_id, package_name, app_name, action, duration_seconds))
    conn.commit()
    conn.close()

def add_rule(device_id, package_name, rule_type, action, value=None):
    """إضافة قاعدة جديدة"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO rules (device_id, package_name, rule_type, action, value)
        VALUES (?, ?, ?, ?, ?)
    ''', (device_id, package_name, rule_type, action, value))
    conn.commit()
    rule_id = cursor.lastrowid
    conn.close()
    return rule_id

def get_rules_for_device(device_id):
    """الحصول على جميع القواعد لجهاز معين"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM rules WHERE device_id = ? AND is_active = 1
    ''', (device_id,))
    rules = cursor.fetchall()
    conn.close()
    return rules

def add_control_command(device_id, package_name, command_type):
    """إضافة أمر تحكم جديد"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO control_commands (device_id, package_name, command_type)
        VALUES (?, ?, ?)
    ''', (device_id, package_name, command_type))
    conn.commit()
    command_id = cursor.lastrowid
    conn.close()
    return command_id

def get_pending_commands(device_id):
    """الحصول على الأوامر المعلقة لجهاز معين"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM control_commands WHERE device_id = ? AND status = 'pending'
    ''', (device_id,))
    commands = cursor.fetchall()
    conn.close()
    return commands

def mark_command_executed(command_id):
    """تحديث حالة الأمر إلى منفذ"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE control_commands SET status = 'executed', executed_at = CURRENT_TIMESTAMP WHERE id = ?
    ''', (command_id,))
    conn.commit()
    conn.close()

def get_usage_statistics(device_id, limit=100):
    """الحصول على إحصائيات الاستخدام"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT package_name, app_name, COUNT(*) as count, SUM(duration_seconds) as total_duration
        FROM usage_logs
        WHERE device_id = ?
        GROUP BY package_name
        ORDER BY total_duration DESC
        LIMIT ?
    ''', (device_id, limit))
    stats = cursor.fetchall()
    conn.close()
    return stats

def add_notification(device_id, telegram_id, notification_type, message):
    """إضافة إشعار جديد"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO notifications (device_id, telegram_id, notification_type, message)
        VALUES (?, ?, ?, ?)
    ''', (device_id, telegram_id, notification_type, message))
    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_database()
    print("Database initialized successfully!")
