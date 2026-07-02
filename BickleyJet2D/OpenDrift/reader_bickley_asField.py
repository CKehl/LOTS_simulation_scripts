# This file is part of OpenDrift.
#
# OpenDrift is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, version 2
#
# OpenDrift is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with OpenDrift.  If not, see <https://www.gnu.org/licenses/>.
#
# Copyright 2015, Knut-Frode Dagestad, MET Norway

from datetime import datetime, timedelta
import numpy as np
import pyproj

from opendrift.readers.basereader import BaseReader, ContinuousReader
import logging
logger = logging.getLogger(__name__)


class Reader(BaseReader, ContinuousReader):
    """Analytical current field with double gyre"""

    def __init__(self, initial_time=datetime(2000,1,1,0,0),
                 time_span=timedelta(days=365), time_stepsize=timedelta(hours=1),
                 xsize=480, ysize=480, zsize=1,
                 proj4='+proj=merc +x_0=20015.0859375 +y_0=0 +lon_0=0 +lat_0=0 +lat_ts=0 +units=km +a=6371.0 +b=3185.5 +no_defs'):

        self.fileName = 'double_gyre'
        self.name = 'double_gyre'

        self.proj4 = proj4
        self.proj = pyproj.Proj(proj4)

        self.tstepsize = time_stepsize.total_seconds()  # in hours, usually
        self.time_span = time_span.total_seconds()  # in seconds
        self.tsteps = int(round(self.time_span / self.tstepsize, 0))  # in steps

        self.xsize = xsize
        self.ysize = ysize
        self.zsize = zsize

        # self.U0 = 0.06266  # km/s
        self.U0 = 0.001  # km/s
        self.L = 1770.0  # km
        self.r0 = 6371.0  # km
        self.Tp = timedelta(days=11).total_seconds()  # periodic time, in seconds
        # self.Tp = timedelta(days=31).total_seconds()  # periodic time, in seconds
        # domain size - spherical assumption
        a = 2.0 * np.pi * self.r0
        b = (np.pi * self.r0) / 2.0
        c = 1.0

        self.X1 = np.linspace(0, a, self.xsize, dtype=np.float32)  # in km
        self.lon = np.rad2deg(self.X1 / self.r0)  # in degree
        x1range = self.X1.max() - self.X1.min()
        lonrange = self.lon.max()-self.lon.min()
        # sys.stdout.write("lon field: {}\n".format(lon.size))
        self.X2 = np.linspace(-b*0.5, b*0.5, self.ysize, dtype=np.float32)  # in km
        self.lat = np.rad2deg(self.X2 / self.r0)  # in degree
        x2range = self.X2.max() - self.X2.min()
        latrange = self.lat.max() - self.lat.min()
        # sys.stdout.write("lat field: {}\n".format(lat.size))
        totime = self.time_span  # in seconds
        self.times = np.linspace(0., totime, self.tsteps, dtype=np.float64)
        # sys.stdout.write("time field: {}\n".format(times.size))
        # self.dx, self.dy = self.lon[2]-self.lon[1], self.lat[2]-self.lat[1]
        self.dx, self.dy = self.X1[1] - self.X1[0], self.X2[1] - self.X2[0]

        self.numx = len(self.X1)
        self.numy = len(self.X2)
        self.xmin, self.xmax = self.X1.min(), self.X1.max()
        self.ymin, self.ymax = self.X2.min(), self.X2.max()
        # self.delta_x = np.abs(self.X1[1] - self.X1[0])
        # self.delta_y = np.abs(self.X2[1] - self.X2[0])
        self.delta_x = np.abs(self.dx)
        self.delta_y = np.abs(self.dy)

        self.initial_time = initial_time
        self.start_time = None
        self.end_time = None
        self.time_step = None
        self.variables = ['land_binary_mask',
                          'x_sea_water_velocity',
                          'y_sea_water_velocity']

        # Run constructor of parent Reader class
        super(Reader, self).__init__()

    def get_variables(self, requestedVariables, time=None,
                      x=None, y=None, z=None):

        requestedVariables, time, x, y, z, outside = self.check_arguments(
            requestedVariables, time, x, y, z)
        # logger.info(x)
        # logger.info(y)

        variables = {}
        # # jet_rotation_speed = 14.0*24.0*60.0*60.0 # assume 1 rotation every 2 weeks
        # # scalefactor = (40.0 / (1000.0/ (60.0 * 60.0)))  # 40 km/h
        # # scalefactor = ((4.0 * 1000) / (60.0 * 60.0))  # 4 km/h
        # # vertical_scale = (800.0 / (24 * 60.0 * 60.0))  # 800 m/d
        # # this is to adapt, cause 1 U = 1 m/s = 1 spatial unit / time unit; spatial scale; domain = 5400 m x 3200 m; earth: 40075 km x  200004 km
        # # v_scale_small = 1.0 / (7.5 * 1000.0)
        k1 = 2 * 1 / self.r0
        k2 = 2 * 2 / self.r0
        k3 = 2 * 3 / self.r0
        eps1 = 0.075
        eps2 = 0.4
        eps3 = 0.3
        c3 = 0.461 * self.U0
        c2 = 0.205 * self.U0
        c1 = c3 + ((np.sqrt(5) - 1) / 2.) * (k2 / k1) * (c2 - c3)

        # # scalefac = scalefactor
        # # if 'flat' in mesh and np.maximum(a, b) > 370.0 and np.maximum(a, b) < 100000:
        # #     scalefac *= v_scale_small

        # U = np.zeros((times.size, lat.size, lon.size), dtype=np.float32)
        # V = np.zeros((times.size, lat.size, lon.size), dtype=np.float32)
        #
        # for t in range(len(times)):
        #     time_f = np.fmod(times[t], Tp)
        #     f1 = eps1 * np.exp(-1j * k1 * c1 * time_f)
        #     f2 = eps2 * np.exp(-1j * k2 * c2 * time_f)
        #     f3 = eps3 * np.exp(-1j * k3 * c3 * time_f)
        #     for j in range(lat.size):
        #         for i in range(lon.size):
        #             x1 = lon[i]-dx/2.0
        #             x2 = lat[j]-dy/2.0
        #             F1 = f1 * np.exp(1j * k1 * x1)
        #             F2 = f2 * np.exp(1j * k2 * x1)
        #             F3 = f3 * np.exp(1j * k3 * x1)
        #             G = np.real(np.sum([F1, F2, F3]))
        #             G_x = np.real(np.sum([1j * k1 * F1, 1j * k2 * F2, 1j * k3 * F3]))
        #             U[t, j, i] = U0 / (np.cosh(x2/L)**2) + 2 * U0 * np.sinh(x2/L) / (np.cosh(x2/L)**3) * G
        #             V[t, j, i] = U0 * L * (1./np.cosh(x2/L))**2 * G_x

        # X1 = np.deg2rad(x)
        # X1 = X1 if np.all(X1 >= .0) else X1+np.pi
        # X1 = X1 * self.r0
        # X2 = np.deg2rad(x) * self.r0
        # logger.info(X1)
        # logger.info(X2)

        t = (time-self.initial_time).total_seconds()
        time_f = np.fmod(t, self.Tp)
        f1 = eps1 * np.exp(-1j * k1 * c1 * time_f)
        f2 = eps2 * np.exp(-1j * k2 * c2 * time_f)
        f3 = eps3 * np.exp(-1j * k3 * c3 * time_f)
        x1 = x-self.dx/2.0
        x2 = y-self.dy/2.0
        # x1 = X1 - self.dx / 2.0
        # x2 = X2 - self.dy / 2.0
        F1 = f1 * np.exp(1j * k1 * x1)
        F2 = f2 * np.exp(1j * k2 * x1)
        F3 = f3 * np.exp(1j * k3 * x1)
        G = np.real(np.sum([F1, F2, F3]))
        G_x = np.real(np.sum([1j * k1 * F1, 1j * k2 * F2, 1j * k3 * F3]))
        variables['x_sea_water_velocity'] = self.U0 / (np.cosh(x2/self.L)**2) + 2 * self.U0 * np.sinh(x2/self.L) / (np.cosh(x2/self.L)**3) * G
        variables['y_sea_water_velocity'] = self.U0 * self.L * (1./np.cosh(x2/self.L))**2 * G_x

        variables['land_binary_mask'] = np.zeros(x.shape)
        variables['time'] = time
        variables['x'] = x
        variables['y'] = y

        return variables