// ESP32 firmware: one servo pulls the tendons that close all fingers together.
// Requires the ESP32Servo library.
#include <ESP32Servo.h>
#include <WebServer.h>
#include <WiFi.h>
#include "secrets.h"

const int SERVO_PIN = 18;
const int OPEN_ANGLE = 0;     // calibrate to the built hand
const int CLOSED_ANGLE = 150; // lower this if the strings over-tighten
const int STEP_DELAY_MS = 8;

Servo tendon;
WebServer server(80);
int currentAngle = OPEN_ANGLE;
int targetAngle = OPEN_ANGLE;
unsigned long lastStep = 0;

void setTarget(int angle, const char* reply) {
  targetAngle = angle;
  server.send(200, "text/plain", reply);
}

void setup() {
  Serial.begin(115200);
  tendon.setPeriodHertz(50);
  tendon.attach(SERVO_PIN, 500, 2400);
  tendon.write(currentAngle);

  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.print("\nHand address: http://");
  Serial.println(WiFi.localIP());

  server.on("/grip", HTTP_POST, []() { setTarget(CLOSED_ANGLE, "gripping"); });
  server.on("/release", HTTP_POST, []() { setTarget(OPEN_ANGLE, "releasing"); });
  server.on("/status", HTTP_GET, []() {
    server.send(200, "text/plain", targetAngle == CLOSED_ANGLE ? "closed" : "open");
  });
  server.begin();
}

void loop() {
  server.handleClient();
  // Move one degree at a time so the strings are not jerked.
  if (currentAngle != targetAngle && millis() - lastStep >= STEP_DELAY_MS) {
    lastStep = millis();
    currentAngle += targetAngle > currentAngle ? 1 : -1;
    tendon.write(currentAngle);
  }
}
