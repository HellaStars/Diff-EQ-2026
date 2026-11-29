#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Nov 27 16:24:24 2026

@author: Hella Stars
@email: lwalorsc@msudenver.edu
"""

import os
import matplotlib.pyplot as plt


class Plotter:
    def __init__(self, x, curves, title='', xlabel='', ylabel=''):
        self.fig, self.ax = plt.subplots()
        for label, y in curves.items():
            self.ax.plot(x, y, label=label)
        self.ax.set_title(title)
        self.ax.set_xlabel(xlabel)
        self.ax.set_ylabel(ylabel)
        if curves:
            self.ax.legend()
        self.ax.grid(True)

    def save(self, filepath):
        folder = os.path.dirname(filepath)
        if folder:
            os.makedirs(folder, exist_ok=True)
        self.fig.savefig(filepath, dpi=300, bbox_inches='tight')

    def show(self):
        plt.show()