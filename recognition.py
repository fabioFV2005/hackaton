import cv2
import face_recognition
import os

# Cargar todas las imágenes de la carpeta faces
known_faces = []
known_names = []
faces_folder = "./static/faces/"

print("Cargando imágenes de referencia...")
for filename in os.listdir(faces_folder):
    if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
        image_path = os.path.join(faces_folder, filename)
        image = cv2.imread(image_path)
        
        if image is not None:
            face_locations = face_recognition.face_locations(image)
            if face_locations:
                face_encoding = face_recognition.face_encodings(image, known_face_locations=[face_locations[0]])[0]
                known_faces.append(face_encoding)
                # Usar el nombre del archivo sin extensión
                name = os.path.splitext(filename)[0]
                known_names.append(name)
                print(f"Imagen cargada: {name}")

print(f"Total de personas registradas: {len(known_names)}")
if len(known_names) == 0:
    print("ERROR: No se encontraron imágenes válidas en la carpeta faces")
    exit()
'''
cv2.rectangle(image, (face_loc[3], face_loc[0]), (face_loc[1], face_loc[2]), (0, 255, 0))
cv2.imshow("Image", image)
cv2.waitKey(0)
cv2.destroyAllWindows()'''

######################################################################################
# Video Streaming

print("Iniciando verificación facial...")
print("Buscando a Fabio... Presiona ESC para salir manualmente.")

# Intentar abrir la cámara con diferentes métodos
cap = None
for i in range(3):  # Probar cámaras 0, 1, 2
    try:
        print(f"Intentando abrir cámara {i}...")
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            print(f"Cámara {i} abierta correctamente")
            break
        else:
            cap.release()
    except:
        print(f"Error al abrir cámara {i}")

if cap is None or not cap.isOpened():
    print("ERROR: No se pudo abrir ninguna cámara")
    print("Verifique que:")
    print("1. La cámara esté conectada")
    print("2. No esté siendo usada por otra aplicación")
    print("3. Tenga permisos para acceder a la cámara")
    exit()

# Configurar propiedades de la cámara para mejor rendimiento
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FPS, 30)

print("Iniciando reconocimiento facial...")

while True:
     ret, frame = cap.read()
     if ret == False: 
          print("Error al leer frame de la cámara")
          break
     frame = cv2.flip(frame, 1)

     face_locations = face_recognition.face_locations(frame, model="hog")
     
     # Mostrar estado cuando no hay caras detectadas
     if face_locations == []:
          cv2.putText(frame, "Buscando rostro...", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
     else:
          for face_location in face_locations:
               face_frame_encodings = face_recognition.face_encodings(frame, known_face_locations=[face_location])[0]
               
               # Comparar con todas las caras conocidas usando un umbral más estricto
               results = face_recognition.compare_faces(known_faces, face_frame_encodings, tolerance=0.5)
               distances = face_recognition.face_distance(known_faces, face_frame_encodings)
               
               # Buscar la mejor coincidencia
               best_match_index = None
               if True in results:
                    best_match_index = distances.argmin()
                    # Verificar que la distancia sea lo suficientemente pequeña (más estricto)
                    if distances[best_match_index] > 0.5:
                         best_match_index = None

               if best_match_index is not None:
                    name = known_names[best_match_index]
                    confidence = 1 - distances[best_match_index]
                    text = f"{name} - Verificado ({confidence:.2f})"
                    color = (125, 220, 0)
                    
                    # Mostrar mensaje de verificación exitosa
                    cv2.rectangle(frame, (face_location[3], face_location[2]), (face_location[1], face_location[2] + 30), color, -1)
                    cv2.rectangle(frame, (face_location[3], face_location[0]), (face_location[1], face_location[2]), color, 2)
                    cv2.putText(frame, text, (face_location[3], face_location[2] + 20), 2, 0.5, (255, 255, 255), 1)
                    
                    # Mostrar el frame con la verificación exitosa
                    cv2.imshow("Frame", frame)
                    cv2.waitKey(2000)  # Mostrar por 2 segundos
                    
                    # Cerrar y mostrar mensaje de confirmación
                    print(f"¡VERIFICACIÓN EXITOSA! Persona identificada correctamente como {name} (confianza: {confidence:.2f})")
                    cap.release()
                    cv2.destroyAllWindows()
                    exit()
               else:
                    text = "Persona no autorizada"
                    color = (50, 50, 255)
                    
                    # Dibujar rectángulo rojo para persona no autorizada
                    cv2.rectangle(frame, (face_location[3], face_location[2]), (face_location[1], face_location[2] + 30), color, -1)
                    cv2.rectangle(frame, (face_location[3], face_location[0]), (face_location[1], face_location[2]), color, 2)
                    cv2.putText(frame, text, (face_location[3], face_location[2] + 20), 2, 0.6, (255, 255, 255), 1)


     cv2.imshow("Frame", frame)
     k = cv2.waitKey(1)
     if k == 27 & 0xFF:
          break

cap.release()
cv2.destroyAllWindows()