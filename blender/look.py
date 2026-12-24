"""Test pictures: blender -b -P look.py -- <shot> [res] [samples]"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, math, random
from rcore import *
import turtle, tact, goat, gact, river, jungle2, anim
from look2 import C3, mix, ss, vmat, raw
a_ = sys.argv[sys.argv.index('--') + 1:]; shot = a_[0]; res = float(a_[1]); smp = int(a_[2])
sc = reset(1, smp); sc.render.resolution_x, sc.render.resolution_y = int(1080 * res), int(1920 * res)
def cam(pos, look, lens=30, f=None, focus=None, roll=0):
    c = Cam(lens, f, focus); c.cam.data.clip_start = .02; c.rig.location, c.tgt.location = pos, look; c.cam.rotation_euler = (0, 0, R(roll)); return c
def stage(mood='noon'): river.make(mood, land=True, clear=1.6, plants=.7)
def wide(): sc.render.resolution_x, sc.render.resolution_y = int(1500 * res), int(1000 * res)
def t1(): wide(); stage(); d = turtle.Turtle(); tact.T(d, 5, hd=-40, jaw=8, lid=.4); cam((.05, -1.05, .34), (.03, 0, .16), 50)
def t2(): wide(); stage('morning'); d = turtle.Turtle(); d.P.set(1); d.hd['P'].set(1); [setattr(o, 'scale', (1,) * 3) for o in d.hd['horns']]; tact.T(d, 5, hd=-55, jaw=3, lid=(1, .5), shut=1); cam((.10, -.62, .30), (.10, -.10, .23), 50)
def t3(): wide(); stage('sunset'); d = turtle.Anky(); tact.T(d, 5, hd=-35, jaw=10, lid=.2, tail=40); cam((.0, -4.4, 1.3), (-.05, 0, .55), 40)
def t4(): wide(); stage('storm'); d = turtle.Anky(); tact.T(d, 5, hd=-60, jaw=6, lid=.4, hy=6); cam((.65, -2.6, .95), (.45, -.8, .72), 42)
def t5(): wide(); stage('noon'); d = goat.Rex(); tact.X(d, 5, hd=-35, jaw=24, cr=20, ew=1.2); cam((.1, -2.9, .7), (.08, 0, .68), 40)
def t6(): wide(); stage('evening'); d = turtle.Anky(C='nb', cap_=False); tact.T(d, 5, hd=200, jaw=10, lid=.2, tail=-30); cam((.0, -4.4, 2.0), (-.05, 0, .55), 40)
globals()[shot](); jungle2.fogify(); sc.render.filepath = os.path.join(HERE, f'../look/{shot}.png'); bpy.ops.render.render(write_still=True)
