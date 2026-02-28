"""
ASCII art frame definitions for the dancing clawd animation.

Each frame is a list of strings representing one line of ASCII art.
The animation consists of 6 frames showing a symmetrical dance pattern.
Clawd is a simple, blocky character with a wide body, two eyes, arms, and three legs.
"""

# Frame 1: Neutral - Arms at sides
FRAME_1_NEUTRAL = [
    "                        ",
    "      *    ·    *       ",
    "                        ",
    " ████            ████   ",
    " ████  ■■    ■■  ████   ",
    " ████            ████   ",
    " ████████████████████   ",
    " ████████████████████   ",
    "      ████████████      ",
    "      ▌▌  ▌▌  ▌▌        ",
    "                        ",
]

# Frame 2: Right arm up
FRAME_2_RIGHT_ARM_UP = [
    "                   *    ",
    "      *    ·       ████ ",
    "                   ████ ",
    " ████               ·   ",
    " ████  ■■    ■■         ",
    " ████                   ",
    " ████████████████████   ",
    " ████████████████████   ",
    "      ████████████      ",
    "      ▌▌  ▌▌  ▌▌        ",
    "                        ",
]

# Frame 3: Both arms up - Wink right
FRAME_3_BOTH_UP_WINK = [
    "  ████       ·    ████  ",
    "  ████    *       ████  ",
    "   ·                *   ",
    "      ━━    ■■          ",
    "                        ",
    "                        ",
    " ████████████████████   ",
    " ████████████████████   ",
    "      ████████████      ",
    "       ▌▌  ▌▌  ▌▌       ",
    "                        ",
]

# Frame 4: Arms wide - Jump
FRAME_4_ARMS_WIDE = [
    "                        ",
    " ████   *    ·   ████   ",
    " ████            ████   ",
    "   ·   ■■    ■■    *    ",
    "                        ",
    "                        ",
    " ████████████████████   ",
    " ████████████████████   ",
    "      ████████████      ",
    "                        ",
    "      ▌▌  ▌▌  ▌▌        ",
]

# Frame 5: Left arm up
FRAME_5_LEFT_ARM_UP = [
    " ████                   ",
    " ████       ·    *      ",
    "  ·                     ",
    "         ■■    ■■  ████ ",
    "                   ████ ",
    "                    *   ",
    " ████████████████████   ",
    " ████████████████████   ",
    "      ████████████      ",
    "      ▌▌  ▌▌  ▌▌        ",
    "                        ",
]

# Frame 6: Both arms up - Wink left
FRAME_6_BOTH_UP_WINK_LEFT = [
    "  ████    *       ████  ",
    "  ████       ·    ████  ",
    "   *                ·   ",
    "          ■■    ━━      ",
    "                        ",
    "                        ",
    " ████████████████████   ",
    " ████████████████████   ",
    "      ████████████      ",
    "       ▌▌  ▌▌  ▌▌       ",
    "                        ",
]

# All frames in sequence for the animation
ALL_FRAMES = [
    FRAME_1_NEUTRAL,
    FRAME_2_RIGHT_ARM_UP,
    FRAME_3_BOTH_UP_WINK,
    FRAME_4_ARMS_WIDE,
    FRAME_5_LEFT_ARM_UP,
    FRAME_6_BOTH_UP_WINK_LEFT,
]
