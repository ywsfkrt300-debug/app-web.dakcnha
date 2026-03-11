package com.appmonitor.android.api

import android.content.Context
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.net.URL
import javax.net.ssl.HttpsURLConnection

class ApiClient(private val context: Context) {
    
    suspend fun registerDevice(
        deviceId: String,
        deviceName: String,
        deviceModel: String,
        androidVersion: String,
        serverUrl: String,
        apiKey: String
    ): Boolean = withContext(Dispatchers.IO) {
        try {
            val url = URL("$serverUrl/api/device/register")
            val connection = url.openConnection() as HttpsURLConnection
            
            connection.apply {
                requestMethod = "POST"
                setRequestProperty("Content-Type", "application/json")
                setRequestProperty("X-API-Key", apiKey)
                doOutput = true
            }
            
            val payload = JSONObject().apply {
                put("device_id", deviceId)
                put("device_name", deviceName)
                put("device_model", deviceModel)
                put("android_version", androidVersion)
                put("owner_telegram_id", 0) // سيتم تعيينه من خلال البوت
            }
            
            connection.outputStream.write(payload.toString().toByteArray())
            
            val responseCode = connection.responseCode
            connection.disconnect()
            
            responseCode == 201 || responseCode == 200
        } catch (e: Exception) {
            e.printStackTrace()
            false
        }
    }
    
    suspend fun logUsage(
        deviceId: String,
        packageName: String,
        appName: String,
        action: String,
        serverUrl: String,
        apiKey: String,
        durationSeconds: Int = 0
    ): Boolean = withContext(Dispatchers.IO) {
        try {
            val url = URL("$serverUrl/api/usage/log")
            val connection = url.openConnection() as HttpsURLConnection
            
            connection.apply {
                requestMethod = "POST"
                setRequestProperty("Content-Type", "application/json")
                setRequestProperty("X-API-Key", apiKey)
                doOutput = true
            }
            
            val payload = JSONObject().apply {
                put("device_id", deviceId)
                put("package_name", packageName)
                put("app_name", appName)
                put("action", action)
                put("duration_seconds", durationSeconds)
            }
            
            connection.outputStream.write(payload.toString().toByteArray())
            
            val responseCode = connection.responseCode
            connection.disconnect()
            
            responseCode == 200
        } catch (e: Exception) {
            e.printStackTrace()
            false
        }
    }
    
    suspend fun getPendingCommands(
        deviceId: String,
        serverUrl: String,
        apiKey: String
    ): List<Map<String, Any>> = withContext(Dispatchers.IO) {
        try {
            val url = URL("$serverUrl/api/command/pending/$deviceId")
            val connection = url.openConnection() as HttpsURLConnection
            
            connection.apply {
                requestMethod = "GET"
                setRequestProperty("X-API-Key", apiKey)
            }
            
            val responseCode = connection.responseCode
            
            if (responseCode == 200) {
                val response = connection.inputStream.bufferedReader().readText()
                val jsonResponse = JSONObject(response)
                val commandsArray = jsonResponse.getJSONArray("commands")
                
                val commands = mutableListOf<Map<String, Any>>()
                for (i in 0 until commandsArray.length()) {
                    val commandObj = commandsArray.getJSONObject(i)
                    val command = mutableMapOf<String, Any>()
                    
                    command["id"] = commandObj.getInt("id")
                    command["device_id"] = commandObj.getString("device_id")
                    command["package_name"] = commandObj.getString("package_name")
                    command["command_type"] = commandObj.getString("command_type")
                    command["status"] = commandObj.getString("status")
                    
                    commands.add(command)
                }
                
                connection.disconnect()
                commands
            } else {
                connection.disconnect()
                emptyList()
            }
        } catch (e: Exception) {
            e.printStackTrace()
            emptyList()
        }
    }
    
    suspend fun markCommandExecuted(
        commandId: Int,
        serverUrl: String,
        apiKey: String
    ): Boolean = withContext(Dispatchers.IO) {
        try {
            val url = URL("$serverUrl/api/command/executed")
            val connection = url.openConnection() as HttpsURLConnection
            
            connection.apply {
                requestMethod = "POST"
                setRequestProperty("Content-Type", "application/json")
                setRequestProperty("X-API-Key", apiKey)
                doOutput = true
            }
            
            val payload = JSONObject().apply {
                put("command_id", commandId)
            }
            
            connection.outputStream.write(payload.toString().toByteArray())
            
            val responseCode = connection.responseCode
            connection.disconnect()
            
            responseCode == 200
        } catch (e: Exception) {
            e.printStackTrace()
            false
        }
    }
    
    suspend fun getDeviceStatus(
        deviceId: String,
        serverUrl: String,
        apiKey: String
    ): Map<String, Any>? = withContext(Dispatchers.IO) {
        try {
            val url = URL("$serverUrl/api/device/$deviceId/status")
            val connection = url.openConnection() as HttpsURLConnection
            
            connection.apply {
                requestMethod = "GET"
                setRequestProperty("X-API-Key", apiKey)
            }
            
            val responseCode = connection.responseCode
            
            if (responseCode == 200) {
                val response = connection.inputStream.bufferedReader().readText()
                val jsonResponse = JSONObject(response)
                
                val status = mutableMapOf<String, Any>()
                status["device_id"] = jsonResponse.getString("device_id")
                status["device_name"] = jsonResponse.getString("device_name")
                status["status"] = jsonResponse.getString("status")
                status["last_seen"] = jsonResponse.getString("last_seen")
                
                connection.disconnect()
                status
            } else {
                connection.disconnect()
                null
            }
        } catch (e: Exception) {
            e.printStackTrace()
            null
        }
    }
    
    suspend fun addRule(
        deviceId: String,
        packageName: String,
        ruleType: String,
        action: String,
        value: String? = null,
        serverUrl: String,
        apiKey: String
    ): Boolean = withContext(Dispatchers.IO) {
        try {
            val url = URL("$serverUrl/api/rule/add")
            val connection = url.openConnection() as HttpsURLConnection
            
            connection.apply {
                requestMethod = "POST"
                setRequestProperty("Content-Type", "application/json")
                setRequestProperty("X-API-Key", apiKey)
                doOutput = true
            }
            
            val payload = JSONObject().apply {
                put("device_id", deviceId)
                put("package_name", packageName)
                put("rule_type", ruleType)
                put("action", action)
                if (value != null) {
                    put("value", value)
                }
            }
            
            connection.outputStream.write(payload.toString().toByteArray())
            
            val responseCode = connection.responseCode
            connection.disconnect()
            
            responseCode == 201 || responseCode == 200
        } catch (e: Exception) {
            e.printStackTrace()
            false
        }
    }
    
    suspend fun getRules(
        deviceId: String,
        serverUrl: String,
        apiKey: String
    ): List<Map<String, Any>> = withContext(Dispatchers.IO) {
        try {
            val url = URL("$serverUrl/api/rule/$deviceId")
            val connection = url.openConnection() as HttpsURLConnection
            
            connection.apply {
                requestMethod = "GET"
                setRequestProperty("X-API-Key", apiKey)
            }
            
            val responseCode = connection.responseCode
            
            if (responseCode == 200) {
                val response = connection.inputStream.bufferedReader().readText()
                val jsonResponse = JSONObject(response)
                val rulesArray = jsonResponse.getJSONArray("rules")
                
                val rules = mutableListOf<Map<String, Any>>()
                for (i in 0 until rulesArray.length()) {
                    val ruleObj = rulesArray.getJSONObject(i)
                    val rule = mutableMapOf<String, Any>()
                    
                    rule["id"] = ruleObj.getInt("id")
                    rule["package_name"] = ruleObj.getString("package_name")
                    rule["rule_type"] = ruleObj.getString("rule_type")
                    rule["action"] = ruleObj.getString("action")
                    
                    rules.add(rule)
                }
                
                connection.disconnect()
                rules
            } else {
                connection.disconnect()
                emptyList()
            }
        } catch (e: Exception) {
            e.printStackTrace()
            emptyList()
        }
    }
}
