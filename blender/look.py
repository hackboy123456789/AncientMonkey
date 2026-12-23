"""Test pictures: blender -b -P look.py -- <shot> [res] [samples]"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, math, random
from rcore import *
import goat, gact, river, jungle2, anim
from look2 import C3, mix, ss, vmat, raw
a_ = sys.argv[sys.argv.index('--') + 1:]; shot = a_[0]; res = float(a_[1]); smp = int(a_[2])
sc = reset(1, smp); sc.render.resolution_x, sc.render.resolution_y = int(1080 * res), int(1920 * res)
def cam(pos, look, lens=30, f=None, focus=None, roll=0):
    c = Cam(lens, f, focus); c.rig.location, c.tgt.location = pos, look; c.cam.rotation_euler = (0, 0, R(roll)); return c
def stage(mood='noon'): river.make(mood, land=True, clear=1.6, plants=.7)
def m1(): stage(); d = goat.Goat(); gact.goat(d, 5, hd=-40, jaw=12, lid=.1, hp=4); cam((.05, -1.75, .52), (.03, 0, .33), 32)
def m2(): stage('gold'); d = goat.Goat(); gact.goat(d, 5, hd=-50, jaw=4, lid=.35, cheek=1, hy=8); cam((.10, -.95, .52), (.10, -.10, .47), 34)
def m3(): stage('morning'); d = goat.Big(); gact.goat(d, 5, hd=-35, jaw=10, lid=.1); cam((.2, -5.2, 1.0), (.1, 0, .85), 30)
def m4(): stage('storm'); d = goat.Big(); gact.goat(d, 5, hd=-50, jaw=14, lid=.2, hy=6); cam((.65, -2.7, 1.2), (.62, -.8, 1.05), 30)
def m5(): stage('shade'); d = goat.Rex(); gact.rex(d, 5, hd=-35, jaw=24); cam((.1, -2.9, .7), (.08, 0, .68), 30)
def m6(): stage('red'); d = goat.Rex(); gact.rex(d, 5, hd=-62, jaw=30); cam((.40, -1.45, .95), (.27, -.4, .95), 30)
globals()[shot](); jungle2.fogify(); sc.render.filepath = os.path.join(HERE, f'../look/{shot}.png'); bpy.ops.render.render(write_still=True)
