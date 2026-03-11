from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import json
import secrets
from datetime import datetime
from database import (
    init_database, get_db_connection, add_device, get_device, update_device_last_seen,
    add_usage_log, add_rule, get_rules_for_device, add_control_command, get_pending_commands,
    mark_command_executed, get_usage_statistics, add_notification
)

app = Flask(__name__)
CORS(app)

# إعدادات الأمان
API_KEYS = {}  # سيتم تحميلها من متغيرات البيئة
ADMIN_TELEGRAM_ID = None

def load_config():
    """تحميل الإعدادات من متغيرات البيئة"""
    global API_KEYS, ADMIN_TELEGRAM_ID
    api_key = os.getenv('API_KEY', secrets.token_urlsafe(32))
    ADMIN_TELEGRAM_ID = int(os.getenv('ADMIN_TELEGRAM_ID', '0'))
    API_KEYS[api_key] = True
    
    # حفظ المفتاح في ملف للرجوع إليه لاحقاً
    with open('.env.local', 'a') as f:
        if f'API_KEY={api_key}' not in open('.env.local').read():
            f.write(f'\nAPI_KEY={api_key}\n')

def verify_api_key(request):
    """التحقق من مفتاح API"""
    api_key = request.headers.get('X-API-Key')
    return api_key in API_KEYS

# ==================== نقاط نهاية الأجهزة ====================

@app.route('/api/device/register', methods=['POST'])
def register_device():
    """تسجيل جهاز جديد"""
    if not verify_api_key(request):
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    device_id = data.get('device_id')
    device_name = data.get('device_name')
    device_model = data.get('device_model')
    android_version = data.get('android_version')
    owner_telegram_id = data.get('owner_telegram_id')
    
    if not all([device_id, device_name, owner_telegram_id]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    success = add_device(device_id, device_name, device_model, android_version, owner_telegram_id)
    
    if success:
        return jsonify({
            'status': 'success',
            'message': 'Device registered successfully',
            'device_id': device_id
        }), 201
    else:
        return jsonify({'error': 'Device already registered'}), 409

@app.route('/api/device/<device_id>/status', methods=['GET'])
def get_device_status(device_id):
    """الحصول على حالة الجهاز"""
    if not verify_api_key(request):
        return jsonify({'error': 'Unauthorized'}), 401
    
    device = get_device(device_id)
    if not device:
        return jsonify({'error': 'Device not found'}), 404
    
    return jsonify({
        'device_id': device['device_id'],
        'device_name': device['device_name'],
        'status': device['status'],
        'last_seen': device['last_seen']
    }), 200

# ==================== نقاط نهاية سجلات الاستخدام ====================

@app.route('/api/usage/log', methods=['POST'])
def log_usage():
    """تسجيل استخدام التطبيق"""
    if not verify_api_key(request):
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    device_id = data.get('device_id')
    package_name = data.get('package_name')
    app_name = data.get('app_name')
    action = data.get('action')  # 'opened' أو 'closed'
    duration_seconds = data.get('duration_seconds', 0)
    
    if not all([device_id, package_name, app_name, action]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    # تحديث آخر ظهور للجهاز
    update_device_last_seen(device_id)
    
    # تسجيل الاستخدام
    add_usage_log(device_id, package_name, app_name, action, duration_seconds)
    
    # الحصول على القواعس المطبقة على هذا التطبيق
    rules = get_rules_for_device(device_id)
    applicable_rules = [r for r in rules if r['package_name'] == package_name]
    
    # إرسال إشعار للمشرف
    device = get_device(device_id)
    if device and device['owner_telegram_id']:
        notification_type = 'app_opened' if action == 'opened' else 'app_closed'
        add_notification(
            device_id,
            device['owner_telegram_id'],
            notification_type,
            f"App {app_name} ({action}) on {device['device_name']}"
        )
    
    return jsonify({
        'status': 'success',
        'message': 'Usage logged successfully',
        'applicable_rules': len(applicable_rules)
    }), 200

@app.route('/api/usage/statistics/<device_id>', methods=['GET'])
def get_statistics(device_id):
    """الحصول على إحصائيات الاستخدام"""
    if not verify_api_key(request):
        return jsonify({'error': 'Unauthorized'}), 401
    
    device = get_device(device_id)
    if not device:
        return jsonify({'error': 'Device not found'}), 404
    
    stats = get_usage_statistics(device_id)
    
    return jsonify({
        'device_id': device_id,
        'statistics': [dict(s) for s in stats]
    }), 200

# ==================== نقاط نهاية أوامر التحكم ====================

@app.route('/api/command/pending/<device_id>', methods=['GET'])
def get_pending_commands_endpoint(device_id):
    """الحصول على الأوامر المعلقة"""
    if not verify_api_key(request):
        return jsonify({'error': 'Unauthorized'}), 401
    
    device = get_device(device_id)
    if not device:
        return jsonify({'error': 'Device not found'}), 404
    
    commands = get_pending_commands(device_id)
    
    return jsonify({
        'device_id': device_id,
        'commands': [dict(c) for c in commands]
    }), 200

@app.route('/api/command/executed', methods=['POST'])
def mark_command_executed_endpoint():
    """تحديث حالة الأمر إلى منفذ"""
    if not verify_api_key(request):
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    command_id = data.get('command_id')
    
    if not command_id:
        return jsonify({'error': 'Missing command_id'}), 400
    
    mark_command_executed(command_id)
    
    return jsonify({
        'status': 'success',
        'message': 'Command marked as executed'
    }), 200

# ==================== نقاط نهاية القواعد ====================

@app.route('/api/rule/add', methods=['POST'])
def add_rule_endpoint():
    """إضافة قاعدة جديدة"""
    if not verify_api_key(request):
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    device_id = data.get('device_id')
    package_name = data.get('package_name')
    rule_type = data.get('rule_type')  # 'block', 'limit', 'schedule'
    action = data.get('action')
    value = data.get('value')
    
    if not all([device_id, package_name, rule_type, action]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    rule_id = add_rule(device_id, package_name, rule_type, action, value)
    
    return jsonify({
        'status': 'success',
        'rule_id': rule_id,
        'message': 'Rule added successfully'
    }), 201

@app.route('/api/rule/<device_id>', methods=['GET'])
def get_device_rules(device_id):
    """الحصول على قواعس جهاز معين"""
    if not verify_api_key(request):
        return jsonify({'error': 'Unauthorized'}), 401
    
    device = get_device(device_id)
    if not device:
        return jsonify({'error': 'Device not found'}), 404
    
    rules = get_rules_for_device(device_id)
    
    return jsonify({
        'device_id': device_id,
        'rules': [dict(r) for r in rules]
    }), 200

# ==================== نقاط نهاية الإشعارات ====================

@app.route('/api/notifications/<device_id>', methods=['GET'])
def get_notifications(device_id):
    """الحصول على الإشعارات"""
    if not verify_api_key(request):
        return jsonify({'error': 'Unauthorized'}), 401
    
    device = get_device(device_id)
    if not device:
        return jsonify({'error': 'Device not found'}), 404
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM notifications WHERE device_id = ? ORDER BY created_at DESC LIMIT 50
    ''', (device_id,))
    notifications = cursor.fetchall()
    conn.close()
    
    return jsonify({
        'device_id': device_id,
        'notifications': [dict(n) for n in notifications]
    }), 200

# ==================== نقاط نهاية صحة النظام ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """فحص صحة النظام"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    }), 200

@app.route('/api/info', methods=['GET'])
def api_info():
    """معلومات API"""
    return jsonify({
        'name': 'Android App Monitor API',
        'version': '1.0.0',
        'description': 'Backend API for monitoring and controlling Android applications',
        'endpoints': {
            'device': {
                'register': 'POST /api/device/register',
                'status': 'GET /api/device/<device_id>/status'
            },
            'usage': {
                'log': 'POST /api/usage/log',
                'statistics': 'GET /api/usage/statistics/<device_id>'
            },
            'commands': {
                'pending': 'GET /api/command/pending/<device_id>',
                'executed': 'POST /api/command/executed'
            },
            'rules': {
                'add': 'POST /api/rule/add',
                'get': 'GET /api/rule/<device_id>'
            }
        }
    }), 200

# ==================== معالجة الأخطاء ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # تهيئة قاعدة البيانات
    init_database()
    
    # تحميل الإعدادات
    load_config()
    
    # تشغيل التطبيق
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('DEBUG', 'False') == 'True'
    
    app.run(host='0.0.0.0', port=port, debug=debug)
