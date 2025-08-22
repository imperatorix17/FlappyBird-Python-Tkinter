from tkinter import *
import random
import os

# === Initial Configurations ===
FRAMERATE = 20
SCORE = -1
BEST_SCORE = 0
BIRD_Y = 200
PIPE_X = 550
PIPE_HOLE = 0
NOW_PAUSE = False

# === Saving Best Score ===
if os.path.isfile("best_score.dat"):
    with open('best_score.dat') as scoreFile:
        BEST_SCORE = int(scoreFile.read())
else:
    with open('best_score.dat', 'w') as scoreFile:
        scoreFile.write(str(BEST_SCORE))

# === Principal Window ===
main = Tk()
main.resizable(width=False, height=False)
main.title("Flappy Bird")
main.geometry('550x700')

def center(toplevel):
    toplevel.update_idletasks()
    w = toplevel.winfo_screenwidth()
    h = toplevel.winfo_screenheight()
    size = tuple(int(_) for _ in toplevel.geometry().split('+')[0].split('x'))
    x = w / 2 - size[0] / 2  # larghezza divisa per 2
    y = h / 2 - size[1] / 2 - 35  # altezza divisa per 2
    toplevel.geometry("%dx%d+%d+%d" % (size + (x, y)))

center(main)

# === Canvas and Graphics ===
w = Canvas(main, width=550, height=700, background="#4EC0CA", bd=0, highlightthickness=0)
w.pack()

floor = w.create_rectangle(0, 650, 550, 700, fill="#DEB887", outline="#B8860B")
birdImg = PhotoImage(file="Assets/bird.gif")
bird = w.create_image(100, BIRD_Y, image=birdImg)
score_w = w.create_text(275, 45, text="0", font='Impact 60', fill='#ffffff', anchor='center')

# === Clouds ===
cloudImg = PhotoImage(file="Assets/cloud.png")
clouds = []
num_clouds = 5

positions_x = []
last_x = 10
for _ in range(num_clouds):
    next_x = last_x + random.randint(80, 150)
    if next_x > 550:
        next_x = random.randint(0, 100)
    positions_x.append(next_x)
    last_x = next_x

for x in positions_x:
    y = random.randint(20, 500)
    cloud = w.create_image(x, y, image=cloudImg)
    clouds.append(cloud)
    w.tag_lower(cloud)

def moveClouds():
    for cloud in clouds:
        x, y = w.coords(cloud)
        x -= 10
        if x < -50:
            x = 600
            y = random.randint(20, 500)
        w.coords(cloud, x, y)
    main.after(100, moveClouds)

moveClouds()

# === Bird Physics ===
bird_velocity = 0
gravity = 1
jump_strength = -12

def birdPhysics():
    global BIRD_Y, bird_velocity, NOW_PAUSE
    if NOW_PAUSE: return
    bird_velocity += gravity
    BIRD_Y += bird_velocity
    if BIRD_Y < 0: 
        BIRD_Y, bird_velocity = 0, 0
    if BIRD_Y > 700: 
        BIRD_Y, bird_velocity = 700, 0
    w.coords(bird, 100, BIRD_Y)
    main.after(FRAMERATE, birdPhysics)

def birdUp(event=None):
    global bird_velocity
    if not NOW_PAUSE:
        bird_velocity = jump_strength
    else:
        restartGame()

# === Pipes ===
pipeUp_ids = []
pipeDown_ids = []

def generatePipeHole():
    global PIPE_HOLE, SCORE, FRAMERATE
    SCORE += 1
    w.itemconfig(score_w, text=str(SCORE))
    PIPE_HOLE = random.randint(50, 450)
    if (SCORE + 1) % 7 == 0 and SCORE != 0:
        FRAMERATE = max(FRAMERATE - 1, 5)

generatePipeHole()

def drawPipe(x, hole_y):
    global pipeUp_ids, pipeDown_ids
    colors = ['#4A7C17', '#5FAF22', '#74BF2E']
    outlines = ['#2E560F', '#3B6E13', '#4F7F1D']
    for item in pipeUp_ids + pipeDown_ids:
        w.delete(item)
    pipeUp_ids.clear()
    pipeDown_ids.clear()
    for i in range(3):
        rect = w.create_rectangle(x + i * 5, 0, x + 100 - i * 5, hole_y,
                                  fill=colors[i], outline=outlines[i])
        pipeUp_ids.append(rect)
    for i in range(3):
        rect = w.create_rectangle(x + i * 5, hole_y + 200, x + 100 - i * 5, 700,
                                  fill=colors[i], outline=outlines[i])
        pipeDown_ids.append(rect)

def pipesMotion():
    global PIPE_X
    if NOW_PAUSE: return
    PIPE_X -= 5
    drawPipe(PIPE_X, PIPE_HOLE)
    if PIPE_X < -100:
        PIPE_X = 550
        generatePipeHole()
    main.after(FRAMERATE, pipesMotion)

# === EndGame Screen ===
endRectangle = endBest = endScore = retryText = None

def engGameScreen():
    global endRectangle, endScore, endBest, retryText
    endRectangle = w.create_rectangle(0, 0, 550, 700, fill='#2C3E50', stipple='gray50')
    w.tag_raise(endRectangle)
    endScore = w.create_text(275, 220, text="Your score: " + str(SCORE),
                             font=('Impact', 48, 'bold'), fill='#ECF0F1', anchor='center')
    endBest = w.create_text(275, 300, text="Best score: " + str(BEST_SCORE),
                             font=('Impact', 36), fill='#F39C12', anchor='center')
    retryText = w.create_text(275, 400, text="Press SPACE to try again!",
                              font=('Arial', 24, 'italic'), fill='#ECF0F1', anchor='center')
    for item in pipeUp_ids + pipeDown_ids:
        w.tag_lower(item, endRectangle)

# === Collisions ===
def detectCollision():
    global NOW_PAUSE, BEST_SCORE
    if (PIPE_X < 150 and PIPE_X + 100 >= 55) and (BIRD_Y < PIPE_HOLE + 45 or BIRD_Y > PIPE_HOLE + 175):
        NOW_PAUSE = True
    if BIRD_Y >= 650:
        NOW_PAUSE = True
    if NOW_PAUSE:
        if SCORE > BEST_SCORE:
            BEST_SCORE = SCORE
            with open('best_score.dat', 'w') as scoreFile:
                scoreFile.write(str(BEST_SCORE))
        engGameScreen()
    else:
        main.after(FRAMERATE, detectCollision)

# === Restart ===
def restartGame():
    global PIPE_X, BIRD_Y, SCORE, NOW_PAUSE, FRAMERATE, bird_velocity
    global retryText, endScore, endRectangle, endBest
    BIRD_Y, bird_velocity, PIPE_X = 200, 0, 550
    SCORE, FRAMERATE, NOW_PAUSE = -1, 20, False
    for item in [retryText, endScore, endRectangle, endBest]:
        if item is not None: w.delete(item)
    retryText = endScore = endRectangle = endBest = None
    generatePipeHole()
    main.after(FRAMERATE, birdPhysics)
    main.after(FRAMERATE, pipesMotion)
    main.after(FRAMERATE, detectCollision)

# === Game Loop ===
main.after(FRAMERATE, birdPhysics)
main.after(FRAMERATE, pipesMotion)
main.after(FRAMERATE, detectCollision)
main.bind("<space>", birdUp)
main.mainloop()
