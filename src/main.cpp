#include <Arduino.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

const char* WIFI_SSID = "Wokwi-GUEST";
const char* WIFI_PASS = "";
const char* SERVER_URL = "http://192.168.100.64:8000/api/state";

const int LED_PIN = 2;

void setup() {
    Serial.begin(115200);
    pinMode(LED_PIN, OUTPUT);
    digitalWrite(LED_PIN, LOW);

    WiFi.begin(WIFI_SSID, WIFI_PASS);
    Serial.print("Connecting to WiFi");

    while (WiFi.status() != WL_CONNECTED) {
        delay(500);
        Serial.print(".");
    }

    Serial.println("\nConnected!");
    Serial.print("IP: ");
    Serial.println(WiFi.localIP());
}

void loop() {
    if (WiFi.status() == WL_CONNECTED) {
        HTTPClient http;
        http.begin(SERVER_URL);

        int statusCode = http.GET();

        if (statusCode == 200) {
            String response = http.getString();
            Serial.print("Response: ");
            Serial.println(response);

            JsonDocument doc;
            DeserializationError error = deserializeJson(doc, response);

            if (!error) {
                bool isOn = doc["is_on"];

                if (isOn) {
                    digitalWrite(LED_PIN, HIGH);
                    Serial.println("LED: ON");
                } else {
                    digitalWrite(LED_PIN, LOW);
                    Serial.println("LED: OFF");
                }
            } else {
                Serial.print("JSON parse error: ");
                Serial.println(error.c_str());
            }
        } else {
            Serial.print("HTTP error: ");
            Serial.println(statusCode);
        }

        http.end();
    }

    delay(2000);
}
