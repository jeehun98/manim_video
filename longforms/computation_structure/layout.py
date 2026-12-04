"""Shared native 16:9 body region beneath the fixed chapter HUD."""
import numpy as np
from manim import Camera

class ChapterCamera(Camera):
    def transform_points_pre_display(self, mobject, points):
        points=super().transform_points_pre_display(mobject,points)
        if mobject.z_index>=40:return points
        return points*.86+np.array([0,-.35,0])
