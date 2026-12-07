/*
 * 面包板 Blink 最小验证（独立工程，不动 oled-test 的 30 分钟长测固件）
 *
 * 接线：GPIO4 -> 220Ω(或 330Ω) -> LED 阳极(长脚) -> LED 阴极(短脚) -> GND
 *      板子 GND 必须与面包板 GND 共地
 *
 * 验收：LED 每秒闪一次；串口 115200 循环打印 ON / OFF
 *
 * 注意：GPIO4 在完整方案里是 MAX98357A 的 BCLK，零件到货后要挪走，
 *       这里只是临时借用（文档已确认它避开 strapping / USB / Flash 占用脚）。
 */
#include <Arduino.h>

#define PIN_LED 4

void setup() {
  Serial.begin(115200);
  delay(200);
  pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_LED, LOW);
  Serial.println("[blink] GPIO4 -> LED, 1Hz");
}

void loop() {
  digitalWrite(PIN_LED, HIGH);
  Serial.println("ON");
  delay(500);
  digitalWrite(PIN_LED, LOW);
  Serial.println("OFF");
  delay(500);
}
