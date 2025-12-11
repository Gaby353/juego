import pygame
import random
import os

pygame.init()

# --- Ventana ---
ANCHO = 600
ALTO = 700
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Objetos que caen")

# --- Fondo ---
fondo = pygame.image.load("fondo1.png")
fondo = pygame.transform.scale(fondo, (ANCHO, ALTO))

# --- Colores ---
BLANCO = (255, 255, 255)
VERDE = (0, 255, 0)
ROJO = (255, 0, 0)
GRIS = (150, 150, 150)

# --- RECORD ---
if os.path.exists("record.txt"):
    with open("record.txt", "r") as f:
        record = int(f.read())
else:
    record = 0


# --- Variables del juego ---
def reiniciar_juego():
    global img_derecha, img_izquierda, imagen_jugador, player_w, player_h
    global player_x, player_y, velocidad_jugador
    global imagen_peligro
    global objetos, velocidad_objetos, tiempo_nuevo
    global nivel, puntos_para_subir
    global puntaje, vida
    global frame, jugando
    global mensaje_temporal, mensaje_tiempo
    global pausa

    # Jugador
    img_derecha = pygame.image.load("imagen1.png")
    img_izquierda = pygame.image.load("imagen2.png")
    img_derecha = pygame.transform.scale(img_derecha, (100, 100))
    img_izquierda = pygame.transform.scale(img_izquierda, (100, 100))
    imagen_jugador = img_derecha

    player_w, player_h = imagen_jugador.get_size()
    player_x = ANCHO // 2 - player_w // 2
    player_y = ALTO - player_h - 120
    velocidad_jugador = 7

    # Objeto peligro
    imagen_peligro = pygame.image.load("peligro1.png")
    imagen_peligro = pygame.transform.scale(imagen_peligro, (50, 50))

    # Objetos
    objetos = []
    velocidad_objetos = 2.2    # Más lento como pediste
    tiempo_nuevo = 45

    nivel = 1
    puntos_para_subir = 10

    puntaje = 0
    vida = 3
    frame = 0
    jugando = True

    # Mensajes flotantes
    mensaje_temporal = ""
    mensaje_tiempo = 0

    pausa = False


reiniciar_juego()

# --- Fuentes ---
fuente = pygame.font.SysFont(None, 40)
fuente_grande = pygame.font.SysFont(None, 70)

clock = pygame.time.Clock()


# --- Crear objetos ---
def crear_objeto():
    tipo = random.choice(["bueno", "malo"])
    x = random.randint(0, ANCHO - 50)
    y = -50
    return {"x": x, "y": y, "tipo": tipo}


# --- Mensajes flotantes ---
def mostrar_mensaje_flotante(texto, duracion=90):
    global mensaje_temporal, mensaje_tiempo
    mensaje_temporal = texto
    mensaje_tiempo = duracion


# ---------------- BUCLE PRINCIPAL ----------------
running = True
while running:

    while jugando:

        clock.tick(60)
        pantalla.blit(fondo, (0, 0))

        # Eventos
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                jugando = False
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:  # Pausa
                    pausa = not pausa

        if pausa:
            pausa_text = fuente_grande.render("PAUSA", True, BLANCO)
            pantalla.blit(pausa_text, (ANCHO//2 - 80, ALTO//2 - 50))
            pygame.display.update()
            continue

        keys = pygame.key.get_pressed()

        # Movimiento del jugador
        if keys[pygame.K_LEFT]:
            player_x -= velocidad_jugador
            imagen_jugador = img_izquierda
        elif keys[pygame.K_RIGHT]:
            player_x += velocidad_jugador
            imagen_jugador = img_derecha

        player_x = max(0, min(ANCHO - player_w, player_x))

        # Crear objetos
        frame += 1
        if frame % tiempo_nuevo == 0:
            objetos.append(crear_objeto())

        # ---- SUBIR DE NIVEL ----
        if puntaje >= nivel * puntos_para_subir:
            nivel += 1
            velocidad_objetos += 0.5
            player_y = max(100, player_y - 10)

            # Mensajes cada 3 niveles
            if nivel % 3 == 0:
                mensajes = [
                    "INSANO 🔥🔥🔥",
                    "NO MAMES VAS VOLANDO 💥",
                    "IMPARABLE 😈🔥",
                    "DIOS DEL TECLADO 😎",
                    "MODO DEMONIO ACTIVADO 👹🔥"
                ]
                mostrar_mensaje_flotante(random.choice(mensajes))

        # Mover objetos
        for obj in objetos[:]:
            obj["y"] += velocidad_objetos

            rect_player = pygame.Rect(player_x, player_y, player_w, player_h)

            if obj["tipo"] == "bueno":
                rect_obj = pygame.Rect(obj["x"], obj["y"], 40, 40)
            else:
                rect_obj = pygame.Rect(obj["x"], obj["y"], 50, 50)

            if rect_player.colliderect(rect_obj):

                if obj["tipo"] == "bueno":
                    puntaje += 1
                else:
                    vida -= 1

                objetos.remove(obj)

            elif obj["y"] > ALTO:
                objetos.remove(obj)

        # Dibujar jugador
        pantalla.blit(imagen_jugador, (player_x, player_y))

        # Dibujar objetos
        for obj in objetos:
            if obj["tipo"] == "bueno":
                pygame.draw.rect(pantalla, VERDE, (obj["x"], obj["y"], 40, 40))
            else:
                pantalla.blit(imagen_peligro, (obj["x"], obj["y"]))

        # HUD
        texto = fuente.render(
            f"Puntos: {puntaje}   Vida: {vida}   Nivel: {nivel}   Record: {record}",
            True, BLANCO
        )
        pantalla.blit(texto, (20, 20))

        # ---- Mostrar mensaje flotante ----
        if mensaje_tiempo > 0:
            mensaje_tiempo -= 1
            msg = fuente_grande.render(mensaje_temporal, True, BLANCO)
            pantalla.blit(msg, (ANCHO//2 - msg.get_width()//2, 150))

        # GAME OVER
        if vida <= 0:
            jugando = False

        pygame.display.update()

    # ----------------- GAME OVER -----------------

    pantalla.blit(fondo, (0, 0))

    textoGO = fuente_grande.render("GAME OVER", True, ROJO)
    pantalla.blit(textoGO, (ANCHO//2 - 150, ALTO//2 - 100))

    texto_final = fuente.render(f"Puntaje final: {puntaje}", True, BLANCO)
    pantalla.blit(texto_final, (ANCHO//2 - 120, ALTO//2 - 40))

    # Actualizar récord
    if puntaje > record:
        record = puntaje
        with open("record.txt", "w") as f:
            f.write(str(record))

        nuevo = fuente.render("¡Nuevo récord!", True, VERDE)
        pantalla.blit(nuevo, (ANCHO//2 - 110, ALTO//2))

    # Botón reiniciar
    boton_rect = pygame.Rect(ANCHO//2 - 100, ALTO//2 + 80, 200, 60)
    pygame.draw.rect(pantalla, GRIS, boton_rect)
    texto_boton = fuente.render("Reiniciar", True, BLANCO)
    pantalla.blit(texto_boton, (ANCHO//2 - 60, ALTO//2 + 95))

    pygame.display.update()

    # Esperar click
    esperando = True
    while esperando:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                esperando = False
                running = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                if boton_rect.collidepoint(mx, my):
                    reiniciar_juego()
                    esperando = False

pygame.quit()
