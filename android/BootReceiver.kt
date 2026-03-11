package com.appmonitor.android.receiver

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.os.Build
import com.appmonitor.android.service.MonitoringService

class BootReceiver : BroadcastReceiver() {
    
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action == Intent.ACTION_BOOT_COMPLETED) {
            val prefs = context.getSharedPreferences("AppMonitor", Context.MODE_PRIVATE)
            
            // التحقق من تفعيل البدء التلقائي
            if (prefs.getBoolean("auto_start", true)) {
                val deviceId = prefs.getString("device_id", "")
                val serverUrl = prefs.getString("server_url", "http://localhost:5000")
                val apiKey = prefs.getString("api_key", "")
                
                if (deviceId != null && serverUrl != null && apiKey != null &&
                    deviceId.isNotEmpty() && serverUrl.isNotEmpty() && apiKey.isNotEmpty()) {
                    
                    val serviceIntent = Intent(context, MonitoringService::class.java).apply {
                        putExtra("device_id", deviceId)
                        putExtra("server_url", serverUrl)
                        putExtra("api_key", apiKey)
                    }
                    
                    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                        context.startForegroundService(serviceIntent)
                    } else {
                        context.startService(serviceIntent)
                    }
                }
            }
        }
    }
}
