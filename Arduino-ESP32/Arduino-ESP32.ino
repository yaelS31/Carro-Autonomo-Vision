#include <SoftwareSerial.h>

// RX = D2, TX = D3
// Solo usamos RX porque el Arduino solo recibe comandos del ESP32
SoftwareSerial espSerial(2, 3);

// Motor A: dirección
const int ENA = 5;
const int IN1 = 7;
const int IN2 = 8;

// Motor B: avance
const int ENB = 6;
const int IN3 = 9;
const int IN4 = 10;

int pwmDireccion = 180;
int pwmVelObjetivo = 150;

const int pasoPWM = 5;
const unsigned long intervaloMs = 20;

bool dirIzq = false;
bool dirDer = false;
bool avanzar = false;

int pwmVelActual = 0;
unsigned long tPrev = 0;

String comando = "";

void setup() {
  Serial.begin(9600);
  espSerial.begin(9600);

  pinMode(ENA, OUTPUT);
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);

  pinMode(ENB, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);

  stopTodo();

  Serial.println("Arduino listo esperando comandos del ESP32");
}

void loop() {
  while (espSerial.available()) {
    char c = espSerial.read();

    if (c == '\n') {
      procesarComando(comando);
      comando = "";
    } else {
      comando += c;
    }
  }

  aplicarDireccion();
  aplicarVelocidadConRampa();
}

void procesarComando(String cmd) {
  cmd.trim();

  Serial.print("Comando recibido: ");
  Serial.println(cmd);

  if (cmd == "L") {
    dirIzq = true;
    dirDer = false;
  } 
  else if (cmd == "R") {
    dirDer = true;
    dirIzq = false;
  } 
  else if (cmd == "C") {
    dirIzq = false;
    dirDer = false;
  } 
  else if (cmd == "A") {
    avanzar = true;
  } 
  else if (cmd == "P") {
    avanzar = false;
  } 
  else if (cmd == "S") {
    stopTodo();
  } 
  else if (cmd.startsWith("V")) {
    int v = cmd.substring(1).toInt();
    pwmVelObjetivo = constrain(v, 0, 255);
  } 
  else if (cmd.startsWith("D")) {
    int d = cmd.substring(1).toInt();
    pwmDireccion = constrain(d, 0, 255);
  }
}

void aplicarDireccion() {
  if (dirIzq) {
    digitalWrite(IN1, HIGH);
    digitalWrite(IN2, LOW);
    analogWrite(ENA, pwmDireccion);
  } 
  else if (dirDer) {
    digitalWrite(IN1, LOW);
    digitalWrite(IN2, HIGH);
    analogWrite(ENA, pwmDireccion);
  } 
  else {
    analogWrite(ENA, 0);
    digitalWrite(IN1, LOW);
    digitalWrite(IN2, LOW);
  }
}

void aplicarVelocidadConRampa() {
  if (avanzar) {
    digitalWrite(IN3, HIGH);
    digitalWrite(IN4, LOW);
  } else {
    digitalWrite(IN3, LOW);
    digitalWrite(IN4, LOW);
  }

  unsigned long ahora = millis();

  if (ahora - tPrev >= intervaloMs) {
    tPrev = ahora;

    int objetivo = avanzar ? pwmVelObjetivo : 0;

    if (pwmVelActual < objetivo) {
      pwmVelActual += pasoPWM;
      if (pwmVelActual > objetivo) pwmVelActual = objetivo;
    } 
    else if (pwmVelActual > objetivo) {
      pwmVelActual -= pasoPWM;
      if (pwmVelActual < objetivo) pwmVelActual = objetivo;
    }

    analogWrite(ENB, pwmVelActual);
  }
}

void stopTodo() {
  dirIzq = false;
  dirDer = false;
  avanzar = false;

  analogWrite(ENA, 0);
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);

  pwmVelActual = 0;
  analogWrite(ENB, 0);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
}
