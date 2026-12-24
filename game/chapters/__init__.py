"""The chapters of the story, each with its texts beside it."""

from chapters.greeting import Greeting
from chapters.welcome import Welcome
from chapters.whisper import Whisper

# the order in which they are played
CHAPTERS = (Welcome, Greeting, Whisper)
