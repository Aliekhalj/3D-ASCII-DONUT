import pygame
import math


class Donut:
    def __init__(self, *, speed_a=0.00004, speed_b=0.00002, color=(255, 255, 255)):
        # Screen setup (fixed resolution)
        pygame.init()
        self.WIDTH = 1920
        self.HEIGHT = 1080
        self.BLACK = (0, 0, 0)
        self.COLOR = color

        # Rotation speeds
        self.SPEED_A = speed_a
        self.SPEED_B = speed_b

        # ASCII grid setup
        self.x_separator = 10
        self.y_separator = 20
        self.rows = self.HEIGHT // self.y_separator
        self.columns = self.WIDTH // self.x_separator
        self.screen_size = self.rows * self.columns

        self.x_offset = self.columns / 2
        self.y_offset = self.rows / 2

        # Rotation angles
        self.A = 0
        self.B = 0

        # Rotation precision
        self.theta_spacing = 10
        self.phi_spacing = 1

        # ASCII brightness characters
        self.chars = ".,-~:;=!*#$@"

        # Pygame display setup
        self.display_surface = pygame.display.set_mode((self.WIDTH, self.HEIGHT))
        pygame.display.set_caption('ASCII Donut')
        self.font = pygame.font.SysFont('Arial', 18, bold=True)

    def text_display(self, letter, x, y):
        """Draw a single ASCII character on the screen."""
        text = self.font.render(str(letter), True, self.COLOR)
        self.display_surface.blit(text, (x, y))

    def render_frame(self):
        """Compute and render one frame of the spinning donut."""
        self.display_surface.fill(self.BLACK)

        z_buffer = [0] * self.screen_size
        output_chars = [' '] * self.screen_size

        for theta in range(0, 528, self.theta_spacing):  # Like "latitude"
            for phi in range(0, 528, self.phi_spacing):  # Like "longitude"

                # Precompute common values
                sin_phi = math.sin(phi)
                cos_theta = math.cos(theta)
                sin_A = math.sin(self.A)
                sin_theta = math.sin(theta)
                cos_A = math.cos(self.A)
                circle_radius = cos_theta + 2 # Torus ring center offset

                # Depth perspective factor
                depth = 1 / (sin_phi * circle_radius * sin_A + sin_theta * cos_A + 5)

                cos_phi = math.cos(phi)
                cos_B = math.cos(self.B)
                sin_B = math.sin(self.B)

                t = sin_phi * circle_radius * cos_A - sin_theta * sin_A

                # Project into 2D coordinates
                x = int(self.x_offset + 40 * depth * (cos_phi * circle_radius * cos_B - t * sin_B))
                y = int(self.y_offset + 20 * depth * (cos_phi * circle_radius * sin_B + t * cos_B))
                index = int(x + self.columns * y)

                # Lighting calculation (luminance)
                luminance = int(
                    8 * (
                            (sin_theta * sin_A - sin_phi * cos_theta * cos_A) * cos_B
                            - sin_phi * cos_theta * sin_A
                            - sin_theta * cos_A
                            - cos_phi * cos_theta * sin_B
                    )
                )

                # Plot only if inside screen bounds & closer than previous point
                if 0 < y < self.rows and 0 < x < self.columns and depth > z_buffer[index]:
                    z_buffer[index] = depth
                    output_chars[index] = self.chars[luminance if luminance > 0 else 0]

        # Draw the frame on the screen
        x_start, y_start = 0, 0
        for i in range(len(output_chars)):
            self.A += self.SPEED_A
            self.B += self.SPEED_B
            if i == 0 or i % self.columns:
                self.text_display(output_chars[i], x_start, y_start)
                x_start += self.x_separator
            else:
                y_start += self.y_separator
                x_start = 0
                self.text_display(output_chars[i], x_start, y_start)
                x_start += self.x_separator

        pygame.display.update()

    def run(self):
        """Main loop for the donut animation."""
        running = True
        while running:
            self.render_frame()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False
        pygame.quit()


if __name__ == "__main__":
    # Example: speed and color are adjustable
    Donut(speed_a=0.00001, speed_b=0.000006, color=(0,255,0)).run()
