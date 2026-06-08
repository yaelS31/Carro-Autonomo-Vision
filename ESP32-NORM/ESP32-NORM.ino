#include <WiFi.h>
#include <WebServer.h>

const char* ssid = "Pocillos_2.4GHz";
const char* password = "Interasus34";

WebServer server(80);

// UART hacia Arduino
// RX2 = GPIO16, TX2 = GPIO17
HardwareSerial ArduinoSerial(2);

void mandarArduino(String cmd) {
  ArduinoSerial.println(cmd);
  Serial.println("Enviado a Arduino: " + cmd);
}

void setup() {
  Serial.begin(115200);

  // Comunicación ESP32 → Arduino
  ArduinoSerial.begin(9600, SERIAL_8N1, 16, 17);

  WiFi.begin(ssid, password);
  WiFi.setSleep(false);

  Serial.print("Conectando a WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println();
  Serial.println("WiFi conectado");
  Serial.print("IP ESP32 puente: ");
  Serial.println(WiFi.localIP());

  server.on("/A", []() {
    mandarArduino("A");
    server.send(200, "text/plain", "A");
  });

  server.on("/P", []() {
    mandarArduino("P");
    server.send(200, "text/plain", "P");
  });

  server.on("/L", []() {
    mandarArduino("L");
    server.send(200, "text/plain", "L");
  });

  server.on("/R", []() {
    mandarArduino("R");
    server.send(200, "text/plain", "R");
  });

  server.on("/C", []() {
    mandarArduino("C");
    server.send(200, "text/plain", "C");
  });

  server.on("/S", []() {
    mandarArduino("S");
    server.send(200, "text/plain", "S");
  });

  server.on("/V", []() {
    if (server.hasArg("valor")) {
      String cmd = "V" + server.arg("valor");
      mandarArduino(cmd);
      server.send(200, "text/plain", cmd);
    } else {
      server.send(400, "text/plain", "Falta valor");
    }
  });

  server.on("/D", []() {
    if (server.hasArg("valor")) {
      String cmd = "D" + server.arg("valor");
      mandarArduino(cmd);
      server.send(200, "text/plain", cmd);
    } else {
      server.send(400, "text/plain", "Falta valor");
    }
  });

  server.begin();
  Serial.println("Servidor iniciado");
}

void loop() {
  server.handleClient();
}
