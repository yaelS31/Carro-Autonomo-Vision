import cv2

# Función de callback para manejar el clic del mouse
def click_event(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:  # clic izquierdo
        # Obtener el valor del pixel en las coordenadas (x, y)
        b, g, r = frame[y, x]
        print(f"Coordenadas: ({x}, {y}) - Color BGR: ({b}, {g}, {r})")

        # Mostrar la información sobre la imagen
        texto = f"({x},{y}) BGR=({b},{g},{r})"
        cv2.putText(frame, texto, (x, y), cv2.FONT_HERSHEY_SIMPLEX,
                    0.5, (255, 255, 255), 1, cv2.LINE_AA)

# Inicializar la cámara
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("No se pudo acceder a la cámara")
    exit()

while True:
    ret, frame = cap.read()
    if not ret:
        print("No se pudo recibir el frame")
        break

    cv2.imshow('Camara', frame)

    # Asignar el evento de clic a la ventana
    cv2.setMouseCallback('Camara', click_event)

    if cv2.waitKey(1) != -1:  # cualquier tecla rompe el bucle
        break

cap.release()
cv2.destroyAllWindows()