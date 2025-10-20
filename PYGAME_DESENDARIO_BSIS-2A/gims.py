import pygame
import random
import os
import json
import glob
from datetime import datetime

pygame.init()
SCREEN = WIDTH, HEIGHT = 800, 600

# For fullscreen on 1920x1080
info = pygame.display.Info()
screen_width = info.current_w
screen_height = info.current_h

# Create a window that can be scaled to fullscreen
win = pygame.display.set_mode(SCREEN, pygame.RESIZABLE)
pygame.display.set_caption("Hangman_top.png")

# Set window icon using hangman_top.png if available (assets/ or root)
try:
    _icon_path = None
    for p in ("assets/hangman_top.png", "hangman_top.png"):
        if os.path.exists(p):
            _icon_path = p
            break
    if _icon_path:
        _icon_img = pygame.image.load(_icon_path).convert_alpha()
        _icon_img = pygame.transform.smoothscale(_icon_img, (64, 64))
        pygame.display.set_icon(_icon_img)
except Exception as _:
    pass

clock = pygame.time.Clock()
FPS = 60

# COLORS **********************************************************************
WHITE = (255, 255, 255)
BLUE = (30, 144, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
GRAY = (168, 169, 169)
BLACK = (0, 0, 0)
LIGHT_BLUE = (173, 216, 230)
DARK_BLUE = (0, 0, 139)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
DARK_RED = (139, 0, 0)
BACKGROUND_COLOR = (20, 20, 40)
PANEL_COLOR = (40, 40, 70)
ACCENT_COLOR = (65, 105, 225)
EASY_COLOR = (0, 200, 0)
MEDIUM_COLOR = (255, 165, 0)
HARD_COLOR = (255, 0, 0)

# FONTS *************************************************************************
try:
    title_font = pygame.font.SysFont("arial", 48, bold=True)
    heading_font = pygame.font.SysFont("arial", 32, bold=True)
    alpha = pygame.font.SysFont("arial", 28)
    button_font = pygame.font.SysFont("arial", 24)
    small_font = pygame.font.SysFont("arial", 20)
    hint_font = pygame.font.SysFont("arial", 18)
    hindi = pygame.font.SysFont("arial", 22)
except:
    title_font = pygame.font.Font(None, 48)
    heading_font = pygame.font.Font(None, 32)
    alpha = pygame.font.Font(None, 28)
    button_font = pygame.font.Font(None, 24)
    small_font = pygame.font.Font(None, 20)
    hint_font = pygame.font.Font(None, 18)
    hindi = pygame.font.Font(None, 22)

# Try to use a Unicode font for Hindi (Devanagari) text to avoid tofu boxes
try:
    unicode_font_candidates = [
        os.path.join("fonts", "Akshar Unicode.ttf"),
        os.path.join("fonts", "NotoSansDevanagari-Regular.ttf"),
        "Akshar Unicode.ttf",
        "NotoSansDevanagari-Regular.ttf",
    ]
    for _font_path in unicode_font_candidates:
        if os.path.exists(_font_path):
            hindi = pygame.font.Font(_font_path, 22)
            break
except Exception:
    pass

# IMAGES ***********************************************************************
def load_hangman_images():
    """Load hangman images from assets folder if available, else fallback drawings.

    Supports common filename patterns:
    - assets/hangman_0.png ... hangman_6.png
    - assets/hangman0.png ... hangman6.png
    - any assets/hangman*.png with numeric ordering
    """
    try:
        loaded = []

        # Preferred explicit sequence patterns
        patterns = [
            [f"assets/hangman_{i}.png" for i in range(7)],
            [f"assets/hangman{i}.png" for i in range(7)],
        ]

        def _load_and_scale(path):
            img = pygame.image.load(path).convert_alpha()
            # Scale relative to window size while preserving expected layout slot
            target_w, target_h = 200, 250
            return pygame.transform.smoothscale(img, (target_w, target_h))

        # Try explicit sequences
        for seq in patterns:
            if all(os.path.exists(p) for p in seq):
                return [_load_and_scale(p) for p in seq]

        # Fallback: glob any hangman*.png and sort by number within filename
        candidates = glob.glob(os.path.join("assets", "hangman*.png"))
        if candidates:
            def _extract_index(path):
                base = os.path.basename(path).split('.')[0]
                digits = ''.join(ch for ch in base if ch.isdigit())
                try:
                    return int(digits)
                except:
                    return 9999
            candidates.sort(key=_extract_index)
            # Use up to first 7 stages
            for path in candidates[:7]:
                loaded.append(_load_and_scale(path))
            if len(loaded) == 7:
                return loaded
            if len(loaded) > 0:
                # If fewer than 7 provided, pad by repeating last to reach 7
                while len(loaded) < 7:
                    loaded.append(loaded[-1])
                return loaded

        # If no images found, create programmatic fallback
        return create_fallback_images()
    except Exception as e:
        print(f"Error loading images: {e}")
        return create_fallback_images()

def create_fallback_images():
    """Create fallback hangman images if assets are not available"""
    surfaces = []
    for i in range(7):
        surf = pygame.Surface((200, 250), pygame.SRCALPHA)
        
        # Draw gallows (always visible)
        pygame.draw.line(surf, WHITE, (50, 220), (150, 220), 5)  # Base
        pygame.draw.line(surf, WHITE, (100, 50), (100, 220), 5)   # Pole
        pygame.draw.line(surf, WHITE, (100, 50), (150, 50), 5)    # Beam
        pygame.draw.line(surf, WHITE, (150, 50), (150, 70), 5)    # Rope
        
        # Draw hangman parts based on stage
        if i >= 1:  # Head
            pygame.draw.circle(surf, RED, (150, 85), 15, 3)
        if i >= 2:  # Body
            pygame.draw.line(surf, RED, (150, 100), (150, 150), 3)
        if i >= 3:  # Left arm
            pygame.draw.line(surf, RED, (150, 110), (130, 130), 3)
        if i >= 4:  # Right arm
            pygame.draw.line(surf, RED, (150, 110), (170, 130), 3)
        if i >= 5:  # Left leg
            pygame.draw.line(surf, RED, (150, 150), (130, 180), 3)
        if i >= 6:  # Right leg
            pygame.draw.line(surf, RED, (150, 150), (170, 180), 3)
            
        surfaces.append(surf)
    return surfaces

# Load hangman images
img_list = load_hangman_images()

# Load the hangman_top.png for the opening display
def load_title_image():
    """Load the title image for the opening display"""
    try:
        # Support both assets/ and project root locations
        candidate_paths = [
            "assets/hangman_top.png",
            "hangman_top.png",
        ]
        for path in candidate_paths:
            if os.path.exists(path):
                title_img = pygame.image.load(path).convert_alpha()
                # Scale to fit the screen initially (will be further scaled when drawn)
                title_img = pygame.transform.scale(title_img, (min(WIDTH-100, 600), min(HEIGHT-200, 400)))
                return title_img

        # Fallback: create simple vector title if image not found
        surf = pygame.Surface((WIDTH-200, 150), pygame.SRCALPHA)
        pygame.draw.rect(surf, BLUE, (0, 0, WIDTH-200, 150), 5, border_radius=15)
        logo_text = title_font.render("HANGMAN", True, WHITE)
        surf.blit(logo_text, (surf.get_width()//2 - logo_text.get_width()//2,
                             surf.get_height()//2 - logo_text.get_height()//2))
        return surf
    except Exception as e:
        print(f"Error loading title image: {e}")
        # Create a simple fallback
        surf = pygame.Surface((WIDTH-200, 150), pygame.SRCALPHA)
        pygame.draw.rect(surf, BLUE, (0, 0, WIDTH-200, 150), 5, border_radius=15)
        logo_text = title_font.render("HANGMAN", True, WHITE)
        surf.blit(logo_text, (surf.get_width()//2 - logo_text.get_width()//2,
                             surf.get_height()//2 - logo_text.get_height()//2))
        return surf

# SOUNDS ***********************************************************************
class SilentSound:
    def play(self): pass

try:
    win_fx = pygame.mixer.Sound("Sounds/win.wav")
    lose_fx = pygame.mixer.Sound("Sounds/lose.wav")
    click_fx = pygame.mixer.Sound("Sounds/click.wav")
    tick_fx = pygame.mixer.Sound("Sounds/tick.wav")
    time_up_fx = pygame.mixer.Sound("Sounds/time_up.wav")
    pause_fx = pygame.mixer.Sound("Sounds/pause.wav")
    hint_fx = pygame.mixer.Sound("Sounds/hint.wav")
except:
    win_fx = SilentSound()
    lose_fx = SilentSound()
    click_fx = SilentSound()
    tick_fx = SilentSound()
    time_up_fx = SilentSound()
    pause_fx = SilentSound()
    hint_fx = SilentSound()

# DIFFICULTY LEVELS ************************************************************
DIFFICULTIES = {
    "EASY": {
        "time": 180,  # 3 minutes
        "lives": 8,
        "hints": 5,
        "hint_cost": 3,
        "words": ["Greedy", "Tough", "Cost", "Know", "Goal", "Need", "Honest", "Praise"]
    },
    "MEDIUM": {
        "time": 120,  # 2 minutes
        "lives": 6,
        "hints": 3,
        "hint_cost": 5,
        "words": ["Revenge", "Spoil", "Tolerate", "Irritate", "Neighbour", "Exception", "Imitate", "Intention"]
    },
    "HARD": {
        "time": 90,   # 1.5 minutes
        "lives": 4,
        "hints": 2,
        "hint_cost": 8,
        "words": ["Violence", "Illusion", "Willpower", "Flexible", "Exception", "Revenge", "Tolerate", "Imitate"]
    }
}

# DATA **************************************************************************
word_dict = {
    "Greedy": {"hindi": "लालची", "hint": "Someone who always wants more"},
    "Revenge": {"hindi": "बदला", "hint": "Getting back at someone"}, 
    "Tough": {"hindi": "कठिन", "hint": "Strong or difficult"},
    "Cost": {"hindi": "कीमत", "hint": "Price or expense"},
    "Spoil": {"hindi": "खराब कर देना", "hint": "To ruin or damage"},
    "Know": {"hindi": "जानना", "hint": "To have information"},
    "Goal": {"hindi": "लक्ष्य", "hint": "Objective or target"},
    "Praise": {"hindi": "तारीफ करना", "hint": "To express admiration"},
    "Need": {"hindi": "जरूरत", "hint": "Something required"},
    "Tolerate": {"hindi": "बर्दाश्त करना", "hint": "To put up with"},
    "Irritate": {"hindi": "चिढाना", "hint": "To annoy or bother"},
    "Honest": {"hindi": "ईमानदार", "hint": "Truthful person"},
    "Neighbour": {"hindi": "पड़ोसी", "hint": "Person living nearby"},
    "Exception": {"hindi": "अपवाद", "hint": "Something that doesn't follow the rule"},
    "Imitate": {"hindi": "नकल करना", "hint": "To copy someone"},
    "Violence": {"hindi": "हिंसा", "hint": "Physical force causing harm"},
    "Intention": {"hindi": "इरादा", "hint": "Plan or purpose"},
    "Illusion": {"hindi": "भ्रम", "hint": "False perception"},
    "Willpower": {"hindi": "इच्छाशक्ति", "hint": "Mental strength to achieve goals"},
    "Flexible": {"hindi": "लचीला", "hint": "Able to bend easily"}
}

word_list = []

def getWord(difficulty):
    if difficulty in DIFFICULTIES:
        available_words = DIFFICULTIES[difficulty]["words"]
        word = random.choice(available_words)
    else:
        word = random.choice(list(word_dict.keys()))
        
    if word in word_list:
        return getWord(difficulty)
    else:
        meaning = word_dict[word]["hindi"]
        hint = word_dict[word]["hint"]
        return word.upper(), meaning, hint

# HINT SYSTEM ******************************************************************
class HintSystem:
    def __init__(self, difficulty="MEDIUM"):
        self.difficulty = difficulty
        self.hints_available = DIFFICULTIES[difficulty]["hints"]
        self.hint_cost = DIFFICULTIES[difficulty]["hint_cost"]
        self.current_hint = ""
        
    def update_difficulty(self, difficulty):
        self.difficulty = difficulty
        self.hints_available = DIFFICULTIES[difficulty]["hints"]
        self.hint_cost = DIFFICULTIES[difficulty]["hint_cost"]
        
    def get_letter_hint(self, word, guessed):
        unrevealed_indices = [i for i, letter in enumerate(guessed) if letter == '']
        if unrevealed_indices:
            index = random.choice(unrevealed_indices)
            return index, word[index]
        return None, None
    
    def get_vowel_hint(self, word, guessed):
        vowels = 'AEIOU'
        vowel_indices = [i for i, letter in enumerate(word) if letter in vowels and guessed[i] == '']
        if vowel_indices:
            index = random.choice(vowel_indices)
            return index, word[index]
        return None, None
    
    def use_hint(self, timer):
        if self.hints_available > 0 and timer.get_time_left() > self.hint_cost:
            self.hints_available -= 1
            if timer.start_time is not None:
                timer.start_time -= self.hint_cost * 1000
            hint_fx.play()
            return True
        return False

# LEADERBOARD ******************************************************************
leaderboard_file = "leaderboard.json"

def load_leaderboard():
    try:
        with open(leaderboard_file, 'r') as f:
            return json.load(f)
    except:
        return []

def save_leaderboard(leaderboard):
    with open(leaderboard_file, 'w') as f:
        json.dump(leaderboard, f)

def add_score(name, score, difficulty):
    leaderboard = load_leaderboard()
    leaderboard.append({
        "name": name,
        "score": score,
        "difficulty": difficulty,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M")
    })
    leaderboard.sort(key=lambda x: x["score"], reverse=True)
    leaderboard = leaderboard[:10]
    save_leaderboard(leaderboard)
    return leaderboard

# TIMER CLASS ******************************************************************
class Timer:
    def __init__(self, duration=120):
        self.duration = duration
        self.start_time = None
        self.paused = False
        self.time_left = duration
        self.last_tick_time = None
        
    def start(self):
        self.start_time = pygame.time.get_ticks()
        self.last_tick_time = self.start_time
        self.paused = False
        
    def pause(self):
        if not self.paused and self.start_time is not None:
            self.time_left = self.get_time_left()
            self.paused = True
            
    def resume(self):
        if self.paused:
            self.start_time = pygame.time.get_ticks() - (self.duration - self.time_left) * 1000
            self.paused = False
            
    def get_time_left(self):
        if self.paused:
            return self.time_left
        elif self.start_time is None:
            return self.duration
        else:
            elapsed = (pygame.time.get_ticks() - self.start_time) // 1000
            time_left = max(0, self.duration - elapsed)
            
            if 10 < time_left <= 30 and time_left != self.last_tick_time:
                if time_left % 5 == 0:
                    tick_fx.play()
            elif time_left <= 10 and time_left != self.last_tick_time:
                tick_fx.play()
                
            self.last_tick_time = time_left
            return time_left
            
    def is_finished(self): return self.get_time_left() == 0
        
    def format_time(self):
        time_left = self.get_time_left()
        return f"{time_left // 60:02d}:{time_left % 60:02d}"
        
    def get_progress(self): return self.get_time_left() / self.duration
        
    def reset(self):
        self.start_time = None
        self.paused = False
        self.time_left = self.duration
        self.last_tick_time = None

    def set_duration(self, duration):
        self.duration = duration
        self.time_left = duration

# ANIMATION CLASSES ************************************************************
class FadeScreen:
    def __init__(self, w, h, color):
        self.surface = pygame.Surface((w, h))
        self.surface.fill(color)
        self.alpha = 255
        self.surface.set_alpha(self.alpha)
        
    def update(self):
        self.alpha -= 0.8
        self.surface.set_alpha(self.alpha)
        
    def draw(self, x, y):
        win.blit(self.surface, (x,y))

class AnimatedTitle:
    def __init__(self, image):
        self.image = image
        self.alpha = 0
        self.scale = 0.5
        self.growing = True
        self.pulsing = False
        self.pulse_direction = 1
        self.pulse_speed = 0.01
        
    def update(self):
        if self.growing:
            self.scale += 0.02
            self.alpha += 5
            if self.scale >= 1.0:
                self.scale = 1.0
                self.alpha = 255
                self.growing = False
                self.pulsing = True
        elif self.pulsing:
            self.scale += self.pulse_direction * self.pulse_speed
            if self.scale >= 1.05:
                self.scale = 1.05
                self.pulse_direction = -1
            elif self.scale <= 0.95:
                self.scale = 0.95
                self.pulse_direction = 1
                
    def draw(self, x, y):
        scaled_img = pygame.transform.scale(self.image, 
                                          (int(self.image.get_width() * self.scale), 
                                           int(self.image.get_height() * self.scale)))
        scaled_img.set_alpha(self.alpha)
        win.blit(scaled_img, (x - scaled_img.get_width()//2, y - scaled_img.get_height()//2))

class FloatingText:
    def __init__(self, text, x, y, color=WHITE, font=alpha):
        self.text = text
        self.x = x
        self.y = y
        self.color = color
        self.font = font
        self.alpha = 255
        self.velocity = -1
        self.lifetime = 60  # frames
        
    def update(self):
        self.y += self.velocity
        self.alpha -= 4
        self.lifetime -= 1
        return self.lifetime > 0
        
    def draw(self, surface):
        text_surf = self.font.render(self.text, True, self.color)
        text_surf.set_alpha(self.alpha)
        surface.blit(text_surf, (self.x - text_surf.get_width()//2, self.y))

class Button:
    def __init__(self, x, y, width, height, text, color=BLUE, hover_color=LIGHT_BLUE, text_color=WHITE, border_radius=10):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.border_radius = border_radius
        self.is_hovered = False
        self.scale = 1.0
        self.target_scale = 1.0
        
    def draw(self, surface):
        # Smooth scaling animation
        if abs(self.scale - self.target_scale) > 0.01:
            self.scale += (self.target_scale - self.scale) * 0.2
        else:
            self.scale = self.target_scale
            
        # Create a scaled version of the button
        scaled_rect = pygame.Rect(
            self.rect.x - (self.rect.width * (self.scale - 1)) / 2,
            self.rect.y - (self.rect.height * (self.scale - 1)) / 2,
            self.rect.width * self.scale,
            self.rect.height * self.scale
        )
        
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(surface, color, scaled_rect, border_radius=self.border_radius)
        pygame.draw.rect(surface, WHITE, scaled_rect, 2, border_radius=self.border_radius)
        
        text_surf = button_font.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=scaled_rect.center)
        surface.blit(text_surf, text_rect)
        
    def check_hover(self, pos):
        was_hovered = self.is_hovered
        self.is_hovered = self.rect.collidepoint(pos)
        
        # Animate on hover
        if self.is_hovered and not was_hovered:
            self.target_scale = 1.05
        elif not self.is_hovered and was_hovered:
            self.target_scale = 1.0
            
        return self.is_hovered
        
    def is_clicked(self, pos, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(pos):
                self.target_scale = 0.95
                return True
        return False

class LetterButton(Button):
    def __init__(self, x, y, text):
        super().__init__(x, y, 40, 40, text)
        self.clicked = False
        self.reveal_animation = 0
        
    def draw(self, surface):
        if self.clicked:
            color = GREEN if self.text in word else RED
            # Add a pulsing effect for clicked buttons
            pulse = 1.0 + 0.1 * abs(pygame.time.get_ticks() % 1000 - 500) / 500
            self.target_scale = pulse
        else:
            color = self.hover_color if self.is_hovered else self.color
            self.target_scale = 1.05 if self.is_hovered else 1.0
            
        # Apply scaling
        if abs(self.scale - self.target_scale) > 0.01:
            self.scale += (self.target_scale - self.scale) * 0.2
        else:
            self.scale = self.target_scale
            
        # Create a scaled version of the button
        scaled_rect = pygame.Rect(
            self.rect.x - (self.rect.width * (self.scale - 1)) / 2,
            self.rect.y - (self.rect.height * (self.scale - 1)) / 2,
            self.rect.width * self.scale,
            self.rect.height * self.scale
        )
            
        pygame.draw.rect(surface, color, scaled_rect, border_radius=self.border_radius)
        pygame.draw.rect(surface, WHITE, scaled_rect, 2, border_radius=self.border_radius)
        
        text_surf = alpha.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=scaled_rect.center)
        surface.blit(text_surf, text_rect)
        
    def reset(self):
        self.clicked = False
        self.target_scale = 1.0

class InputBox:
    def __init__(self, x, y, w, h, text=''):
        self.rect = pygame.Rect(x, y, w, h)
        self.color = BLUE
        self.text = text
        self.txt_surface = alpha.render(text, True, WHITE)
        self.active = False
        self.cursor_visible = True
        self.cursor_timer = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.active = not self.active
            else:
                self.active = False
            self.color = LIGHT_BLUE if self.active else BLUE
        if event.type == pygame.KEYDOWN:
            if self.active:
                if event.key == pygame.K_RETURN:
                    return self.text
                elif event.key == pygame.K_BACKSPACE:
                    self.text = self.text[:-1]
                else:
                    if len(self.text) < 15:  # Limit name length
                        self.text += event.unicode
                self.txt_surface = alpha.render(self.text, True, WHITE)
        return None

    def update(self):
        self.cursor_timer += 1
        if self.cursor_timer >= 30:  # Blink cursor every 30 frames
            self.cursor_visible = not self.cursor_visible
            self.cursor_timer = 0
            
        width = max(200, self.txt_surface.get_width()+10)
        self.rect.w = width

    def draw(self, screen):
        # Draw the input box
        pygame.draw.rect(screen, self.color, self.rect, 2, border_radius=10)
        screen.blit(self.txt_surface, (self.rect.x+5, self.rect.y+5))
        
        # Draw blinking cursor if active
        if self.active and self.cursor_visible:
            cursor_x = self.rect.x + 5 + self.txt_surface.get_width()
            pygame.draw.line(screen, WHITE, (cursor_x, self.rect.y+5), 
                            (cursor_x, self.rect.y+self.rect.height-5), 2)

# Create buttons
letter_buttons = []
for i in range(26):
    text = f"{chr(65+i)}"
    x = 150 + (i % 9) * 50
    y = 400 + (i // 9) * 50
    letter_buttons.append(LetterButton(x, y, text))

# Create control buttons
menu_button = Button(20, 20, 100, 40, "Menu")
pause_button = Button(WIDTH - 130, 20, 100, 40, "Pause")
restart_button = Button(WIDTH//2 - 100, 450, 200, 50, "RESTART")
quit_button = Button(WIDTH//2 - 100, 520, 200, 50, "QUIT")
leaderboard_button = Button(WIDTH//2 - 100, 380, 200, 50, "LEADERBOARD")
back_button = Button(20, 20, 100, 40, "Back")
submit_button = Button(WIDTH//2 - 100, 350, 200, 50, "SUBMIT")
resume_button = Button(WIDTH//2 - 100, 320, 200, 50, "RESUME")
hint_button = Button(WIDTH - 130, 70, 100, 40, "Hint")

# Difficulty buttons (extra vertical spacing between levels)
easy_button = Button(WIDTH//2 - 100, HEIGHT//2 - 70, 200, 50, "EASY", EASY_COLOR)
medium_button = Button(WIDTH//2 - 100, HEIGHT//2 + 20, 200, 50, "MEDIUM", MEDIUM_COLOR)
hard_button = Button(WIDTH//2 - 100, HEIGHT//2 + 110, 200, 50, "HARD", HARD_COLOR)
# Additional button to return to difficulty selection on game over/menu
difficulty_menu_button = Button(WIDTH//2 - 100, 440, 200, 50, "DIFFICULTY")

# Home screen buttons (positions updated dynamically each frame)
home_start_button = Button(0, 0, 200, 50, "START")
home_leaderboard_button = Button(0, 0, 200, 50, "LEADERBOARD")
home_exit_button = Button(0, 0, 200, 50, "EXIT", DARK_RED)

# GAME ************************************************************************
current_difficulty = "MEDIUM"
lives = DIFFICULTIES[current_difficulty]["lives"]
score = 0
gameover = False
homepage = True
select_difficulty = False
show_leaderboard = False
show_menu = False
input_name = False
player_name = ""
game_paused = False
show_hint_menu = False
hint_system = HintSystem(current_difficulty)
# Always use a 180-second timer regardless of difficulty
timer = Timer(180)

fadeScreen = FadeScreen(WIDTH, HEIGHT, GRAY)
title_image = load_title_image()
animated_title = AnimatedTitle(title_image)
floating_texts = []

word, meaning, word_hint = getWord(current_difficulty)
word_list.append(word)
guessed = ['' for i in range(len(word))]

score_img = alpha.render(f"Score: {score}", True, WHITE)
lives_img = alpha.render(f"Lives: {lives}", True, WHITE)
hints_img = small_font.render(f"Hints: {hint_system.hints_available}", True, YELLOW)
difficulty_img = small_font.render(f"Difficulty: {current_difficulty}", True, 
                                  EASY_COLOR if current_difficulty == "EASY" else 
                                  MEDIUM_COLOR if current_difficulty == "MEDIUM" else HARD_COLOR)

name_input = InputBox(WIDTH//2 - 100, 250, 200, 50)

running = True
while running:
    pos = pygame.mouse.get_pos()
    win.fill(BACKGROUND_COLOR)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if show_leaderboard or show_menu or input_name or game_paused or show_hint_menu or select_difficulty:
                    show_leaderboard = False
                    show_menu = False
                    input_name = False
                    game_paused = False
                    show_hint_menu = False
                    select_difficulty = False
                    if not gameover:
                        timer.resume()
                else:
                    running = False
            # Toggle pause with spacebar
            elif event.key == pygame.K_SPACE and not homepage and not gameover and not show_menu and not show_leaderboard and not show_hint_menu and not select_difficulty:
                game_paused = not game_paused
                if game_paused:
                    timer.pause()
                    pause_fx.play()
                else:
                    timer.resume()
            # Use hint with H key
            elif event.key == pygame.K_h and not homepage and not gameover and not show_menu and not show_leaderboard and not game_paused and not select_difficulty:
                show_hint_menu = True
                timer.pause()
                    
        if event.type == pygame.VIDEORESIZE:
            WIDTH, HEIGHT = event.size
            win = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
                
        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()
            # Handle homepage menu actions with real clicks
            if homepage:
                if home_start_button.is_clicked(pos, event):
                    click_fx.play()
                    homepage = False
                    select_difficulty = True
                if home_leaderboard_button.is_clicked(pos, event):
                    click_fx.play()
                    homepage = False
                    show_leaderboard = True
                if home_exit_button.is_clicked(pos, event):
                    click_fx.play()
                    running = False
            
            # Handle difficulty selection
            if select_difficulty:
                if easy_button.is_clicked(pos, event):
                    click_fx.play()
                    current_difficulty = "EASY"
                    select_difficulty = False
                    homepage = False
                    initialize_game()
                    
                if medium_button.is_clicked(pos, event):
                    click_fx.play()
                    current_difficulty = "MEDIUM"
                    select_difficulty = False
                    homepage = False
                    initialize_game()
                    
                if hard_button.is_clicked(pos, event):
                    click_fx.play()
                    current_difficulty = "HARD"
                    select_difficulty = False
                    homepage = False
                    initialize_game()
            
            # Handle hint button
            if hint_button.is_clicked(pos, event) and not homepage and not gameover and not show_menu and not show_leaderboard and not game_paused and not show_hint_menu and not select_difficulty:
                click_fx.play()
                show_hint_menu = True
                timer.pause()
                
            # Handle hint menu options
            if show_hint_menu:
                # Letter hint button
                letter_hint_rect = pygame.Rect(WIDTH//2 - 140, HEIGHT//2 - 50, 280, 40)
                if letter_hint_rect.collidepoint(pos):
                    if hint_system.use_hint(timer):
                        index, letter = hint_system.get_letter_hint(word, guessed)
                        if index is not None:
                            guessed[index] = letter
                            hint_system.current_hint = f"Letter revealed: '{letter}'"
                            # Add floating text animation
                            x_pos = WIDTH // 2 - ((30 * len(word)) // 2) + 30 * index + 15
                            floating_texts.append(FloatingText(letter, x_pos, 320, GREEN))
                        hints_img = small_font.render(f"Hints: {hint_system.hints_available}", True, YELLOW)
                    show_hint_menu = False
                    timer.resume()
                
                # Vowel hint button
                vowel_hint_rect = pygame.Rect(WIDTH//2 - 140, HEIGHT//2, 280, 40)
                if vowel_hint_rect.collidepoint(pos):
                    if hint_system.use_hint(timer):
                        index, letter = hint_system.get_vowel_hint(word, guessed)
                        if index is not None:
                            guessed[index] = letter
                            hint_system.current_hint = f"Vowel revealed: '{letter}'"
                            # Add floating text animation
                            x_pos = WIDTH // 2 - ((30 * len(word)) // 2) + 30 * index + 15
                            floating_texts.append(FloatingText(letter, x_pos, 320, GREEN))
                        hints_img = small_font.render(f"Hints: {hint_system.hints_available}", True, YELLOW)
                    show_hint_menu = False
                    timer.resume()
                
                # Close hint menu
                close_hint_rect = pygame.Rect(WIDTH//2 - 140, HEIGHT//2 + 50, 280, 40)
                if close_hint_rect.collidepoint(pos):
                    show_hint_menu = False
                    timer.resume()
            
            # Handle pause button
            if pause_button.is_clicked(pos, event) and not homepage and not gameover and not show_menu and not show_leaderboard and not game_paused and not show_hint_menu and not select_difficulty:
                click_fx.play()
                game_paused = True
                timer.pause()
                pause_fx.play()
                
            # Handle resume button
            if resume_button.is_clicked(pos, event) and game_paused:
                click_fx.play()
                game_paused = False
                timer.resume()
                
            # Handle menu button -> go to main menu (homepage)
            if menu_button.is_clicked(pos, event) and not homepage and not show_leaderboard and not input_name and not game_paused and not show_hint_menu and not select_difficulty:
                click_fx.play()
                # Clear gameplay/overlays and return to homepage
                show_menu = False
                show_leaderboard = False
                input_name = False
                game_paused = False
                show_hint_menu = False
                select_difficulty = False
                gameover = False
                homepage = True
                timer.pause()
                
            # Handle back button
            if back_button.is_clicked(pos, event) and (show_leaderboard or show_menu or input_name):
                click_fx.play()
                show_leaderboard = False
                show_menu = False
                input_name = False
                if not gameover:
                    timer.resume()
                
            # Handle restart button
            if restart_button.is_clicked(pos, event) and (gameover or show_menu or game_paused):
                click_fx.play()
                initialize_game()
                show_menu = False
                game_paused = False
                show_hint_menu = False
                
            # Handle quit button
            if quit_button.is_clicked(pos, event) and (gameover or show_menu or game_paused):
                click_fx.play()
                running = False
                
            # Handle leaderboard button
            if leaderboard_button.is_clicked(pos, event) and (gameover or show_menu or game_paused):
                click_fx.play()
                show_leaderboard = True
                show_menu = False
                game_paused = False

            # Handle difficulty menu button (from game over or menu)
            if difficulty_menu_button.is_clicked(pos, event) and (gameover or show_menu or game_paused):
                click_fx.play()
                show_menu = False
                game_paused = False
                show_leaderboard = False
                input_name = False
                gameover = False
                select_difficulty = True
                
            # Handle letter buttons
            if not gameover and not show_menu and not show_leaderboard and not input_name and not game_paused and not show_hint_menu and not select_difficulty and not timer.is_finished():
                for btn in letter_buttons:
                    if btn.is_clicked(pos, event) and not btn.clicked:
                        click_fx.play()
                        btn.clicked = True
                        if btn.text in word:
                            letters_revealed = 0
                            for i in range(len(word)):
                                if word[i] == btn.text and guessed[i] == '':
                                    guessed[i] = btn.text
                                    letters_revealed += 1
                                    # Add floating text animation for correct guesses
                                    x_pos = WIDTH // 2 - ((30 * len(word)) // 2) + 30 * i + 15
                                    floating_texts.append(FloatingText(btn.text, x_pos, 320, GREEN))

                            if letters_revealed > 0:
                                score += 10 * letters_revealed
                                score_img = alpha.render(f"Score: {score}", True, WHITE)

                            if guessed.count('') == 0:
                                word, meaning, word_hint = getWord(current_difficulty)
                                guessed = ['' for i in range(len(word))]
                                word_list.append(word)
                                win_fx.play()
                                hint_system.current_hint = ""
                                # Show brief scoring/timer reminder toast
                                floating_texts.append(FloatingText("Scoring: +10 per correct letter • Timer: 180s", WIDTH//2, 110, LIGHT_BLUE, small_font))
                                
                                for btn in letter_buttons:
                                    btn.reset()
                                break
                        else:
                            lives -= 1
                            lives_img = alpha.render(f"Lives: {lives}", True, WHITE)
                            # Add floating text animation for wrong guesses
                            floating_texts.append(FloatingText(btn.text, WIDTH//2, 200, RED))
                            if lives == 0:
                                gameover = True
                                lose_fx.play()
                                input_name = True
                                timer.pause()
                                
        # Handle name input
        if input_name:
            result = name_input.handle_event(event)
            if result is not None:
                player_name = result
                add_score(player_name, score, current_difficulty)
                input_name = False
                name_input.text = ""
                name_input.txt_surface = alpha.render(name_input.text, True, WHITE)
    
    def initialize_game():
        global score, lives, gameover, word, meaning, word_hint, guessed, word_list
        global score_img, lives_img, hints_img, difficulty_img
        
        score = 0
        lives = DIFFICULTIES[current_difficulty]["lives"]
        gameover = False
        
        word, meaning, word_hint = getWord(current_difficulty)
        guessed = ['' for i in range(len(word))]
        word_list = []
        word_list.append(word)
        
        for btn in letter_buttons:
            btn.reset()
            
        hint_system.update_difficulty(current_difficulty)
        # Always use a 180-second timer regardless of difficulty
        timer.set_duration(180)
        timer.reset()
        timer.start()
        
        score_img = alpha.render(f"Score: {score}", True, WHITE)
        lives_img = alpha.render(f"Lives: {lives}", True, WHITE)
        hints_img = small_font.render(f"Hints: {hint_system.hints_available}", True, YELLOW)
        difficulty_img = small_font.render(f"Difficulty: {current_difficulty}", True, 
                                         EASY_COLOR if current_difficulty == "EASY" else 
                                         MEDIUM_COLOR if current_difficulty == "MEDIUM" else HARD_COLOR)
    
    if homepage:
        # Draw the static title image (hangman_top.png) centered and scaled with height constraint
        max_banner_w = min(WIDTH - 120, 700)
        max_banner_h = max(120, min(int(HEIGHT * 0.32), HEIGHT - 260))
        width_ratio = max_banner_w / title_image.get_width()
        height_ratio = max_banner_h / title_image.get_height()
        scale_ratio = min(width_ratio, height_ratio)
        banner_w = int(title_image.get_width() * scale_ratio)
        banner_h = int(title_image.get_height() * scale_ratio)
        scaled_title = pygame.transform.scale(title_image, (banner_w, banner_h))
        title_x = WIDTH//2 - scaled_title.get_width()//2
        title_y = 40
        win.blit(scaled_title, (title_x, title_y))

        # Draw start, leaderboard, and exit buttons below the image (persistent instances for smooth hover)
        start_button_y = title_y + banner_h + 40
        home_start_button.rect.x = WIDTH//2 - home_start_button.rect.width//2
        home_start_button.rect.y = start_button_y
        home_leaderboard_button.rect.x = WIDTH//2 - home_leaderboard_button.rect.width//2
        home_leaderboard_button.rect.y = start_button_y + 70
        home_exit_button.rect.x = WIDTH//2 - home_exit_button.rect.width//2
        home_exit_button.rect.y = start_button_y + 140

        home_start_button.check_hover(pos)
        home_start_button.draw(win)
        home_leaderboard_button.check_hover(pos)
        home_leaderboard_button.draw(win)
        home_exit_button.check_hover(pos)
        home_exit_button.draw(win)

        # Draw/update fade overlay only while active
        if fadeScreen.alpha >= 0:
            fadeScreen.update()
            fadeScreen.draw(0,0)
        # Click handling for homepage is done in the event loop
            
    elif select_difficulty:
        # Draw difficulty selection screen
        win.fill(BACKGROUND_COLOR)
        
        # Draw logo/banner at top
        try:
            banner_w = min(WIDTH - 120, 600)
            ratio = banner_w / title_image.get_width()
            banner_h = int(title_image.get_height() * ratio)
            banner_img = pygame.transform.scale(title_image, (banner_w, banner_h))
            win.blit(banner_img, (WIDTH//2 - banner_img.get_width()//2, 40))
        except Exception:
            pass

        # Draw title
        difficulty_title = title_font.render("SELECT DIFFICULTY", True, WHITE)
        win.blit(difficulty_title, (WIDTH//2 - difficulty_title.get_width()//2, 70 + 40))
        
        # Draw difficulty buttons
        easy_button.check_hover(pos)
        easy_button.draw(win)
        medium_button.check_hover(pos)
        medium_button.draw(win)
        hard_button.check_hover(pos)
        hard_button.draw(win)

        # Draw difficulty descriptions directly above each level button
        easy_desc = small_font.render("3 min • 8 lives • 5 hints • Easy words", True, EASY_COLOR)
        medium_desc = small_font.render("2 min • 6 lives • 3 hints • Medium words", True, MEDIUM_COLOR)
        hard_desc = small_font.render("1.5 min • 4 lives • 2 hints • Hard words", True, HARD_COLOR)

        win.blit(easy_desc, (WIDTH//2 - easy_desc.get_width()//2, easy_button.rect.y - 40))
        win.blit(medium_desc, (WIDTH//2 - medium_desc.get_width()//2, medium_button.rect.y - 40))
        win.blit(hard_desc, (WIDTH//2 - hard_desc.get_width()//2, hard_button.rect.y - 40))
        
    else:
        # Draw game elements
        if not game_paused and not show_menu and not show_leaderboard and not input_name and not show_hint_menu:
            # Draw game info panel on the left
            info_panel = pygame.Rect(20, 70, 150, 220)
            pygame.draw.rect(win, PANEL_COLOR, info_panel, border_radius=10)
            pygame.draw.rect(win, BLUE, info_panel, 2, border_radius=10)
            
            # Draw score and lives in the info panel
            win.blit(score_img, (35, 80))
            win.blit(lives_img, (35, 120))
            # Difficulty moved to top center during gameplay
            
            # Draw hints remaining in the info panel
            hints_img = small_font.render(f"Hints: {hint_system.hints_available}", True, YELLOW)
            win.blit(hints_img, (35, 200))
            
            # Draw difficulty at top center
            top_diff = heading_font.render(f"Difficulty: {current_difficulty}", True,
                                          EASY_COLOR if current_difficulty == "EASY" else 
                                          MEDIUM_COLOR if current_difficulty == "MEDIUM" else HARD_COLOR)
            win.blit(top_diff, (WIDTH//2 - top_diff.get_width()//2, 20))

            # Draw timer
            timer_text = alpha.render(f"Time: {timer.format_time()}", True, WHITE)
            win.blit(timer_text, (WIDTH - 150, 120))
            
            # Draw timer progress bar
            progress = timer.get_progress()
            pygame.draw.rect(win, DARK_BLUE, (WIDTH - 160, 160, 140, 20), border_radius=5)
            pygame.draw.rect(win, GREEN if progress > 0.3 else YELLOW if progress > 0.1 else RED, 
                           (WIDTH - 160, 160, 140 * progress, 20), border_radius=5)
            
            # Draw hint button
            hint_button.check_hover(pos)
            hint_button.draw(win)
            
            # Draw hint panel below the hangman (meaning removed)
            hint_panel = pygame.Rect(WIDTH//2 - 200, 320, 400, 60)
            pygame.draw.rect(win, PANEL_COLOR, hint_panel, border_radius=10)
            pygame.draw.rect(win, LIGHT_BLUE, hint_panel, 2, border_radius=10)
            
            # Draw word hint (English clue)
            hint_surf = hint_font.render(f"Clue: {word_hint}", True, GREEN)
            win.blit(hint_surf, (WIDTH//2 - hint_surf.get_width()//2, 335))
            
            # Draw active hint if available
            if hint_system.current_hint:
                active_hint_rect = pygame.Rect(WIDTH//2 - 200, 410, 400, 30)
                pygame.draw.rect(win, (50, 50, 80), active_hint_rect, border_radius=5)
                pygame.draw.rect(win, ORANGE, active_hint_rect, 2, border_radius=5)
                
                active_hint = hint_font.render(hint_system.current_hint, True, ORANGE)
                win.blit(active_hint, (WIDTH//2 - active_hint.get_width()//2, 415))
            
            # Draw hangman image
            index = DIFFICULTIES[current_difficulty]["lives"] - lives
            win.blit(img_list[index], (WIDTH//2 - 100, 50))
            
            # Draw word
            x = WIDTH//2 - ((30 * len(word)) // 2)
            for i in range(len(word)):
                pygame.draw.line(win, WHITE, (x + 30 * i, 300), (x + 30 * i + 20, 300), 3)
                if guessed[i] != '':
                    text = alpha.render(guessed[i], True, GREEN)
                    win.blit(text, (x + 30 * i + 10 - text.get_width()//2, 270))
            
            # Draw letter buttons
            for btn in letter_buttons:
                btn.check_hover(pos)
                btn.draw(win)
                
            # Draw menu and pause buttons
            menu_button.check_hover(pos)
            menu_button.draw(win)
            pause_button.check_hover(pos)
            pause_button.draw(win)
            
            # Update and draw floating texts
            for text in floating_texts[:]:
                if not text.update():
                    floating_texts.remove(text)
                else:
                    text.draw(win)
                    
            # Check if time is up
            if timer.is_finished() and not gameover:
                time_up_fx.play()
                gameover = True
                input_name = True
                timer.pause()
                    
        # Draw pause screen
        elif game_paused:
            # Semi-transparent overlay
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            win.blit(overlay, (0, 0))

            # Draw logo/banner at top
            try:
                banner_w = min(WIDTH - 120, 600)
                ratio = banner_w / title_image.get_width()
                banner_h = int(title_image.get_height() * ratio)
                banner_img = pygame.transform.scale(title_image, (banner_w, banner_h))
                win.blit(banner_img, (WIDTH//2 - banner_img.get_width()//2, 60))
            except Exception:
                pass
            
            # Draw pause text
            pause_text = title_font.render("GAME PAUSED", True, WHITE)
            win.blit(pause_text, (WIDTH//2 - pause_text.get_width()//2, 150))
            
            # Draw current difficulty
            diff_text = heading_font.render(f"Difficulty: {current_difficulty}", True, 
                                          EASY_COLOR if current_difficulty == "EASY" else 
                                          MEDIUM_COLOR if current_difficulty == "MEDIUM" else HARD_COLOR)
            win.blit(diff_text, (WIDTH//2 - diff_text.get_width()//2, 200))
            
            # Draw buttons
            resume_button.check_hover(pos)
            resume_button.draw(win)
            restart_button.check_hover(pos)
            restart_button.draw(win)
            leaderboard_button.check_hover(pos)
            leaderboard_button.draw(win)
            quit_button.check_hover(pos)
            quit_button.draw(win)
            
        # Draw hint menu
        elif show_hint_menu:
            # Semi-transparent overlay
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            win.blit(overlay, (0, 0))
            
            # Draw hint menu title
            hint_title = heading_font.render("HINT OPTIONS", True, YELLOW)
            win.blit(hint_title, (WIDTH//2 - hint_title.get_width()//2, 150))
            
            # Draw hint count
            hint_count = alpha.render(f"Hints Available: {hint_system.hints_available}", True, WHITE)
            win.blit(hint_count, (WIDTH//2 - hint_count.get_width()//2, 200))
            
            # Draw hint cost
            cost_text = small_font.render(f"Each hint costs {hint_system.hint_cost} seconds", True, LIGHT_BLUE)
            win.blit(cost_text, (WIDTH//2 - cost_text.get_width()//2, 230))
            
            # Draw hint options
            if hint_system.hints_available > 0:
                # Letter hint button
                letter_hint_color = LIGHT_BLUE if pygame.Rect(WIDTH//2 - 140, HEIGHT//2 - 50, 280, 40).collidepoint(pos) else BLUE
                pygame.draw.rect(win, letter_hint_color, (WIDTH//2 - 140, HEIGHT//2 - 50, 280, 40), border_radius=10)
                pygame.draw.rect(win, WHITE, (WIDTH//2 - 140, HEIGHT//2 - 50, 280, 40), 2, border_radius=10)
                letter_hint_text = button_font.render("Reveal a Random Letter", True, WHITE)
                win.blit(letter_hint_text, (WIDTH//2 - letter_hint_text.get_width()//2, HEIGHT//2 - 35))
                
                # Vowel hint button
                vowel_hint_color = LIGHT_BLUE if pygame.Rect(WIDTH//2 - 140, HEIGHT//2, 280, 40).collidepoint(pos) else BLUE
                pygame.draw.rect(win, vowel_hint_color, (WIDTH//2 - 140, HEIGHT//2, 280, 40), border_radius=10)
                pygame.draw.rect(win, WHITE, (WIDTH//2 - 140, HEIGHT//2, 280, 40), 2, border_radius=10)
                vowel_hint_text = button_font.render("Reveal a Random Vowel", True, WHITE)
                win.blit(vowel_hint_text, (WIDTH//2 - vowel_hint_text.get_width()//2, HEIGHT//2 + 15))
            else:
                no_hints_text = alpha.render("No hints available", True, RED)
                win.blit(no_hints_text, (WIDTH//2 - no_hints_text.get_width()//2, HEIGHT//2 - 20))
            
            # Close button
            close_color = LIGHT_BLUE if pygame.Rect(WIDTH//2 - 140, HEIGHT//2 + 50, 280, 40).collidepoint(pos) else BLUE
            pygame.draw.rect(win, close_color, (WIDTH//2 - 140, HEIGHT//2 + 50, 280, 40), border_radius=10)
            pygame.draw.rect(win, WHITE, (WIDTH//2 - 140, HEIGHT//2 + 50, 280, 40), 2, border_radius=10)
            close_text = button_font.render("Close", True, WHITE)
            win.blit(close_text, (WIDTH//2 - close_text.get_width()//2, HEIGHT//2 + 65))
            
        # Draw menu screen
        elif show_menu:
            # Semi-transparent overlay
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            win.blit(overlay, (0, 0))

            # Draw logo/banner at top
            try:
                banner_w = min(WIDTH - 120, 600)
                ratio = banner_w / title_image.get_width()
                banner_h = int(title_image.get_height() * ratio)
                banner_img = pygame.transform.scale(title_image, (banner_w, banner_h))
                win.blit(banner_img, (WIDTH//2 - banner_img.get_width()//2, 60))
            except Exception:
                pass
            
            # Draw menu title
            menu_title = title_font.render("MENU", True, WHITE)
            win.blit(menu_title, (WIDTH//2 - menu_title.get_width()//2, 150))
            
            # Draw current difficulty
            diff_text = heading_font.render(f"Difficulty: {current_difficulty}", True, 
                                          EASY_COLOR if current_difficulty == "EASY" else 
                                          MEDIUM_COLOR if current_difficulty == "MEDIUM" else HARD_COLOR)
            win.blit(diff_text, (WIDTH//2 - diff_text.get_width()//2, 200))
            
            # Draw buttons
            restart_button.check_hover(pos)
            restart_button.draw(win)
            leaderboard_button.check_hover(pos)
            leaderboard_button.draw(win)
            quit_button.check_hover(pos)
            quit_button.draw(win)
            back_button.check_hover(pos)
            back_button.draw(win)
            
        # Draw leaderboard screen
        elif show_leaderboard:
            # Semi-transparent overlay
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            win.blit(overlay, (0, 0))
            
            # Draw leaderboard title
            leaderboard_title = title_font.render("LEADERBOARD", True, WHITE)
            win.blit(leaderboard_title, (WIDTH//2 - leaderboard_title.get_width()//2, 100))
            # Scoring rule note
            scoring_note = small_font.render("Scoring: +10 per correct letter • Timer: 180s", True, LIGHT_BLUE)
            win.blit(scoring_note, (WIDTH//2 - scoring_note.get_width()//2, 140))
            
            # Draw leaderboard entries
            leaderboard = load_leaderboard()
            if leaderboard:
                for i, entry in enumerate(leaderboard):
                    name = entry["name"]
                    score = entry["score"]
                    difficulty = entry["difficulty"]
                    date = entry["date"]
                    
                    entry_text = small_font.render(f"{i+1}. {name} - {score} ({difficulty}) - {date}", True, WHITE)
                    win.blit(entry_text, (WIDTH//2 - 200, 180 + i * 30))
            else:
                no_scores = alpha.render("No scores yet!", True, YELLOW)
                win.blit(no_scores, (WIDTH//2 - no_scores.get_width()//2, 200))
                
            # Draw back button
            back_button.check_hover(pos)
            back_button.draw(win)
            
        # Draw game over screen
        elif gameover:
            # Semi-transparent overlay
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            win.blit(overlay, (0, 0))
            
            # Draw logo/banner at top
            try:
                banner_w = min(WIDTH - 120, 600)
                ratio = banner_w / title_image.get_width()
                banner_h = int(title_image.get_height() * ratio)
                banner_img = pygame.transform.scale(title_image, (banner_w, banner_h))
                win.blit(banner_img, (WIDTH//2 - banner_img.get_width()//2, 40))
            except Exception:
                pass

            # Centered panel for readability
            panel_width, panel_height = min(640, WIDTH - 80), min(420, HEIGHT - 120)
            panel_rect = pygame.Rect(WIDTH//2 - panel_width//2, HEIGHT//2 - panel_height//2, panel_width, panel_height)
            pygame.draw.rect(win, PANEL_COLOR, panel_rect, border_radius=12)
            pygame.draw.rect(win, LIGHT_BLUE, panel_rect, 2, border_radius=12)

            y_cursor = panel_rect.y + 24

            # Title
            if lives == 0:
                gameover_text = title_font.render("GAME OVER", True, RED)
            else:
                gameover_text = title_font.render("TIME'S UP!", True, RED)
            win.blit(gameover_text, (WIDTH//2 - gameover_text.get_width()//2, y_cursor))
            y_cursor += gameover_text.get_height() + 10

            # Divider
            pygame.draw.line(win, LIGHT_BLUE, (panel_rect.x + 20, y_cursor), (panel_rect.right - 20, y_cursor), 2)
            y_cursor += 16

            # Score
            final_score = heading_font.render(f"Score: {score}", True, WHITE)
            win.blit(final_score, (WIDTH//2 - final_score.get_width()//2, y_cursor))
            y_cursor += final_score.get_height() + 8

            # Difficulty
            diff_text = heading_font.render(f"Difficulty: {current_difficulty}", True,
                                          EASY_COLOR if current_difficulty == "EASY" else
                                          MEDIUM_COLOR if current_difficulty == "MEDIUM" else HARD_COLOR)
            win.blit(diff_text, (WIDTH//2 - diff_text.get_width()//2, y_cursor))
            y_cursor += diff_text.get_height() + 16

            # Content area: either name input or action buttons
            if input_name:
                name_prompt = alpha.render("Enter your name:", True, WHITE)
                win.blit(name_prompt, (WIDTH//2 - name_prompt.get_width()//2, y_cursor))
                y_cursor += name_prompt.get_height() + 6

                # Position input box centered within panel
                name_input.rect.x = WIDTH//2 - name_input.rect.w//2
                name_input.rect.y = y_cursor
                name_input.update()
                name_input.draw(win)
                y_cursor += name_input.rect.height + 10

                submit_text = small_font.render("Press ENTER to submit", True, LIGHT_BLUE)
                win.blit(submit_text, (WIDTH//2 - submit_text.get_width()//2, y_cursor))
            else:
                # Center buttons inside the panel with consistent spacing
                button_y_start = y_cursor
                spacing = 64

                restart_button.rect.x = WIDTH//2 - restart_button.rect.width//2
                restart_button.rect.y = button_y_start

                difficulty_menu_button.rect.x = WIDTH//2 - difficulty_menu_button.rect.width//2
                difficulty_menu_button.rect.y = button_y_start + spacing

                leaderboard_button.rect.x = WIDTH//2 - leaderboard_button.rect.width//2
                leaderboard_button.rect.y = button_y_start + 2 * spacing

                quit_button.rect.x = WIDTH//2 - quit_button.rect.width//2
                quit_button.rect.y = button_y_start + 3 * spacing

                restart_button.check_hover(pos)
                restart_button.draw(win)

                difficulty_menu_button.check_hover(pos)
                difficulty_menu_button.draw(win)

                leaderboard_button.check_hover(pos)
                leaderboard_button.draw(win)

                quit_button.check_hover(pos)
                quit_button.draw(win)
    
    pygame.display.update()
    clock.tick(FPS)
    
pygame.quit()