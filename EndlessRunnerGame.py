import tkinter as tk
import random

# Game Configuration
WIDTH = 800
HEIGHT = 350
GROUND_Y = 280
GRAVITY = 1.2
JUMP_STRENGTH = -18
INITIAL_SPEED = 7

class EndlessRunner:
    def __init__(self, window):
        self.window = window
        self.window.title("Endless Runner - Built with Tkinter")
        self.window.resizable(False, False)

        # Canvas Setup
        self.canvas = tk.Canvas(window, width=WIDTH, height=HEIGHT, bg="#1E1E2E", highlightthickness=0)
        self.canvas.pack()

        # Game Variables
        self.score = 0
        self.high_score = 0
        self.speed = INITIAL_SPEED
        self.is_running = True
        self.spawn_timer = 0
        self.next_spawn = 60

        # Player Properties
        self.player_x = 90
        self.player_y = GROUND_Y - 40
        self.player_w = 35
        self.player_h = 40
        self.velocity_y = 0
        self.is_jumping = False
        self.anim_counter = 0

        # Lists to track animated elements
        self.obstacles = []
        self.clouds = []

        # Controls
        self.window.bind("<space>", self.jump)
        self.window.bind("<Up>", self.jump)
        self.window.bind("<r>", self.restart)
        self.window.bind("<R>", self.restart)

        self.setup_scene()
        self.game_loop()

    def setup_scene(self):
        self.canvas.delete("all")
        self.obstacles.clear()
        self.clouds.clear()

        # Draw Ground
        self.canvas.create_rectangle(0, GROUND_Y, WIDTH, HEIGHT, fill="#2A2A40", outline="")
        self.canvas.create_line(0, GROUND_Y, WIDTH, GROUND_Y, fill="#00FF88", width=3)

        # Create Background Clouds
        for i in range(4):
            cx = random.randint(100, WIDTH)
            cy = random.randint(40, 130)
            cloud = self.canvas.create_oval(cx, cy, cx + 60, cy + 25, fill="#2E2E48", outline="")
            self.clouds.append(cloud)

        # Create Player Character (Body + Eye for animation)
        self.player_body = self.canvas.create_rectangle(
            self.player_x, self.player_y,
            self.player_x + self.player_w, self.player_y + self.player_h,
            fill="#00D4FF", outline="#FFFFFF", width=2
        )
        self.player_eye = self.canvas.create_rectangle(
            self.player_x + 22, self.player_y + 8,
            self.player_x + 28, self.player_y + 14,
            fill="#1E1E2E", outline=""
        )

        # Score UI
        self.score_text = self.canvas.create_text(
            WIDTH - 20, 25, anchor="ne",
            text=f"Score: 0   Best: {self.high_score}",
            fill="#FFFFFF", font=("Consolas", 16, "bold")
        )

    def jump(self, event=None):
        if not self.is_jumping and self.is_running:
            self.velocity_y = JUMP_STRENGTH
            self.is_jumping = True

    def spawn_obstacle(self):
        # Randomly choose between a tall hurdle or a wide block
        obs_type = random.choice(["tall", "wide"])
        if obs_type == "tall":
            w, h = 25, 50
            color = "#FF3366"
        else:
            w, h = 45, 30
            color = "#FF9900"

        x1 = WIDTH + 20
        y1 = GROUND_Y - h
        obs_id = self.canvas.create_rectangle(x1, y1, x1 + w, GROUND_Y, fill=color, outline="#FFFFFF", width=1)
        self.obstacles.append(obs_id)

    def animate_player(self):
        # Simple running bobbing animation when on the ground
        self.anim_counter += 1
        if not self.is_jumping:
            offset = -3 if (self.anim_counter // 5) % 2 == 0 else 0
            self.canvas.coords(
                self.player_body,
                self.player_x, self.player_y + offset,
                self.player_x + self.player_w, GROUND_Y
            )
            self.canvas.coords(
                self.player_eye,
                self.player_x + 22, self.player_y + 8 + offset,
                self.player_x + 28, self.player_y + 14 + offset
            )
        else:
            self.canvas.coords(
                self.player_body,
                self.player_x, self.player_y,
                self.player_x + self.player_w, self.player_y + self.player_h
            )
            self.canvas.coords(
                self.player_eye,
                self.player_x + 22, self.player_y + 8,
                self.player_x + 28, self.player_y + 14
            )

    def check_collision(self, obs_id):
        px1, py1, px2, py2 = self.canvas.coords(self.player_body)
        ox1, oy1, ox2, oy2 = self.canvas.coords(obs_id)

        # Slightly forgiving hitbox (shrink by 3 pixels)
        if px2 - 3 > ox1 and px1 + 3 < ox2 and py2 - 3 > oy1 and py1 + 3 < oy2:
            return True
        return False

    def game_loop(self):
        if not self.is_running:
            return

        # 1. Apply Jump & Gravity Physics
        if self.is_jumping:
            self.player_y += self.velocity_y
            self.velocity_y += GRAVITY

            # Land back on ground
            if self.player_y >= GROUND_Y - self.player_h:
                self.player_y = GROUND_Y - self.player_h
                self.velocity_y = 0
                self.is_jumping = False

        self.animate_player()

        # 2. Move Background Clouds (Parallax effect)
        for cloud in self.clouds:
            self.canvas.move(cloud, -1.5, 0)
            cx1, cy1, cx2, cy2 = self.canvas.coords(cloud)
            if cx2 < 0:
                self.canvas.coords(cloud, WIDTH + 20, cy1, WIDTH + 80, cy2)

        # 3. Obstacle Spawning Logic
        self.spawn_timer += 1
        if self.spawn_timer >= self.next_spawn:
            self.spawn_obstacle()
            self.spawn_timer = 0
            # Randomize distance between obstacles
            self.next_spawn = random.randint(45, 95)

        # 4. Move Obstacles & Check Collisions
        for obs in list(self.obstacles):
            self.canvas.move(obs, -self.speed, 0)
            ox1, oy1, ox2, oy2 = self.canvas.coords(obs)

            if self.check_collision(obs):
                self.game_over()
                return

            # Remove off-screen obstacles
            if ox2 < 0:
                self.canvas.delete(obs)
                self.obstacles.remove(obs)

        # 5. Update Score & Increase Difficulty
        self.score += 1
        if self.score % 250 == 0:
            self.speed += 0.5  # Game gets faster over time

        self.canvas.itemconfig(self.score_text, text=f"Score: {self.score // 5}   Best: {self.high_score}")

        # Schedule next frame (~60 FPS)
        self.window.after(16, self.game_loop)

    def game_over(self):
        self.is_running = False
        current_final = self.score // 5
        if current_final > self.high_score:
            self.high_score = current_final

        self.canvas.create_rectangle(WIDTH//2 - 180, HEIGHT//2 - 65, WIDTH//2 + 180, HEIGHT//2 + 65, fill="#12121C", outline="#FF3366", width=2)
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 - 25, text="GAME OVER", fill="#FF3366", font=("Consolas", 32, "bold"))
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 + 25, text="Press 'R' to Restart", fill="#FFFFFF", font=("Consolas", 14))

    def restart(self, event=None):
        if not self.is_running:
            self.score = 0
            self.speed = INITIAL_SPEED
            self.player_y = GROUND_Y - self.player_h
            self.velocity_y = 0
            self.is_jumping = False
            self.is_running = True
            self.setup_scene()
            self.game_loop()

if __name__ == "__main__":
    root = tk.Tk()
    game = EndlessRunner(root)
    root.mainloop()
