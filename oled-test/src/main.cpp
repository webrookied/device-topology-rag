/*
 * ESP32-S3-N16R8 + OLED(SSD1306 128x64) + DHT11 温湿度显示 + WiFi 上报 (P0)
 *
 * 接线（实测 DHT11 数据脚在 GPIO7）：
 *   OLED:  GND->GND  VDD->3V3  SCL->GPIO9  SDA->GPIO8
 *   DHT11: VDD->3V3  GND->GND  DATA->GPIO7
 *
 * 功能：
 *   1. OLED 实时显示温湿度（三段式排版）
 *   2. WiFi 连接后每 10 秒把温湿度 POST 到 V0 后端 /api/telemetry
 *   3. 底部状态栏显示联网/上报状态
 *
 * WiFi 账号密码与服务器地址在 secrets.h 里改，不用动这个文件。
 */
#include <Arduino.h>
#include <Wire.h>
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <DHT.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include "secrets.h"

#define SCREEN_WIDTH  128
#define SCREEN_HEIGHT 64
#define PIN_SDA 8
#define PIN_SCL 9
#define PIN_DHT 7
#define DHT_TYPE DHT11
#define OLED_ADDRESS 0x3C

DHT dht(PIN_DHT, DHT_TYPE);
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);

bool sensorOK = false;
bool wifiOK = false;
bool reportOK = false;
bool firstReport = true;   // 上电后立即上报第一笔，之后按间隔
bool lastReportFailed = false;       // 上次上报是否失败（失败则快速重试补上）
unsigned long lastSample = 0;
unsigned long lastReport = 0;
unsigned long lastReportAttempt = 0; // 上次尝试上报的时刻（用于失败重试计时）
unsigned long lastWiFiCheck = 0;
float curTemp = 0, curHum = 0;

void drawUI() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);

  // 顶部标题栏（右侧圆点：WiFi 状态）
  display.setTextSize(1);
  display.setCursor(4, 3);
  display.print("ENV MONITOR");
  display.fillCircle(120, 7, 3, wifiOK ? SSD1306_WHITE : SSD1306_BLACK);
  display.drawCircle(120, 7, 3, SSD1306_WHITE);   // 空心圈=未连, 实心=已连
  display.drawLine(0, 15, 127, 15, SSD1306_WHITE);

  // 大号温度（左侧）
  display.setTextSize(3);
  display.setCursor(4, 24);
  if (sensorOK) {
    display.print(curTemp, 1);
  } else {
    display.print("--.-");
  }
  display.setTextSize(1);
  display.setCursor(82, 33);
  display.print("C");

  // 湿度（右侧）
  display.setTextSize(1);
  display.setCursor(88, 22);
  display.print("HUM");
  display.setTextSize(2);
  display.setCursor(88, 34);
  if (sensorOK) {
    display.print((int)curHum);
  } else {
    display.print("--");
  }
  display.setTextSize(1);
  display.print("%");

  // 底部状态栏：传感器 + 上报状态
  display.drawLine(0, 50, 127, 50, SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(4, 54);
  display.print(sensorOK ? "DHT11 OK" : "DHT11 ERR");
  display.setCursor(90, 54);
  if (!wifiOK) {
    display.print("NO WIFI");
  } else {
    display.print(reportOK ? "SENT" : "WIFI OK");
  }

  display.display();
}

void connectWiFi() {
  Serial.printf("[wifi] connecting to %s ...\n", WIFI_SSID);
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  int tries = 0;
  while (WiFi.status() != WL_CONNECTED && tries < 60) {
    delay(500);
    tries++;
    if (tries % 4 == 0) Serial.print(".");
  }
  if (WiFi.status() == WL_CONNECTED) {
    wifiOK = true;
    Serial.printf("\n[wifi] connected! IP=%s\n", WiFi.localIP().toString().c_str());
  } else {
    wifiOK = false;
    Serial.println("\n[wifi] FAILED - check SSID/password in secrets.h");
  }
  drawUI();
}

bool reportTelemetry() {
  if (!wifiOK) return false;
  if (WiFi.status() != WL_CONNECTED) {
    wifiOK = false;
    drawUI();
    return false;
  }
  if (!sensorOK) return false;

  String payload = String("{\"device_id\":\"") + DEVICE_ID + "\",\"temp\":" +
                   String(curTemp, 1) + ",\"hum\":" + String(curHum, 0) + "}";
  int code = 0;
  String err = "";

#if USE_HTTPS
  // HTTPS：跳过证书校验（ESP32 无 CA 根证书，内存也不够放）
  WiFiClientSecure client;
  client.setInsecure();
  HTTPClient http;
  String url = String("https://") + SERVER_HOST + SERVER_PATH;
  http.begin(client, url);
  http.addHeader("Content-Type", "application/json");
  http.setTimeout(15000);
  code = http.POST(payload);
  if (code != 200) err = http.errorToString(code);
  http.end();
#else
  HTTPClient http;
  String url = String("http://") + SERVER_HOST + ":" + SERVER_PORT + SERVER_PATH;
  http.begin(url);
  http.addHeader("Content-Type", "application/json");
  http.setTimeout(5000);
  code = http.POST(payload);
  if (code != 200) err = http.errorToString(code);
  http.end();
#endif

  if (code == 200) {
    reportOK = true;
    Serial.printf("[report] OK %d -> %s\n", code, payload.c_str());
  } else {
    reportOK = false;
    Serial.printf("[report] FAIL %d (%s) -> %s\n", code, err.c_str(), payload.c_str());
  }
  drawUI();
  return code == 200;
}

void setup() {
  Serial.begin(115200);
  delay(200);

  Wire.begin(PIN_SDA, PIN_SCL);
  if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDRESS)) {
    Serial.println("OLED init FAILED");
    for (;;) { delay(1000); }
  }
  Serial.println("OLED init OK.");

  dht.begin();
  Serial.println("DHT11 init on GPIO7.");

  connectWiFi();
  drawUI();
}

void loop() {
  unsigned long now = millis();

  // 采样（DHT11 最小间隔 2 秒）
  if (now - lastSample >= 2000) {
    lastSample = now;
    float h = dht.readHumidity();
    float t = dht.readTemperature();

    // 合理性校验：DHT11 读取失败时会返回 0.2C / 0% 这类伪值，
    // 单靠 isnan() 挡不住，必须做范围判断，否则会污染曲线和上报数据。
    bool valid = !isnan(h) && !isnan(t) &&
                 (t >= -20.0f && t <= 60.0f) &&   // 温度合理范围
                 (h > 1.0f && h <= 100.0f);        // 湿度为 0 基本是读取失败
    if (!valid) {
      sensorOK = false;
      Serial.printf("[warn] DHT11 invalid read ignored: t=%.1f h=%.0f\n", t, h);
    } else {
      sensorOK = true;
      curTemp = t;
      curHum = h;
      Serial.printf("temp_c=%.1f  hum=%.0f%%\n", t, h);
    }
    drawUI();
  }

  // 上报调度：
  //  - 正常：按 secrets.h 间隔（30 分钟）报一次
  //  - 失败：不重置计时，2 分钟后重试同一笔，避免 WiFi/服务端抖动导致整晚空档
  const unsigned long RETRY_MS = 120000;  // 失败重试间隔 2 分钟
  bool due = firstReport || (now - lastReport >= REPORT_INTERVAL_MS);
  if (lastReportFailed) due = (now - lastReportAttempt >= RETRY_MS);  // 失败后走重试节奏
  if (sensorOK && due) {
    lastReportAttempt = now;
    bool ok = reportTelemetry();
    lastReportFailed = !ok;
    if (ok) {
      firstReport = false;
      lastReport = now;      // 只有成功才重置 30 分钟计时
    }
  }

  // WiFi 掉线自动重连（独立计时，每 30 秒检查一次）
  if (now - lastWiFiCheck > 30000) {
    lastWiFiCheck = now;
    if (!wifiOK || WiFi.status() != WL_CONNECTED) connectWiFi();
  }

  delay(100);
}
