import pygame 
import math
import os
import sys

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Spider-Man Pole Dance - 30s Loop")
clock = pygame.time.Clock()

BLACK = (8, 8, 12)
SPIDER_RED = (225, 25, 35)
SPIDER_DARK_RED = (160, 15, 25)
SPIDER_BLUE = (20, 65, 175)
EYE_WHITE = (245, 245, 255)
POLE_SILVER = (190, 200, 255)
POLE_HIGHLIGHT = (245, 250, 255)

SPOTLIGHT_COLORS = [
    (170, 0, 255),
    (0, 120, 255),
    (0, 255, 220),
    (50, 255, 100),
    (255, 20, 100),
]

LOOP_DURATION = 30.0
AUDIO_START_SEC = 119.0
AUDIO_FILE = "song.mp3"

def get_resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

has_audio = False
audio_path = get_resource_path(AUDIO_FILE)
if os.path.exists(audio_path):
    try:
        pygame.mixer.music.load(audio_path)
        has_audio = True
    except pygame.error:
        has_audio = False

def play_audio_segment():
    if has_audio:
        pygame.mixer.music.play(start=AUDIO_START_SEC)


def draw_spotlights(surface, elapsed_time):
    """Draws triangular disco spotlights sweeping from the top"""
    light_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

    sources = [WIDTH * 0.2, WIDTH * 0.5, WIDTH * 0.8]
    for i, src_x in enumerate(sources):
        color_idx = int((elapsed_time * 0.8 + i) % len(SPOTLIGHT_COLORS))
        r, g, b = SPOTLIGHT_COLORS[color_idx]

        swing = math.sin(elapsed_time * 1.5 + i * 2.1) * 220
        beam_width = 160 + math.sin(elapsed_time * 2.0 + i) * 30

        p1 = (src_x, -10)
        p2 = (src_x + swing - beam_width, HEIGHT)
        p3 = (src_x + swing + beam_width, HEIGHT)

        pygame.draw.polygon(light_surf, (r, g, b, 42), [p1, p2, p3])
        p2_in = (src_x + swing - beam_width * 0.45, HEIGHT)
        p3_in = (src_x + swing + beam_width * 0.45, HEIGHT)
        pygame.draw.polygon(light_surf, (r, g, b, 35), [p1, p2_in, p3_in])

    surface.blit(light_surf, (0, 0))


def draw_pole(surface, pole_x):
    """Draws the vertical chrome pole with metallic shading"""
    pole_w = 14
    pygame.draw.rect(surface, (110, 115, 125), (pole_x - pole_w // 2, 0, pole_w, HEIGHT))
    pygame.draw.rect(surface, POLE_SILVER, (pole_x - pole_w // 2 + 2, 0, pole_w - 4, HEIGHT))
    pygame.draw.rect(surface, POLE_HIGHLIGHT, (pole_x - 2, 0, 3, HEIGHT))
    pygame.draw.ellipse(surface, (30, 30, 45), (pole_x - 160, HEIGHT - 55, 320, 40))


def draw_limb(surface, start_pos, end_pos, color, thickness):
    pygame.draw.line(surface, color, start_pos, end_pos, thickness)
    pygame.draw.circle(surface, color, (int(start_pos[0]), int(start_pos[1])), thickness // 2)
    pygame.draw.circle(surface, color, (int(end_pos[0]), int(end_pos[1])), thickness // 2)

def draw_spiderman(surface, pole_x, t):
    if t < 6.0:
        progress = t / 6.0
        hip_y = 470 - progress * 210
        spin_angle = t * 2.2
        leg_spread = 0.3 + 0.2 * math.sin(t * 4)
        body_lean = 35 + math.sin(t * 3) * 10
    elif t < 13.0:
        progress = (t - 6.0) / 7.0
        hip_y = 260 + math.sin(progress * math.pi) * 30
        spin_angle = 13.2 + (t - 6.0) * 5.2
        leg_spread = 0.85 + 0.25 * math.sin(t * 5)
        body_lean = 65
    elif t < 20.0:
        progress = (t - 13.0) / 7.0
        hip_y = 240 - math.sin(progress * math.pi) * 40
        spin_angle = 49.6 + (t - 13.0) * 1.8
        leg_spread = 1.35
        body_lean = 55 + math.cos(t * 2.5) * 15
    elif t < 26.0:
        progress = (t - 20.0) / 6.0
        hip_y = 240 + progress * 230
        spin_angle = 62.2 + (t - 20.0) * 3.8
        leg_spread = 0.6 * (1 - progress) + 0.2
        body_lean = 50 * (1 - progress * 0.4)
    else:
        progress = (t - 26.0) / 4.0
        hip_y = 470
        spin_angle = 85.0 + progress * math.pi * 2
        leg_spread = 0.4 + 0.3 * math.sin(progress * math.pi)
        body_lean = 30

    orbit = math.sin(spin_angle)
    depth = math.cos(spin_angle)

    hip_x = pole_x + orbit * body_lean
    shoulder_x = pole_x + orbit * (body_lean * 0.65)
    shoulder_y = hip_y - 68

    head_x = shoulder_x + orbit * 8
    head_y = shoulder_y - 26

    hand_upper = (pole_x, shoulder_y - 32)
    hand_lower = (pole_x, hip_y - 18)

    elbow_1 = ((shoulder_x + hand_upper[0]) / 2 + orbit * 14, (shoulder_y + hand_upper[1]) / 2)
    elbow_2 = ((shoulder_x + hand_lower[0]) / 2 + orbit * 16, (shoulder_y + hand_lower[1]) / 2 + 8)

    leg1_angle = spin_angle + leg_spread
    leg2_angle = spin_angle - leg_spread * 0.8

    knee_1 = (hip_x + math.sin(leg1_angle) * 42, hip_y + 38 - abs(math.sin(leg_spread)) * 18)
    foot_1 = (knee_1[0] + math.sin(leg1_angle) * 38, knee_1[1] + 42 - abs(math.sin(leg_spread)) * 25)

    knee_2 = (hip_x + math.sin(leg2_angle) * 36, hip_y + 42)
    foot_2 = (pole_x + orbit * 6, knee_2[1] + 38) if t < 6.0 else (knee_2[0] + math.sin(leg2_angle) * 34, knee_2[1] + 44)

    def render_body_parts():
        draw_limb(surface, (shoulder_x, shoulder_y), elbow_1, SPIDER_RED, 11)
        draw_limb(surface, elbow_1, hand_upper, SPIDER_BLUE, 10)
        draw_limb(surface, (shoulder_x, shoulder_y), elbow_2, SPIDER_RED, 11)
        draw_limb(surface, elbow_2, hand_lower, SPIDER_RED, 10)

        draw_limb(surface, (hip_x, hip_y), knee_1, SPIDER_BLUE, 13)
        draw_limb(surface, knee_1, foot_1, SPIDER_RED, 11)
        draw_limb(surface, (hip_x, hip_y), knee_2, SPIDER_BLUE, 13)
        draw_limb(surface, knee_2, foot_2, SPIDER_RED, 11)

        pygame.draw.line(surface, SPIDER_BLUE, (shoulder_x, shoulder_y), (hip_x, hip_y), 22)
        pygame.draw.line(surface, SPIDER_RED, (shoulder_x, shoulder_y), (hip_x, hip_y), 13)

        pygame.draw.circle(surface, SPIDER_RED, (int(head_x), int(head_y)), 17)
        pygame.draw.circle(surface, SPIDER_DARK_RED, (int(head_x), int(head_y)), 17, 2)

        if depth > -0.35:
            eye_offset_x = orbit * 6
            left_eye = [
                (head_x + eye_offset_x - 8, head_y - 3),
                (head_x + eye_offset_x - 2, head_y - 1),
                (head_x + eye_offset_x - 5, head_y + 4),
            ]
            right_eye = [
                (head_x + eye_offset_x + 8, head_y - 3),
                (head_x + eye_offset_x + 2, head_y - 1),
                (head_x + eye_offset_x + 5, head_y + 4),
            ]
            pygame.draw.polygon(surface, EYE_WHITE, left_eye)
            pygame.draw.polygon(surface, EYE_WHITE, right_eye)

    if depth < 0:
        render_body_parts()
        draw_pole(surface, pole_x)
    else:
        draw_pole(surface, pole_x)
        render_body_parts()


# Main Loop
play_audio_segment()
start_ticks = pygame.time.get_ticks()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    now = pygame.time.get_ticks()
    elapsed = (now - start_ticks) / 1000.0

    if elapsed >= LOOP_DURATION:
        start_ticks = now
        elapsed = 0.0
        play_audio_segment()

    screen.fill(BLACK)
    draw_spotlights(screen, elapsed)
    draw_spiderman(screen, WIDTH // 2, elapsed)

    pygame.display.flip()
    clock.tick(60)

pygame.mixer.music.stop()
pygame.quit()