from PIL import Image, ImageDraw
import math
import os

LOBSTER_RED = (255, 107, 107)
LOBSTER_DARK = (204, 85, 85)
LOBSTER_LIGHT = (255, 136, 136)
EYE_WHITE = (255, 255, 255)
EYE_BLACK = (51, 51, 51)

def draw_pixel_rect(draw, x, y, w, h, color):
    draw.rectangle([int(x), int(y), int(x + w - 1), int(y + h - 1)], fill=color)

def draw_lobster_idle(draw, x, y, scale, frame):
    s = scale
    wobble = math.sin(frame * 0.3) * 2
    
    draw_pixel_rect(draw, x + 20 * s, y + 30 * s + wobble, 40 * s, 30 * s, LOBSTER_RED)
    draw_pixel_rect(draw, x + 35 * s, y + 35 * s + wobble, 25 * s, 25 * s, LOBSTER_DARK)
    draw_pixel_rect(draw, x + 22 * s, y + 32 * s + wobble, 15 * s, 10 * s, LOBSTER_LIGHT)
    
    left_claw = math.sin(frame * 0.2) * 3
    right_claw = math.sin(frame * 0.2 + math.pi) * 3
    draw_pixel_rect(draw, x + 5 * s, y + 25 * s + wobble + left_claw, 15 * s, 25 * s, LOBSTER_RED)
    draw_pixel_rect(draw, x + 60 * s, y + 25 * s + wobble + right_claw, 15 * s, 25 * s, LOBSTER_RED)
    
    draw_pixel_rect(draw, x + 25 * s, y + 15 * s + wobble, 10 * s, 10 * s, EYE_WHITE)
    draw_pixel_rect(draw, x + 45 * s, y + 15 * s + wobble, 10 * s, 10 * s, EYE_WHITE)
    draw_pixel_rect(draw, x + 28 * s, y + 18 * s + wobble, 4 * s, 4 * s, EYE_BLACK)
    draw_pixel_rect(draw, x + 48 * s, y + 18 * s + wobble, 4 * s, 4 * s, EYE_BLACK)
    
    for i in range(4):
        leg_wobble = math.sin(frame * 0.4 + i * 0.5) * 2
        draw_pixel_rect(draw, x + 20 + i * 12 * s, y + 55 * s + wobble + leg_wobble, 6 * s, 12 * s, LOBSTER_DARK)

def draw_lobster_working(draw, x, y, scale, frame):
    s = scale
    typing_speed = 8
    key_frame = frame % typing_speed
    left_typing = key_frame < typing_speed / 2
    right_typing = key_frame >= typing_speed / 2
    
    draw_pixel_rect(draw, x + 30 * s, y + 20 * s, 50 * s, 40 * s, LOBSTER_RED)
    draw_pixel_rect(draw, x + 45 * s, y + 25 * s, 35 * s, 35 * s, LOBSTER_DARK)
    
    left_y = y + 50 * s if left_typing else y + 45 * s
    right_y = y + 50 * s if right_typing else y + 45 * s
    draw_pixel_rect(draw, x + 10 * s, left_y, 20 * s, 30 * s, LOBSTER_RED)
    draw_pixel_rect(draw, x + 80 * s, right_y, 20 * s, 30 * s, LOBSTER_RED)
    
    draw_pixel_rect(draw, x + 35 * s, y + 8 * s, 12 * s, 12 * s, EYE_WHITE)
    draw_pixel_rect(draw, x + 58 * s, y + 8 * s, 12 * s, 12 * s, EYE_WHITE)
    draw_pixel_rect(draw, x + 38 * s, y + 12 * s, 6 * s, 6 * s, EYE_BLACK)
    draw_pixel_rect(draw, x + 61 * s, y + 12 * s, 6 * s, 6 * s, EYE_BLACK)
    
    for i in range(4):
        draw_pixel_rect(draw, x + 35 + i * 12 * s, y + 55 * s, 6 * s, 15 * s, LOBSTER_DARK)

def draw_lobster_sofa(draw, x, y, scale, frame):
    s = scale
    relax = math.sin(frame * 0.1) * 3
    
    draw_pixel_rect(draw, x + 40 * s, y + 60 * s + relax, 80 * s, 50 * s, LOBSTER_RED)
    draw_pixel_rect(draw, x + 20 * s, y + 70 * s + relax, 25 * s, 40 * s, LOBSTER_RED)
    draw_pixel_rect(draw, x + 115 * s, y + 70 * s + relax, 25 * s, 40 * s, LOBSTER_RED)
    
    draw_pixel_rect(draw, x + 55 * s, y + 45 * s + relax, 15 * s, 10 * s, EYE_WHITE)
    draw_pixel_rect(draw, x + 90 * s, y + 45 * s + relax, 15 * s, 10 * s, EYE_WHITE)
    draw_pixel_rect(draw, x + 60 * s, y + 48 * s + relax, 5 * s, 4 * s, EYE_BLACK)
    draw_pixel_rect(draw, x + 95 * s, y + 48 * s + relax, 5 * s, 4 * s, EYE_BLACK)

def draw_lobster_bug(draw, x, y, scale, frame):
    s = scale
    shake = math.sin(frame * 0.5) * 5
    
    draw_pixel_rect(draw, x + 25 * s + shake, y + 25 * s, 60 * s, 45 * s, LOBSTER_RED)
    
    left_angle = math.sin(frame * 0.6) * 10
    right_angle = math.sin(frame * 0.6 + math.pi) * 10
    draw_pixel_rect(draw, x + 5 * s + shake, y + 15 * s + left_angle, 20 * s, 35 * s, LOBSTER_RED)
    draw_pixel_rect(draw, x + 85 * s + shake, y + 15 * s + right_angle, 20 * s, 35 * s, LOBSTER_RED)
    
    draw_pixel_rect(draw, x + 30 * s + shake, y + 10 * s, 18 * s, 18 * s, EYE_WHITE)
    draw_pixel_rect(draw, x + 62 * s + shake, y + 10 * s, 18 * s, 18 * s, EYE_WHITE)
    draw_pixel_rect(draw, x + 35 * s + shake, y + 15 * s, 8 * s, 8 * s, EYE_BLACK)
    draw_pixel_rect(draw, x + 67 * s + shake, y + 15 * s, 8 * s, 8 * s, EYE_BLACK)
    
    for i in range(4):
        leg_kick = math.sin(frame * 0.7 + i * 0.8) * 8
        draw_pixel_rect(draw, x + 30 + i * 14 * s + shake, y + 65 * s + leg_kick, 8 * s, 18 * s, LOBSTER_DARK)

def generate_idle_sheet(output_path):
    frame_width, frame_height = 128, 128
    num_frames = 30
    img = Image.new('RGBA', (frame_width * num_frames, frame_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    for frame in range(num_frames):
        draw_lobster_idle(draw, frame * frame_width, 0, 1.5, frame)
    
    img.save(output_path)
    print(f'Generated: {output_path}')

def generate_working_sheet(output_path):
    frame_width, frame_height = 230, 144
    num_frames = 192
    img = Image.new('RGBA', (frame_width * num_frames, frame_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    for frame in range(num_frames):
        draw_lobster_working(draw, frame * frame_width, 0, 1.2, frame)
    
    img.save(output_path)
    print(f'Generated: {output_path}')

def generate_sofa_sheet(output_path):
    frame_width, frame_height = 256, 256
    num_frames = 48
    img = Image.new('RGBA', (frame_width * num_frames, frame_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    for frame in range(num_frames):
        draw_lobster_sofa(draw, frame * frame_width, 0, 1, frame)
    
    img.save(output_path)
    print(f'Generated: {output_path}')

def generate_bug_sheet(output_path):
    frame_width, frame_height = 180, 180
    num_frames = 96
    img = Image.new('RGBA', (frame_width * num_frames, frame_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    for frame in range(num_frames):
        draw_lobster_bug(draw, frame * frame_width, 0, 1, frame)
    
    img.save(output_path)
    print(f'Generated: {output_path}')

output_dir = '/Users/dianchi/Openclaw/lobster-sprites/output'
os.makedirs(output_dir, exist_ok=True)

generate_idle_sheet(os.path.join(output_dir, 'lobster-idle-spritesheet.png'))
generate_working_sheet(os.path.join(output_dir, 'lobster-working-spritesheet.png'))
generate_sofa_sheet(os.path.join(output_dir, 'lobster-sofa-spritesheet.png'))
generate_bug_sheet(os.path.join(output_dir, 'lobster-bug-spritesheet.png'))

print('\nAll lobster sprites generated!')
