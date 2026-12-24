"""The chapters of the story, each with its texts beside it."""

from chapters.cipher import Cipher
from chapters.dial import Dial
from chapters.greeting import Greeting
from chapters.pixel_order import PixelOrder
from chapters.pixels import Pixels
from chapters.welcome import Welcome
from chapters.whisper import Whisper

# the order in which they are played
# Dial is last: the knob is not wired yet
CHAPTERS = (Welcome, Greeting, Whisper, Pixels, PixelOrder, Cipher, Dial)
