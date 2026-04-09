import tkinter as tk
import random

# ------------------ Window Setup ------------------
WIDTH, HEIGHT = 600, 600
root = tk.Tk()
root.title("Cosmic Blaster")

canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="black")
canvas.pack()
canvas.focus_set()

# ------------------ Player Setup ------------------
player_size = 40
player_speed = 8
player = canvas.create_rectangle(WIDTH//2 - player_size//2, HEIGHT-60,
                                 WIDTH//2 + player_size//2, HEIGHT-20, fill="cyan")
move_left_flag = False
move_right_flag = False

# ------------------ Bullets Setup ------------------
bullets = []
bullet_speed = 12
bullet_cooldown = 0
bullet_power = 1

# ------------------ Asteroids Setup ------------------
asteroids = []
asteroid_speed_range = (3, 8)
spawn_rate = 40

# ------------------ Stars Setup ------------------
stars = []
for _ in range(70):
    x = random.randint(0, WIDTH)
    y = random.randint(0, HEIGHT)
    star = canvas.create_oval(x, y, x+2, y+2, fill="white")
    stars.append(star)

# ------------------ Score & Level ------------------
score = 0
level = 1
game_over = False
frame_count = 0

score_text = canvas.create_text(10, 10, anchor="nw", fill="white",
                                font=("Arial", 20),
                                text=f"Score: {score}  Level: {level}")

# Track Game Over text objects
game_over_texts = []

# ------------------ Player Controls ------------------
def key_press(event):
    global move_left_flag, move_right_flag, game_over
    if event.keysym == "Left":
        move_left_flag = True
    elif event.keysym == "Right":
        move_right_flag = True
    elif event.keysym == "space" and not game_over:
        shoot()
    elif event.keysym.lower() == "r" and game_over:
        restart_game()

def key_release(event):
    global move_left_flag, move_right_flag
    if event.keysym == "Left":
        move_left_flag = False
    elif event.keysym == "Right":
        move_right_flag = False

root.bind("<KeyPress>", key_press)
root.bind("<KeyRelease>", key_release)

def shoot():
    global bullet_cooldown
    if bullet_cooldown == 0:
        x1, y1, x2, y2 = canvas.coords(player)
        bullet = canvas.create_rectangle((x1+x2)//2 - 3, y1-10, (x1+x2)//2 + 3, y1, fill="yellow")
        bullets.append(bullet)
        bullet_cooldown = 10

# ------------------ Restart Game ------------------
def restart_game():
    global score, level, game_over, frame_count, spawn_rate, bullets, asteroids, game_over_texts
    score = 0
    level = 1
    frame_count = 0
    spawn_rate = 40
    game_over = False

    # Delete bullets and asteroids
    for b in bullets:
        canvas.delete(b)
    bullets.clear()
    for a in asteroids:
        canvas.delete(a['id'])
    asteroids.clear()

    # Delete Game Over texts
    for t in game_over_texts:
        canvas.delete(t)
    game_over_texts.clear()

    # Reset player position
    canvas.coords(player, WIDTH//2 - player_size//2, HEIGHT-60,
                  WIDTH//2 + player_size//2, HEIGHT-20)
    
    canvas.itemconfig(score_text, text=f"Score: {score}  Level: {level}")
    game_loop()

# ------------------ Game Loop ------------------
def game_loop():
    global frame_count, score, level, bullet_cooldown, game_over, spawn_rate, game_over_texts

    if game_over:
        return

    frame_count += 1

    # Move Player
    x1, y1, x2, y2 = canvas.coords(player)
    if move_left_flag and x1 > 0:
        canvas.move(player, -player_speed, 0)
    if move_right_flag and x2 < WIDTH:
        canvas.move(player, player_speed, 0)

    # Move Bullets
    for bullet in bullets[:]:
        canvas.move(bullet, 0, -bullet_speed)
        bx1, by1, bx2, by2 = canvas.coords(bullet)
        if by2 < 0:
            canvas.delete(bullet)
            bullets.remove(bullet)
    
    if bullet_cooldown > 0:
        bullet_cooldown -= 1

    # Spawn Asteroids
    if frame_count % spawn_rate == 0:
        size = random.randint(20, 60)
        x = random.randint(0, WIDTH - size)
        asteroid_id = canvas.create_oval(x, 0, x+size, size, fill="red")
        speed = random.randint(*asteroid_speed_range) + (level-1)
        asteroids.append({'id': asteroid_id, 'speed': speed})

    # Move Asteroids
    for asteroid_dict in asteroids[:]:
        canvas.move(asteroid_dict['id'], 0, asteroid_dict['speed'])
        ax1, ay1, ax2, ay2 = canvas.coords(asteroid_dict['id'])
        px1, py1, px2, py2 = canvas.coords(player)

        # Collision with player
        if not (ax2 < px1 or ax1 > px2 or ay2 < py1 or ay1 > py2):
            t1 = canvas.create_text(WIDTH//2, HEIGHT//2, text="GAME OVER", fill="yellow", font=("Arial", 40))
            t2 = canvas.create_text(WIDTH//2, HEIGHT//2+50, text="Press 'R' to Restart", fill="white", font=("Arial", 20))
            game_over_texts = [t1, t2]
            game_over = True
            return

        # Remove asteroid if off screen
        if ay1 > HEIGHT:
            canvas.delete(asteroid_dict['id'])
            asteroids.remove(asteroid_dict)
            score += 1
            # Level up every 100 points
            new_level = score // 100 + 1
            if new_level != level:
                level = new_level
                if spawn_rate > 10:
                    spawn_rate -= 2
            canvas.itemconfig(score_text, text=f"Score: {score}  Level: {level}")

    # Bullet-Asteroid Collisions
    for bullet in bullets[:]:
        bx1, by1, bx2, by2 = canvas.coords(bullet)
        for asteroid_dict in asteroids[:]:
            ax1, ay1, ax2, ay2 = canvas.coords(asteroid_dict['id'])
            if not (bx2 < ax1 or bx1 > ax2 or by2 < ay1 or by1 > ay2):
                canvas.delete(bullet)
                canvas.delete(asteroid_dict['id'])
                bullets.remove(bullet)
                asteroids.remove(asteroid_dict)
                score += 5 * bullet_power
                # Level up every 100 points
                new_level = score // 100 + 1
                if new_level != level:
                    level = new_level
                    if spawn_rate > 10:
                        spawn_rate -= 2
                canvas.itemconfig(score_text, text=f"Score: {score}  Level: {level}")
                break

    # Move Stars
    for star in stars:
        canvas.move(star, 0, 2)
        x1, y1, x2, y2 = canvas.coords(star)
        if y1 > HEIGHT:
            x = random.randint(0, WIDTH)
            canvas.coords(star, x, 0, x+2, 2)
            canvas.itemconfig(star, fill=random.choice(["white","yellow","lightblue"]))

    root.after(30, game_loop)

game_loop()
root.mainloop()
