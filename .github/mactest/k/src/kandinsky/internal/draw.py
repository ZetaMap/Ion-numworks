"""The memory of the screen, and what is needed to write in it."""
import zlib
from functools import lru_cache
from math import isqrt
from pathlib import Path

from . import config

DATA = Path(__file__).parents[1]/"data"
CHARS, CELLS = zlib.decompress((DATA/"fonts").read_bytes()).split(b"\n", 1)
CHARS = CHARS.decode()
CONTROLS = str.maketrans({"\r": None, "\f": "\1", "\b": "\1", "\v": "\1", "\t": "    "})
SMALL, LARGE = (7, 14, 0), (10, 18, 7*14*(len(CHARS)+1))  # character width, height, place in CELLS

memory = bytearray(4*config.WIDTH*config.TOTAL)  # 0xRRGGBB on 32 bits
head, screen = memoryview(memory).cast("I")[:config.WIDTH*config.HEAD], memoryview(memory).cast("I")[config.WIDTH*config.HEAD:]


def pixel(x, y, color, dest=screen):
  if 0 <= x < config.WIDTH and 0 <= (i := y*config.WIDTH+x) < len(dest): dest[i] = color

def rect(x, y, width, height, color, dest=screen):
  right, bottom, x, y = min(x+width, config.WIDTH), min(y+height, len(dest)//config.WIDTH), max(x, 0), max(y, 0)
  width, height = right-x, bottom-y
  if width <= 0 or height <= 0: return
  line = memoryview(color.to_bytes(4, "little")*max(width, height)).cast("I")
  if width < height:
    for i in range(y*config.WIDTH+x, y*config.WIDTH+right): dest[i:i+height*config.WIDTH:config.WIDTH] = line[:height]
  else:
    for i in range(y*config.WIDTH+x, bottom*config.WIDTH+x, config.WIDTH): dest[i:i+width] = line[:width]

def line(x1, y1, x2, y2, color, dest=screen):
  """https://github.com/UpsilonNumworks/Upsilon/blob/upsilon-dev/kandinsky/src/context_line.cpp"""
  width, height, right, down = config.WIDTH, len(dest)//config.WIDTH, 1, config.WIDTH
  if abs(y2-y1) > abs(x2-x1): x1, y1, x2, y2, width, height, right, down = y1, x1, y2, x2, height, width, down, right
  if x1 > x2: x1, y1, x2, y2 = x2, y2, x1, y1
  slope = (y2-y1)/(x2-x1) if x1 != x2 else 1
  for x in range(max(x1, 0), min(x2, width)):
    if 0 <= (y := int(y1+slope*(x-x1))) < height: dest[y*down+x*right] = color

def circle(x, y, r, color, dest=screen):
  """https://github.com/UpsilonNumworks/Upsilon/blob/upsilon-dev/kandinsky/src/context_circle.cpp"""
  a, b, m = 0, r, 5-4*r
  while a <= b:
    for i, j in (a, b), (b, a), (-a, b), (-b, a), (a, -b), (b, -a), (-a, -b), (-b, -a): pixel(x+i, y+j, color, dest)
    if m > 0: b, m = b-1, m-8*b
    a, m = a+1, m+8*a+4

def disc(x, y, r, color, dest=screen):
  """https://github.com/UpsilonNumworks/Upsilon/blob/upsilon-dev/kandinsky/src/context_circle.cpp"""
  for i in range(max(x-r, 0), min(x+r, config.WIDTH)):
    half = isqrt(r*r-(x-i)**2)
    rect(i, y-half, 1, 2*half, color, dest)

def polygon(points, color, dest=screen):
  """https://github.com/UpsilonNumworks/Upsilon/blob/upsilon-dev/kandinsky/src/context_polygon.cpp"""
  edges = list(zip(points, (points[-1], *points)))
  for y in range(max(0, min(y for _, y in points)), min(len(dest)//config.WIDTH, max(y for _, y in points))):
    xs = sorted(round(x1+(y-y1)/(y2-y1)*(x2-x1)) for (x1, y1), (x2, y2) in edges if y1 < y <= y2 or y2 < y <= y1)
    for left, right in zip(xs[::2], xs[1::2]): rect(left, y, right-left, 1, color, dest)

def fade(color, opacity):
  return (color & 0xff00ff)*opacity>>8 & 0xff00ff | (color & 0x00ff00)*opacity>>8 & 0x00ff00

@lru_cache(4096)
def glyph(font, char, color, background):
  width, height, start = font
  start += (CHARS.find(char)+1)*width*height
  colors = {0: background, 255: color}
  pixels = [colors[a] if a in colors else fade(color, a)+fade(background, 255-a) for a in CELLS[start:start+width*height]]
  return [b"".join(p.to_bytes(4, "little") for p in pixels[i:i+width]) for i in range(0, width*height, width)]

def string(font, string, x, y, color, background, dest=screen):
  for i, cells in enumerate(zip(*(glyph(font, char, color, background) for char in string)), y):
    if 0 <= i < len(dest)//config.WIDTH:
      line = memoryview(b"".join(cells)).cast("I")[max(-x, 0):max(config.WIDTH-x, 0)]
      dest[i*config.WIDTH+max(x, 0):i*config.WIDTH+max(x, 0)+len(line)] = line

def text(font, text, x, y, color, background, dest=screen):
  for i, line in enumerate(text.partition("\0")[0].translate(CONTROLS).split("\n")): string(font, line, 0 if i else x, y+i*font[1], color, background, dest)

def blit(image, x, y, dest=screen):
  width, pixels = image
  for i, color in enumerate(pixels):
    if color>>24: dest[(y+i//width)*config.WIDTH+x+i%width] = color & 0xffffff
