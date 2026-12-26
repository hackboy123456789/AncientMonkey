"""Clip list for crun: one entry per take, frames counted from the start of the video."""
from simple import *; import film
CL = [('tA', 'v', 0, EA), ('tB', 'v', EA, NF)]; ARCS, ZOOMS = {}, {}
PRE = lambda f: film.LIGHT[0].apply(f) if film.LIGHT[0] else None
