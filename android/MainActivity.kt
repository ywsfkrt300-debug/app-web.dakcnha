package com.appmonitor.android

import android.content.Intent
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.widget.Button
import android.widget.EditText
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.NotificationCompat
import com.appmonitor.android.service.MonitoringService
import com.appmonitor.android.api.ApiClient
import kotlinx.coroutines.*

class MainActivity : AppCompatActivity() {
    
    private lateinit var apiClient: ApiClient
    private var isMonitoring = false
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        
        apiClient = ApiClient(this)
        
        setupUI()
        checkPermissions()
    }
    
    private fun setupUI() {
        val statusText = findViewById<TextView>(R.id.statusText)
        val deviceIdInput = findViewById<EditText>(R.id.deviceIdInput)
        val serverUrlInput = findViewById<EditText>(R.id.serverUrlInput)
        val apiKeyInput = findViewById<EditText>(R.id.apiKeyInput)
        val startButton = findViewById<Button>(R.id.startButton)
        val stopButton = findViewById<Button>(R.id.stopButton)
        val settingsButton = findViewById<Button>(R.id.settingsButton)
        
        // تحميل الإعدادات المحفوظة
        val prefs = getSharedPreferences("AppMonitor", MODE_PRIVATE)
        deviceIdInput.setText(prefs.getString("device_id", ""))
        serverUrlInput.setText(prefs.getString("server_url", "http://localhost:5000"))
        apiKeyInput.setText(prefs.getString("api_key", ""))
        
        startButton.setOnClickListener {
            val deviceId = deviceIdInput.text.toString()
            val serverUrl = serverUrlInput.text.toString()
            val apiKey = apiKeyInput.text.toString()
            
            if (deviceId.isEmpty() || serverUrl.isEmpty() || apiKey.isEmpty()) {
                Toast.makeText(this, "الرجاء ملء جميع الحقول", Toast.LENGTH_SHORT).show()
                return@setOnClickListener
            }
            
            // حفظ الإعدادات
            prefs.edit().apply {
                putString("device_id", deviceId)
                putString("server_url", serverUrl)
                putString("api_key", apiKey)
                apply()
            }
            
            startMonitoring(deviceId, serverUrl, apiKey)
            statusText.text = "🟢 المراقبة نشطة"
            statusText.setTextColor(android.graphics.Color.GREEN)
            isMonitoring = true
        }
        
        stopButton.setOnClickListener {
            stopMonitoring()
            statusText.text = "🔴 المراقبة موقوفة"
            statusText.setTextColor(android.graphics.Color.RED)
            isMonitoring = false
        }
        
        settingsButton.setOnClickListener {
            // فتح صفحة الإعدادات
            startActivity(Intent(this, SettingsActivity::class.java))
        }
    }
    
    private fun checkPermissions() {
        // التحقق من الأذونات المطلوبة
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            // أندرويد 12+
            if (!hasUsageStatsPermission()) {
                openUsageStatsSettings()
            }
        }
        
        // التحقق من أذونات الإشعارات
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            // أندرويد 13+
            requestNotificationPermission()
        }
    }
    
    private fun hasUsageStatsPermission(): Boolean {
        val appOps = getSystemService(APP_OPS_SERVICE) as android.app.AppOpsManager
        val mode = appOps.checkOpNoThrow(
            android.app.AppOpsManager.OPSTR_GET_USAGE_STATS,
            android.os.Process.myUid(),
            packageName
        )
        return mode == android.app.AppOpsManager.MODE_ALLOWED
    }
    
    private fun openUsageStatsSettings() {
        startActivity(Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS))
    }
    
    private fun requestNotificationPermission() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            requestPermissions(
                arrayOf(android.Manifest.permission.POST_NOTIFICATIONS),
                NOTIFICATION_PERMISSION_CODE
            )
        }
    }
    
    private fun startMonitoring(deviceId: String, serverUrl: String, apiKey: String) {
        // تسجيل الجهاز على الخادم
        CoroutineScope(Dispatchers.Main).launch {
            try {
                val success = apiClient.registerDevice(
                    deviceId = deviceId,
                    deviceName = Build.MODEL,
                    deviceModel = Build.DEVICE,
                    androidVersion = Build.VERSION.RELEASE,
                    serverUrl = serverUrl,
                    apiKey = apiKey
                )
                
                if (success) {
                    Toast.makeText(this@MainActivity, "تم تسجيل الجهاز بنجاح", Toast.LENGTH_SHORT).show()
                    
                    // بدء خدمة المراقبة
                    val intent = Intent(this@MainActivity, MonitoringService::class.java).apply {
                        putExtra("device_id", deviceId)
                        putExtra("server_url", serverUrl)
                        putExtra("api_key", apiKey)
                    }
                    
                    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                        startForegroundService(intent)
                    } else {
                        startService(intent)
                    }
                } else {
                    Toast.makeText(this@MainActivity, "فشل تسجيل الجهاز", Toast.LENGTH_SHORT).show()
                }
            } catch (e: Exception) {
                Toast.makeText(this@MainActivity, "خطأ: ${e.message}", Toast.LENGTH_SHORT).show()
            }
        }
    }
    
    private fun stopMonitoring() {
        val intent = Intent(this, MonitoringService::class.java)
        stopService(intent)
        Toast.makeText(this, "تم إيقاف المراقبة", Toast.LENGTH_SHORT).show()
    }
    
    companion object {
        private const val NOTIFICATION_PERMISSION_CODE = 100
    }
}
