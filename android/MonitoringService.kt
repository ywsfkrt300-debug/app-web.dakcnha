package com.appmonitor.android.service

import android.app.Service
import android.app.usage.UsageStatsManager
import android.content.Intent
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import androidx.core.app.NotificationCompat
import com.appmonitor.android.R
import com.appmonitor.android.api.ApiClient
import kotlinx.coroutines.*

class MonitoringService : Service() {
    
    private lateinit var apiClient: ApiClient
    private lateinit var usageStatsManager: UsageStatsManager
    private var deviceId: String = ""
    private var serverUrl: String = ""
    private var apiKey: String = ""
    private var currentApps = mutableSetOf<String>()
    private val handler = Handler(Looper.getMainLooper())
    private var monitoringJob: Job? = null
    
    override fun onCreate() {
        super.onCreate()
        apiClient = ApiClient(this)
        usageStatsManager = getSystemService(USAGE_STATS_SERVICE) as UsageStatsManager
        createNotificationChannel()
    }
    
    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        deviceId = intent?.getStringExtra("device_id") ?: ""
        serverUrl = intent?.getStringExtra("server_url") ?: ""
        apiKey = intent?.getStringExtra("api_key") ?: ""
        
        // بدء المراقبة
        startMonitoring()
        
        // إنشاء إشعار الخدمة الأمامية
        val notification = NotificationCompat.Builder(this, CHANNEL_ID)
            .setContentTitle("مراقب التطبيقات")
            .setContentText("المراقبة جارية...")
            .setSmallIcon(R.drawable.ic_launcher_foreground)
            .setOngoing(true)
            .build()
        
        startForeground(NOTIFICATION_ID, notification)
        
        return START_STICKY
    }
    
    private fun startMonitoring() {
        monitoringJob = CoroutineScope(Dispatchers.Default).launch {
            while (isActive) {
                try {
                    checkRunningApps()
                    delay(5000) // التحقق كل 5 ثوانٍ
                } catch (e: Exception) {
                    e.printStackTrace()
                }
            }
        }
    }
    
    private suspend fun checkRunningApps() {
        val now = System.currentTimeMillis()
        val startTime = now - (1000 * 60) // آخر دقيقة
        
        val stats = usageStatsManager.queryUsageStats(
            UsageStatsManager.INTERVAL_BEST,
            startTime,
            now
        )
        
        val activeApps = mutableSetOf<String>()
        
        for (stat in stats) {
            if (stat.lastTimeUsed > startTime) {
                activeApps.add(stat.packageName)
            }
        }
        
        // التحقق من التطبيقات الجديدة
        val newApps = activeApps - currentApps
        val closedApps = currentApps - activeApps
        
        // إرسال بيانات التطبيقات الجديدة
        for (packageName in newApps) {
            sendAppEvent(packageName, "opened")
        }
        
        // إرسال بيانات التطبيقات المغلقة
        for (packageName in closedApps) {
            sendAppEvent(packageName, "closed")
        }
        
        currentApps = activeApps
    }
    
    private suspend fun sendAppEvent(packageName: String, action: String) {
        try {
            val appName = getAppName(packageName)
            
            val success = apiClient.logUsage(
                deviceId = deviceId,
                packageName = packageName,
                appName = appName,
                action = action,
                serverUrl = serverUrl,
                apiKey = apiKey
            )
            
            if (success) {
                // التحقق من الأوامر المعلقة
                checkPendingCommands()
            }
        } catch (e: Exception) {
            e.printStackTrace()
        }
    }
    
    private suspend fun checkPendingCommands() {
        try {
            val commands = apiClient.getPendingCommands(
                deviceId = deviceId,
                serverUrl = serverUrl,
                apiKey = apiKey
            )
            
            for (command in commands) {
                executeCommand(command)
            }
        } catch (e: Exception) {
            e.printStackTrace()
        }
    }
    
    private suspend fun executeCommand(command: Map<String, Any>) {
        try {
            val commandType = command["command_type"] as? String ?: return
            val packageName = command["package_name"] as? String ?: return
            val commandId = command["id"] as? Int ?: return
            
            when (commandType) {
                "block" -> blockApp(packageName)
                "unblock" -> unblockApp(packageName)
                "limit" -> limitApp(packageName, command["value"] as? String)
                "kill" -> killApp(packageName)
            }
            
            // تحديث حالة الأمر
            apiClient.markCommandExecuted(
                commandId = commandId,
                serverUrl = serverUrl,
                apiKey = apiKey
            )
        } catch (e: Exception) {
            e.printStackTrace()
        }
    }
    
    private fun blockApp(packageName: String) {
        // تطبيق حظر التطبيق
        // يمكن استخدام DevicePolicyManager أو طرق أخرى
        showNotification("تم حظر التطبيق: $packageName")
    }
    
    private fun unblockApp(packageName: String) {
        // إلغاء حظر التطبيق
        showNotification("تم إلغاء حظر التطبيق: $packageName")
    }
    
    private fun limitApp(packageName: String, hours: String?) {
        // تقييد وقت استخدام التطبيق
        showNotification("تم تقييد التطبيق: $packageName إلى $hours ساعات")
    }
    
    private fun killApp(packageName: String) {
        // إيقاف التطبيق
        val activityManager = getSystemService(ACTIVITY_SERVICE) as android.app.ActivityManager
        activityManager.killBackgroundProcesses(packageName)
        showNotification("تم إيقاف التطبيق: $packageName")
    }
    
    private fun getAppName(packageName: String): String {
        return try {
            val appInfo = packageManager.getApplicationInfo(packageName, 0)
            packageManager.getApplicationLabel(appInfo).toString()
        } catch (e: Exception) {
            packageName
        }
    }
    
    private fun showNotification(message: String) {
        val notification = NotificationCompat.Builder(this, CHANNEL_ID)
            .setContentTitle("مراقب التطبيقات")
            .setContentText(message)
            .setSmallIcon(R.drawable.ic_launcher_foreground)
            .setAutoCancel(true)
            .build()
        
        val notificationManager = getSystemService(NOTIFICATION_SERVICE) as android.app.NotificationManager
        notificationManager.notify(System.currentTimeMillis().toInt(), notification)
    }
    
    private fun createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val channel = android.app.NotificationChannel(
                CHANNEL_ID,
                "App Monitoring",
                android.app.NotificationManager.IMPORTANCE_LOW
            )
            val notificationManager = getSystemService(NOTIFICATION_SERVICE) as android.app.NotificationManager
            notificationManager.createNotificationChannel(channel)
        }
    }
    
    override fun onBind(intent: Intent?): IBinder? = null
    
    override fun onDestroy() {
        super.onDestroy()
        monitoringJob?.cancel()
    }
    
    companion object {
        private const val CHANNEL_ID = "app_monitor_channel"
        private const val NOTIFICATION_ID = 1
    }
}
