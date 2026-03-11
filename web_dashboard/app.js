// تطبيق لوحة التحكم
class Dashboard {
    constructor() {
        this.apiUrl = 'http://localhost:5000';
        this.apiKey = localStorage.getItem('apiKey') || '';
        this.currentDevice = null;
        this.devices = [];
        this.stats = {};
        this.charts = {};
        
        this.init();
    }
    
    async init() {
        this.setupEventListeners();
        await this.loadData();
        this.initCharts();
    }
    
    setupEventListeners() {
        // معالجات الأحداث للأزرار والنماذج
        document.addEventListener('click', (e) => {
            if (e.target.closest('[data-action]')) {
                const action = e.target.closest('[data-action]').dataset.action;
                this.handleAction(action, e);
            }
        });
    }
    
    async loadData() {
        try {
            // تحميل الأجهزة
            await this.loadDevices();
            
            // تحميل الإحصائيات
            if (this.currentDevice) {
                await this.loadStatistics(this.currentDevice.device_id);
            }
            
            this.updateUI();
        } catch (error) {
            console.error('Error loading data:', error);
            this.showError('فشل تحميل البيانات');
        }
    }
    
    async loadDevices() {
        try {
            // في الإصدار الكامل، سيتم تحميل الأجهزة من الخادم
            // const response = await fetch(`${this.apiUrl}/api/devices`, {
            //     headers: { 'X-API-Key': this.apiKey }
            // });
            // this.devices = await response.json();
            
            if (this.devices.length > 0) {
                this.currentDevice = this.devices[0];
            }
        } catch (error) {
            console.error('Error loading devices:', error);
        }
    }
    
    async loadStatistics(deviceId) {
        try {
            // تحميل الإحصائيات من الخادم
            // const response = await fetch(`${this.apiUrl}/api/usage/statistics/${deviceId}`, {
            //     headers: { 'X-API-Key': this.apiKey }
            // });
            // this.stats = await response.json();
        } catch (error) {
            console.error('Error loading statistics:', error);
        }
    }
    
    initCharts() {
        // تهيئة الرسوم البيانية
        this.initTopAppsChart();
        this.initDailyUsageChart();
    }
    
    initTopAppsChart() {
        const ctx = document.getElementById('topAppsChart');
        if (!ctx) return;
        
        this.charts.topApps = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['تطبيق 1', 'تطبيق 2', 'تطبيق 3'],
                datasets: [{
                    data: [30, 25, 20],
                    backgroundColor: [
                        '#667eea',
                        '#764ba2',
                        '#f093fb'
                    ],
                    borderColor: '#fff',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
    }
    
    initDailyUsageChart() {
        const ctx = document.getElementById('dailyUsageChart');
        if (!ctx) return;
        
        this.charts.dailyUsage = new Chart(ctx, {
            type: 'line',
            data: {
                labels: ['الأحد', 'الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت'],
                datasets: [{
                    label: 'وقت الاستخدام (ساعات)',
                    data: [2, 3, 2.5, 4, 3.5, 5, 2],
                    borderColor: '#667eea',
                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                    tension: 0.4,
                    fill: true,
                    pointBackgroundColor: '#667eea',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2,
                    pointRadius: 5
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: true,
                        position: 'top'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 8
                    }
                }
            }
        });
    }
    
    updateUI() {
        // تحديث واجهة المستخدم
        this.updateDevicesList();
        this.updateStatistics();
    }
    
    updateDevicesList() {
        const devicesList = document.querySelector('[data-devices-list]');
        if (!devicesList) return;
        
        if (this.devices.length === 0) {
            devicesList.innerHTML = '<tr><td colspan="5" class="px-6 py-4 text-center text-gray-500">لا توجد أجهزة متصلة</td></tr>';
            return;
        }
        
        devicesList.innerHTML = this.devices.map(device => `
            <tr class="hover:bg-gray-50 transition">
                <td class="px-6 py-4 text-sm text-gray-600">${device.device_id}</td>
                <td class="px-6 py-4 text-sm text-gray-600">${device.device_name}</td>
                <td class="px-6 py-4 text-sm">
                    <span class="px-3 py-1 rounded-full text-xs font-semibold ${
                        device.status === 'active' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                    }">
                        ${device.status === 'active' ? '🟢 نشط' : '🔴 غير نشط'}
                    </span>
                </td>
                <td class="px-6 py-4 text-sm text-gray-600">${new Date(device.last_seen).toLocaleString('ar-SA')}</td>
                <td class="px-6 py-4 text-sm">
                    <button class="text-blue-600 hover:text-blue-800 mx-2" data-action="view-device" data-device-id="${device.device_id}">
                        <i class="fas fa-eye"></i>
                    </button>
                    <button class="text-red-600 hover:text-red-800 mx-2" data-action="delete-device" data-device-id="${device.device_id}">
                        <i class="fas fa-trash"></i>
                    </button>
                </td>
            </tr>
        `).join('');
    }
    
    updateStatistics() {
        // تحديث بطاقات الإحصائيات
        const statsCards = document.querySelectorAll('.stat-card');
        
        if (statsCards.length >= 4) {
            statsCards[0].querySelector('p:nth-child(2)').textContent = this.devices.length;
            statsCards[1].querySelector('p:nth-child(2)').textContent = '0'; // عدد التطبيقات
            statsCards[2].querySelector('p:nth-child(2)').textContent = '0'; // القواعس النشطة
            statsCards[3].querySelector('p:nth-child(2)').textContent = '0'; // الإشعارات
        }
    }
    
    async handleAction(action, event) {
        const target = event.target.closest('[data-action]');
        const deviceId = target.dataset.deviceId;
        
        switch (action) {
            case 'view-device':
                this.viewDevice(deviceId);
                break;
            case 'delete-device':
                this.deleteDevice(deviceId);
                break;
            case 'block-app':
                this.blockApp(deviceId);
                break;
            case 'unblock-app':
                this.unblockApp(deviceId);
                break;
            case 'limit-app':
                this.limitApp(deviceId);
                break;
            case 'kill-app':
                this.killApp(deviceId);
                break;
        }
    }
    
    viewDevice(deviceId) {
        const device = this.devices.find(d => d.device_id === deviceId);
        if (device) {
            this.currentDevice = device;
            this.loadStatistics(deviceId);
            this.showNotification(`تم تحديد الجهاز: ${device.device_name}`);
        }
    }
    
    async deleteDevice(deviceId) {
        if (confirm('هل تريد حذف هذا الجهاز؟')) {
            try {
                // حذف الجهاز من الخادم
                this.devices = this.devices.filter(d => d.device_id !== deviceId);
                this.updateUI();
                this.showNotification('تم حذف الجهاز بنجاح');
            } catch (error) {
                this.showError('فشل حذف الجهاز');
            }
        }
    }
    
    async blockApp(deviceId) {
        const appName = prompt('أدخل اسم التطبيق:');
        if (appName) {
            try {
                // إرسال أمر الحظر للخادم
                this.showNotification(`تم حظر التطبيق: ${appName}`);
            } catch (error) {
                this.showError('فشل حظر التطبيق');
            }
        }
    }
    
    async unblockApp(deviceId) {
        const appName = prompt('أدخل اسم التطبيق:');
        if (appName) {
            try {
                // إرسال أمر إلغاء الحظر للخادم
                this.showNotification(`تم إلغاء حظر التطبيق: ${appName}`);
            } catch (error) {
                this.showError('فشل إلغاء الحظر');
            }
        }
    }
    
    async limitApp(deviceId) {
        const appName = prompt('أدخل اسم التطبيق:');
        if (appName) {
            const hours = prompt('أدخل عدد الساعات:');
            if (hours) {
                try {
                    // إرسال أمر التقييد للخادم
                    this.showNotification(`تم تقييد التطبيق ${appName} إلى ${hours} ساعات`);
                } catch (error) {
                    this.showError('فشل تقييد التطبيق');
                }
            }
        }
    }
    
    async killApp(deviceId) {
        const appName = prompt('أدخل اسم التطبيق:');
        if (appName) {
            try {
                // إرسال أمر الإيقاف للخادم
                this.showNotification(`تم إيقاف التطبيق: ${appName}`);
            } catch (error) {
                this.showError('فشل إيقاف التطبيق');
            }
        }
    }
    
    showNotification(message) {
        // عرض إشعار نجاح
        const notification = document.createElement('div');
        notification.className = 'fixed top-4 right-4 bg-green-500 text-white px-6 py-3 rounded-lg shadow-lg';
        notification.textContent = message;
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.remove();
        }, 3000);
    }
    
    showError(message) {
        // عرض إشعار خطأ
        const notification = document.createElement('div');
        notification.className = 'fixed top-4 right-4 bg-red-500 text-white px-6 py-3 rounded-lg shadow-lg';
        notification.textContent = message;
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.remove();
        }, 3000);
    }
}

// تشغيل التطبيق
document.addEventListener('DOMContentLoaded', () => {
    new Dashboard();
});
