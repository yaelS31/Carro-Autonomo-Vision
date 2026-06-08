import cv2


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

    
    if cv2.waitKey(1) != -1:  
        break


cap.release()
cv2.destroyAllWindows()