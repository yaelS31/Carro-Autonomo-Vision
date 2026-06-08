# 🚗 Vehículo Autónomo Seguidor de Color

Este proyecto transforma un carro de juguete de control remoto en un vehículo autónomo. Utiliza visión artificial para identificar objetos de color rojo, calcular la distancia y el ángulo de desviación, y enviar comandos de movimiento en tiempo real para perseguir el objeto o detenerse si está demasiado cerca. 

Desarrollado como proyecto escolar para la carrera de Ingeniería en Sistemas Inteligentes.

## 🏗️ Arquitectura del Sistema

El proyecto opera bajo una arquitectura de microservicios distribuidos a través de Wi-Fi y comunicación Serial:

1. **Visión Artificial (Python + OpenCV):** Se ejecuta en una computadora cliente. Captura el flujo de video, procesa la máscara de color en el espacio HSV, calcula el centro de masa del objeto y determina la velocidad y dirección requeridas.
2. **Streaming de Video (ESP32-CAM):** Actúa como un servidor web que transmite el video capturado en formato MJPEG directamente a la computadora cliente.
3. **Puente de Red (ESP32):** Recibe peticiones HTTP asíncronas desde el script de Python y las traduce a comandos de un solo carácter, enviándolos vía UART.
4. **Control de Tracción (Arduino Uno + L298N):** Escucha los comandos seriales en el pin D2 mediante `SoftwareSerial`. Aplica PWM a los motores de dirección y avance usando rampas de aceleración suaves.

## 🛠️ Hardware Requerido

* 1x Chasis de carro RC con motores DC.
* 1x Placa Arduino Uno.
* 1x Módulo ESP32 (Actúa como puente de red).
* 1x Módulo ESP32-CAM (Cámara AI-Thinker).
* 1x Puente H L298N.
* Fuentes de alimentación independientes (ej. baterías Li-ion en serie para el Puente H / Batería externa o módulo Buck Converter a 5V para los ESP).

## 📂 Estructura del Repositorio

* `python_vision/`: Contiene el script principal en Python para el seguimiento de color.
* `arduino_control/`: Código en C++ para la placa Arduino Uno encargada del control de motores.
* `esp32_bridge/`: Código del servidor HTTP que enlaza la computadora con el Arduino.
* `esp32_cam/`: Código optimizado para baja latencia del servidor de streaming MJPEG.

## 🚀 Instalación y Uso

1. **Configuración de Hardware:**
   * Conectar el Pin 17 (TX2) del ESP32 Puente al Pin D2 del Arduino.
   * Unificar todas las tierras (GND) del sistema.
2. **Carga de Firmware:**
   * Configura tus credenciales Wi-Fi (`ssid` y `password`) en los códigos de ambos ESP32.
   * Carga cada código en su respectiva placa usando el IDE de Arduino.
3. **Ejecución del Entorno:**
   * Instala las dependencias en Python: `pip install opencv-python numpy requests`
   * Actualiza las variables `IP_CAMARA` e `IP_PUENTE` en el script de Python con las IPs asignadas por tu router local.
   * Ejecuta el script principal: `python3 PracticaMovimientoMotor.py`
