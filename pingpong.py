import tkinter as tk
import random

WIDTH, HEIGHT = 800, 500
PADDLE_WIDTH, PADDLE_HEIGHT = 15, 100
BALL_SIZE = 20
BALL_SPEED = 6
AI_SPEED = 6
POINTS_PER_SET = 10
TOTAL_SETS = 3  # حداکثر ست‌ها

class PongGame:
    def __init__(self, root):
        self.root = root
        root.title("پینگ پونگ 🏓 (بازی ۳ ست)")

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="black")
        self.canvas.pack()

        # امتیاز فعلی در ست
        self.score_left = 0
        self.score_right = 0

        # ست‌های برده شده
        self.sets_left = 0
        self.sets_right = 0

        # نمایش امتیاز و ست‌ها
        self.score_text = self.canvas.create_text(WIDTH//2, 30,
                                                  text="0 : 0",
                                                  font=("Helvetica", 24),
                                                  fill="white")
        self.sets_text = self.canvas.create_text(WIDTH//2, 60,
                                                 text="ست‌ها → بازیکن: 0 | کامپیوتر: 0",
                                                 font=("Helvetica", 16),
                                                 fill="yellow")

        # راکت بازیکن
        self.paddle_left = self.canvas.create_rectangle(20, HEIGHT//2 - PADDLE_HEIGHT//2,
                                                        20 + PADDLE_WIDTH, HEIGHT//2 + PADDLE_HEIGHT//2,
                                                        fill="white")
        # راکت هوش مصنوعی
        self.paddle_right = self.canvas.create_rectangle(WIDTH - 20 - PADDLE_WIDTH,
                                                         HEIGHT//2 - PADDLE_HEIGHT//2,
                                                         WIDTH - 20,
                                                         HEIGHT//2 + PADDLE_HEIGHT//2,
                                                         fill="white")

        # توپ
        self.ball = self.canvas.create_oval(WIDTH//2 - BALL_SIZE//2, HEIGHT//2 - BALL_SIZE//2,
                                            WIDTH//2 + BALL_SIZE//2, HEIGHT//2 + BALL_SIZE//2,
                                            fill="red")

        # جهت حرکت توپ
        self.ball_dx = random.choice([-BALL_SPEED, BALL_SPEED])
        self.ball_dy = random.choice([-BALL_SPEED, BALL_SPEED])

        # کلیدهای بازیکن
        self.root.bind("<KeyPress-w>", self.move_paddle)
        self.root.bind("<KeyPress-s>", self.move_paddle)

        self.running = True
        self.game_loop()

    def move_paddle(self, event):
        if event.keysym == "w":
            self.canvas.move(self.paddle_left, 0, -20)
        elif event.keysym == "s":
            self.canvas.move(self.paddle_left, 0, 20)

    def ai_move(self):
        """ حرکت راکت راست توسط هوش مصنوعی """
        bx1, by1, bx2, by2 = self.canvas.coords(self.ball)
        ball_center_y = (by1 + by2) / 2

        rx1, ry1, rx2, ry2 = self.canvas.coords(self.paddle_right)
        paddle_center_y = (ry1 + ry2) / 2

        if ball_center_y < paddle_center_y - 10:
            self.canvas.move(self.paddle_right, 0, -AI_SPEED)
        elif ball_center_y > paddle_center_y + 10:
            self.canvas.move(self.paddle_right, 0, AI_SPEED)

    def game_loop(self):
        if not self.running:
            return

        # حرکت توپ
        self.canvas.move(self.ball, self.ball_dx, self.ball_dy)
        bx1, by1, bx2, by2 = self.canvas.coords(self.ball)

        # برخورد با دیوار
        if by1 <= 0 or by2 >= HEIGHT:
            self.ball_dy = -self.ball_dy

        # برخورد با راکت چپ
        px1, py1, px2, py2 = self.canvas.coords(self.paddle_left)
        if bx1 <= px2 and py1 < by2 and py2 > by1:
            self.ball_dx = abs(self.ball_dx)

        # برخورد با راکت راست
        rx1, ry1, rx2, ry2 = self.canvas.coords(self.paddle_right)
        if bx2 >= rx1 and ry1 < by2 and ry2 > by1:
            self.ball_dx = -abs(self.ball_dx)

        # امتیازگیری
        if bx1 <= 0:
            self.score_right += 1
            self.check_set_winner()
            self.reset_ball()
        elif bx2 >= WIDTH:
            self.score_left += 1
            self.check_set_winner()
            self.reset_ball()

        # نمایش امتیاز و ست‌ها
        self.canvas.itemconfig(self.score_text, text=f"{self.score_left} : {self.score_right}")
        self.canvas.itemconfig(self.sets_text, text=f"ست‌ها → بازیکن: {self.sets_left} | کامپیوتر: {self.sets_right}")

        # حرکت هوش مصنوعی
        self.ai_move()

        self.root.after(30, self.game_loop)

    def check_set_winner(self):
        """بررسی برنده شدن ست و پایان بازی"""
        if self.score_left >= POINTS_PER_SET:
            self.sets_left += 1
            self.announce_set("بازیکن یک ست رو برد! 🎉")
            self.reset_scores()
        elif self.score_right >= POINTS_PER_SET:
            self.sets_right += 1
            self.announce_set("کامپیوتر یک ست رو برد! 🤖")
            self.reset_scores()

        # بررسی پایان بازی (کسی که ۲ ست برده باشه)
        if self.sets_left == 2 or self.sets_right == 2:
            winner = "بازیکن" if self.sets_left == 2 else "کامپیوتر"
            self.canvas.create_text(WIDTH//2, HEIGHT//2,
                                    text=f"🏆 {winner} برنده کل مسابقه شد!",
                                    font=("Helvetica", 28), fill="cyan")
            self.running = False

    def announce_set(self, message):
        """نمایش پیغام پایان ست"""
        self.canvas.create_text(WIDTH//2, HEIGHT//2, text=message,
                                font=("Helvetica", 20), fill="yellow")
        self.root.update()
        self.root.after(1500, lambda: self.canvas.delete("msg"))
    
    def reset_scores(self):
        self.score_left = 0
        self.score_right = 0

    def reset_ball(self):
        self.canvas.coords(self.ball,
                           WIDTH//2 - BALL_SIZE//2, HEIGHT//2 - BALL_SIZE//2,
                           WIDTH//2 + BALL_SIZE//2, HEIGHT//2 + BALL_SIZE//2)
        self.ball_dx = random.choice([-BALL_SPEED, BALL_SPEED])
        self.ball_dy = random.choice([-BALL_SPEED, BALL_SPEED])

if __name__ == "__main__":
    root = tk.Tk()
    game = PongGame(root)
    root.mainloop()
