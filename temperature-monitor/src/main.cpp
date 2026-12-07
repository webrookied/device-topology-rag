// ESP32 + DS18B20 温度采集固件
// 接线：DS18B20 DQ -> GPIO4（接 4.7kΩ 上拉电阻到 3.3V），VCC -> 3.3V，GND -> GND
#include <Arduino.h>
#include <OneWire.h>
#include <DallasTemperature.h>

#ifndef ENABLE_REPORT
#define ENABLE_REPORT 0
#endif

#define SENSOR_PIN 4      // DS18B20 数据引脚
#define REPORT_INTERVAL_MS 2000

OneWire oneWire(SENSOR_PIN);
DallasTemperature sensors(&oneWire);

void setup() {
  Serial.begin(115200);
  sensors.begin();
  Serial.println("[boot] ESP32 温度监测固件启动");
  Serial.printf("[boot] 检测到传感器数量: %d\n", sensors.getDeviceCount());
}

void loop() {
  static unsigned long lastReport = 0;
  if (millis() - lastReport < REPORT_INTERVAL_MS) {
    delay(50);
    return;
  }
  lastReport = millis();

  sensors.requestTemperatures();
  float t = sensors.getTempCByIndex(0);

  if (t == DEVICE_DISCONNECTED_C) {
    Serial.println("[warn] 读取失败：检查 DS18B20 接线/上拉电阻");
    return;
  }

  Serial.printf("temp_c=%.2f\n", t);

#if ENABLE_REPORT
  // TODO 阶段③：此处替换为向 V0 FastAPI /api/telemetry 的 HTTP POST
#endif
}
