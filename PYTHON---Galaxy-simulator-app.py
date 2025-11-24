import pygame
import random
import math

# --- Configuration ---
WIDTH, HEIGHT = 1000, 800
FPS = 60
NUM_STARS = 4000
GALAXY_SCALE = 1.0       # Zoom level
SPEED_SCALE = 0.5        # Simulation speed

# Galaxy Parameters
ARMS = 2                 # Number of spiral arms (2 is classic Milky Way style)
ARM_TIGHTNESS = 0.3      # How tightly the arms wind
GALAXY_THICKNESS = 0.4   # Scatter of stars perpendicular to the arm
CORE_RADIUS = 50         # Radius of the bright central bulge
CENTER_GRAVITY = 0.05    # Factor affecting rotation speed

# Colors
BG_COLOR = (5, 5, 10)    # Deep space dark blue/black
CORE_COLOR = (255, 240, 200) # Yellowish white for core
ARM_COLORS = [
    (100, 200, 255),     # Blue giants
    (200, 100, 255),     # Purple nebulae
    (255, 255, 255)      # White main sequence
]

class Star:
    def __init__(self, screen_center):
        self.reset(screen_center, random_start=True)

    def reset(self, screen_center, random_start=False):
        """Initialize star properties."""
        self.center_x, self.center_y = screen_center
        
        # 1. Distance from center (r)
        # We use a power curve to put more stars in the center (core)
        self.distance = random.random() ** 1.5 * (min(WIDTH, HEIGHT) / 2 * 0.9)
        if self.distance < CORE_RADIUS:
            self.distance = random.random() * CORE_RADIUS # Uniform core fill

        # 2. Angle (theta)
        # Base angle based on which arm the star belongs to
        arm_index = random.randint(0, ARMS - 1)
        arm_angle_offset = (math.pi * 2 / ARMS) * arm_index
        
        # Spiral offset: angle increases with distance
        spiral_angle = self.distance * ARM_TIGHTNESS * 0.01
        
        # Random scatter to make it look like a cloud, not a line
        scatter = random.gauss(0, GALAXY_THICKNESS)
        
        self.angle = arm_angle_offset + spiral_angle + scatter
        
        # If random_start is True, we randomize the initial position along the orbit
        # so they don't all start at t=0
        if random_start:
            self.angle += random.random() * math.pi * 2

        # 3. Velocity
        # Orbital mechanics approximation: v ~ 1/sqrt(r) usually, 
        # but for spiral density waves, angular velocity differs.
        # We simulate a "flat rotation curve" (Dark Matter effect) roughly
        # by making outer stars move slower angularly but faster linearly, 
        # or just tuning for visual effect.
        if self.distance > 0:
            self.angular_velocity = CENTER_GRAVITY / (self.distance ** 0.5)
        else:
            self.angular_velocity = 0.1

        # 4. Appearance
        self.size = random.randint(1, 2)
        if self.distance < CORE_RADIUS:
            self.color = CORE_COLOR
            self.size = random.randint(1, 3)
        else:
            # Randomly pick a color, slightly randomized brightness
            base_col = random.choice(ARM_COLORS)
            brightness = random.uniform(0.5, 1.0)
            self.color = (
                int(base_col[0] * brightness),
                int(base_col[1] * brightness),
                int(base_col[2] * brightness)
            )

    def update(self):
        """Update star position based on orbital velocity."""
        self.angle += self.angular_velocity * SPEED_SCALE

    def draw(self, surface):
        """Draw the star projected to 2D screen coordinates."""
        # Polar to Cartesian conversion
        x = self.center_x + math.cos(self.angle) * self.distance * GALAXY_SCALE
        y = self.center_y + math.sin(self.angle) * self.distance * GALAXY_SCALE
        
        # Don't draw if off screen
        if 0 <= x < WIDTH and 0 <= y < HEIGHT:
            # We draw a rectangle instead of circle for performance with 4000+ particles
            surface.fill(self.color, (int(x), int(y), self.size, self.size))

def draw_ui(surface, font):
    text = font.render(f"Stars: {NUM_STARS} | FPS: {int(clock.get_fps())}", True, (150, 150, 150))
    surface.blit(text, (10, 10))
    
    help_text = font.render("SPACE: Reset | ESC: Quit", True, (100, 100, 100))
    surface.blit(help_text, (10, HEIGHT - 30))

# --- Main Execution ---
if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Spiral Galaxy Simulator")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("arial", 16)

    # Initialize Stars
    center_pos = (WIDTH // 2, HEIGHT // 2)
    stars = [Star(center_pos) for _ in range(NUM_STARS)]

    running = True
    while running:
        # 1. Event Handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    # Regenerate galaxy
                    stars = [Star(center_pos) for _ in range(NUM_STARS)]

        # 2. Update
        screen.fill(BG_COLOR)
        
        # Draw a faint glow in the center (optional, simple circle for now)
        pygame.draw.circle(screen, (20, 20, 40), center_pos, 100)

        # Update and Draw all stars
        # To make it look "3D" with depth sorting, we can try to draw, 
        # but 2D projection is faster. We just draw them all.
        for star in stars:
            star.update()
            star.draw(screen)

        # 3. UI and Flip
        draw_ui(screen, font)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
