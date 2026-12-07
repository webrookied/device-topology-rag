/*
 * PIR 接线诊断固件 v2（增强版，替代原 pir-test 简洁版）
 *
 * 原版只读 GPIO12 打印 MOTION / CLEAR；v2 增加两项不依赖晃手、不依赖万用表的判据：
 *   1) 上电时对每个 GPIO 做「浮空读」+「内部上拉读」两次比较：
 *      - 浮空 LOW / 上拉 HIGH  => 该脚悬空，没有线接上（或外部没驱动）
 *      - 浮空 LOW / 上拉 LOW   => 被外部强驱动为低 —— OUT 真的接着这个脚
 *      - 浮空 HIGH             => 外部上拉或当前输出高（如 I2C 空闲）
 *      原理：ESP32 内部上拉约 45kΩ，悬空脚会被拉成 HIGH；
 *            若模块 OUT 是推挽输出并驱动 LOW，就能压过上拉仍读 LOW。
 *   2) 全 GPIO 扫描：晃手时哪个脚跳变，就说明蓝线实际插在哪个脚，
 *      用来发现「以为插 GPIO12、其实插到 GPIO13」这类错脚。
 *
 * 避开危险脚：19 / 20（USB D- / D+，动了会断串口）、26~37（flash / PSRAM）、
 *             43 / 44（UART0）。
 *
 * 接线：PIR VCC -> 5V / VIN（HC-SR501 必须 5V），GND -> GND（共地），OUT -> GPIO12
 * 验收：上电表里有脚显示 DRIVEN LOW，且晃手时该脚出现 LOW -> HIGH = 模块真的接上了。
 */
#include <Arduino.h>

// 双串口输出：原生 USB CDC (COM4) 与 UART0/CH343 (COM3) 同时打印，
// USB 线插到任意一个 Type-C 口都能看到日志。
#define DUAL_PRINT(...)  do { Serial.printf(__VA_ARGS__); Serial0.printf(__VA_ARGS__); } while (0)
#define DUAL_PRINTLN(s)  do { Serial.println(s);         Serial0.println(s);         } while (0)

#define PIN_PIR 12

const int SCAN_PINS[] = {0, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13,
                         15, 16, 17, 18, 21, 38, 39, 40, 41, 42, 46, 47, 48};
const int N = sizeof(SCAN_PINS) / sizeof(SCAN_PINS[0]);
int last[N];
unsigned long lastBeat = 0;

void setup() {
  Serial.begin(115200);
  Serial0.begin(115200);
  delay(300);
  DUAL_PRINTLN("[SCAN] === PIR wiring diagnostic v2 ===");

  int floating[N];
  for (int i = 0; i < N; i++) {
    pinMode(SCAN_PINS[i], INPUT);
    delay(2);
    floating[i] = digitalRead(SCAN_PINS[i]);
  }

  DUAL_PRINTLN("[SCAN] GPIO  FLOAT  PULLUP  VERDICT");
  for (int i = 0; i < N; i++) {
    pinMode(SCAN_PINS[i], INPUT_PULLUP);
    delay(3);
    int pulled = digitalRead(SCAN_PINS[i]);
    const char* verdict;
    if (floating[i] == LOW && pulled == HIGH)      verdict = "FLOATING (no wire / not driven)";
    else if (floating[i] == LOW && pulled == LOW)  verdict = "DRIVEN LOW (OUT connected!)";
    else if (floating[i] == HIGH)                  verdict = "HIGH (pulled up / idle bus)";
    else                                           verdict = "check manually";
    DUAL_PRINT("[SCAN] %-4d  %-5s  %-6s  %s\n",
                  SCAN_PINS[i], floating[i] ? "HIGH" : "LOW",
                  pulled ? "HIGH" : "LOW", verdict);
    pinMode(SCAN_PINS[i], INPUT);
    last[i] = digitalRead(SCAN_PINS[i]);
  }
  DUAL_PRINTLN("[SCAN] --- watching all pins, wave hand in front of PIR ---");
  lastBeat = millis();
}

void loop() {
  for (int i = 0; i < N; i++) {
    int v = digitalRead(SCAN_PINS[i]);
    if (v != last[i]) {
      last[i] = v;
      DUAL_PRINT("[SCAN] %lums  GPIO%-2d -> %s\n", millis(), SCAN_PINS[i],
                    v ? "HIGH 3.3V" : "LOW 0V");
      if (SCAN_PINS[i] == PIN_PIR) {
        DUAL_PRINT("[PIR] %s\n", v ? "MOTION (HIGH 3.3V)" : "CLEAR (LOW 0V)");
      }
    }
  }
  if (millis() - lastBeat >= 5000) {
    lastBeat = millis();
    DUAL_PRINT("[SCAN] IDLE GPIO12=%s\n", digitalRead(PIN_PIR) ? "HIGH" : "LOW");
  }
  delay(50);
}
