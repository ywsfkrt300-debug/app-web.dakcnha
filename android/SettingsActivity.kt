package com.appmonitor.android

import android.os.Bundle
import android.widget.Button
import android.widget.EditText
import android.widget.Switch
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity

class SettingsActivity : AppCompatActivity() {
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_settings)
        
        supportActionBar?.setDisplayHomeAsUpEnabled(true)
        
        setupUI()
    }
    
    private fun setupUI() {
        val prefs = getSharedPreferences("AppMonitor", MODE_PRIVATE)
        
        val deviceIdInput = findViewById<EditText>(R.id.settingsDeviceId)
        val serverUrlInput = findViewById<EditText>(R.id.settingsServerUrl)
        val apiKeyInput = findViewById<EditText>(R.id.settingsApiKey)
        val autoStartSwitch = findViewById<Switch>(R.id.settingsAutoStart)
        val notificationsSwitch = findViewById<Switch>(R.id.settingsNotifications)
        val batteryOptimizationSwitch = findViewById<Switch>(R.id.settingsBatteryOptimization)
        val saveButton = findViewById<Button>(R.id.settingsSaveButton)
        val resetButton = findViewById<Button>(R.id.settingsResetButton)
        
        // تحميل الإعدادات الحالية
        deviceIdInput.setText(prefs.getString("device_id", ""))
        serverUrlInput.setText(prefs.getString("server_url", "http://localhost:5000"))
        apiKeyInput.setText(prefs.getString("api_key", ""))
        autoStartSwitch.isChecked = prefs.getBoolean("auto_start", true)
        notificationsSwitch.isChecked = prefs.getBoolean("notifications_enabled", true)
        batteryOptimizationSwitch.isChecked = prefs.getBoolean("battery_optimization", true)
        
        // معالج حفظ الإعدادات
        saveButton.setOnClickListener {
            val deviceId = deviceIdInput.text.toString()
            val serverUrl = serverUrlInput.text.toString()
            val apiKey = apiKeyInput.text.toString()
            
            if (deviceId.isEmpty() || serverUrl.isEmpty() || apiKey.isEmpty()) {
                Toast.makeText(this, "الرجاء ملء جميع الحقول", Toast.LENGTH_SHORT).show()
                return@setOnClickListener
            }
            
            prefs.edit().apply {
                putString("device_id", deviceId)
                putString("server_url", serverUrl)
                putString("api_key", apiKey)
                putBoolean("auto_start", autoStartSwitch.isChecked)
                putBoolean("notifications_enabled", notificationsSwitch.isChecked)
                putBoolean("battery_optimization", batteryOptimizationSwitch.isChecked)
                apply()
            }
            
            Toast.makeText(this, "تم حفظ الإعدادات بنجاح", Toast.LENGTH_SHORT).show()
            finish()
        }
        
        // معالج إعادة تعيين الإعدادات
        resetButton.setOnClickListener {
            prefs.edit().clear().apply()
            deviceIdInput.text.clear()
            serverUrlInput.setText("http://localhost:5000")
            apiKeyInput.text.clear()
            autoStartSwitch.isChecked = true
            notificationsSwitch.isChecked = true
            batteryOptimizationSwitch.isChecked = true
            
            Toast.makeText(this, "تم إعادة تعيين الإعدادات", Toast.LENGTH_SHORT).show()
        }
    }
    
    override fun onSupportNavigateUp(): Boolean {
        finish()
        return true
    }
}
