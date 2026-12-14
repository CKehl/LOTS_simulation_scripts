# This file is a plugin for OpenDrift.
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
"""
Author: Dr. Christian Kehl
Date: 01-07-2026
Name: reader_bickley
"""

from datetime import datetime, timedelta
import numpy as np
import pyproj

from opendrift.readers.basereader import BaseReader, ContinuousReader
import logging
logger = logging.getLogger(__name__)

def isLatLonDef(param):
    result = False
    if '+proj=latlong' in param:
        result = True
    elif '-proj=latlon' in param:
        result = True
    elif '+proj=lonlat' in param:
        result = True
    elif '+proj=longlat' in param:
        result = True
    return result

class Reader(BaseReader, ContinuousReader):
    """Analytical current field with double gyre"""

    def __init__(self, initial_time=datetime(2000,1,1,0,0),
                 time_span=timedelta(days=365), time_stepsize=timedelta(hours=1),
                 xsize=480, ysize=480, zsize=1,
                 proj4='+proj=merc +x_0=20015.0859375 +y_0=0 +lon_0=0 +lat_0=0 +lat_ts=0 +units=km +a=6371.0 +b=3185.5 +no_defs'):

        self.fileName = 'bickleyjet'
        self.name = 'bickleyjet'

        self.proj4 = proj4
        # self.proj4 = '+proj=latlong'
        # self.proj4 = '+proj=latlong +ellps=WGS84 +no_defs'  # +ellps=WGS84
        # self.proj4 = '+proj=stere +x_0=20015.0859375 +lat_0=0 +lon_0=0 +lat_ts=0 +units=km +a=6371.0 +b=3185.5 +no_defs'
        self.convert_dat = isLatLonDef(self.proj4)
        self.proj = pyproj.Proj(proj4)

        self.tstepsize = time_stepsize.total_seconds()  # in hours, usually
        self.time_span = time_span.total_seconds()  # in seconds
        self.tsteps = int(round(self.time_span / self.tstepsize, 0))  # in steps

        self.xsize = xsize
        self.ysize = ysize
        self.zsize = zsize

        self.U0 = 0.06266  # km/s
        # self.U0 = 0.005  # km/s
        self.r0 = 6371.0  # km
        # self.L = 1770.0  # km
        self.L = self.r0 / 3.599435028
        self.Tp = timedelta(days=11).total_seconds()  # periodic time, in seconds
        # self.Tp = timedelta(days=31).total_seconds()  # periodic time, in seconds
        # domain size - spherical assumption

        a = 2.0 * np.pi * self.r0
        b = (np.pi * self.r0) # / 2.0
        c = 1.0

        # self.x = np.linspace(-a*0.5, a*0.5, self.xsize, dtype=np.float32) + (a/2.0)  # in km
        # self.lon = np.degrees(self.x / self.r0)  # in degree
        pi_b = np.pi - 0.01
        pi_2 = pi_b/2.0
        # self.lon = np.degrees(np.linspace(-pi_b, pi_b, self.xsize, endpoint=True, dtype=np.float32))  # in degree
        # self.x = (self.lon + np.pi) * self.r0  # in km
        # self.lon = np.degrees(np.linspace(0.01, (2.0*np.pi)-0.01, self.xsize, endpoint=True, dtype=np.float32))  # in degree
        xdeg = np.degrees(np.linspace(.0, 2.0 * np.pi, self.xsize, endpoint=True, dtype=np.float32))  # in degree
        self.x = np.radians(xdeg)
        self.x = self.x if np.all(self.x > -np.finfo(np.float32).eps) else self.x+np.pi
        self.x = self.x * self.r0  # in km
        # sys.stdout.write("lon field: {}\n".format(lon.size))

        # self.y = np.linspace(-b*0.5, b*0.5, self.ysize, dtype=np.float32)  # in km
        # self.lat = np.degrees(self.y / self.r0)  # in degree
        # self.lat = np.degrees(np.linspace(-pi_2, pi_2, self.ysize, endpoint=True, dtype=np.float32))  # in degree
        ydeg = np.degrees(np.linspace(-pi_2, pi_2, self.ysize, endpoint=True, dtype=np.float32))  # in degree
        self.y = np.radians(ydeg) * self.r0  # in km
        # sys.stdout.write("lat field: {}\n".format(lat.size))

        totime = self.time_span  # in seconds
        self.times = np.linspace(0., totime, self.tsteps, dtype=np.float64)
        # sys.stdout.write("time field: {}\n".format(times.size))
        # self.dx, self.dy = self.lon[2]-self.lon[1], self.lat[2]-self.lat[1]
        self.dx, self.dy = self.x[1] - self.x[0], self.y[1] - self.y[0]

        if self.convert_dat:
            logger.info('Using lat-lon fields and "{}" as projection key.'.format(self.proj4))
            self.x = self.lon
            self.y = self.lat
            self.dx, self.dy = self.x[1] - self.x[0], self.y[1] - self.y[0]
        logger.info("X - min: {}, max: {}, mean: {}, dx: {}".format(np.nanmin(self.x), np.nanmax(self.x), np.mean(self.x), self.dx))
        logger.info("Y - min: {}, max: {}, mean: {}, dy: {}".format(np.nanmin(self.y), np.nanmax(self.y), np.mean(self.y), self.dy))
        # logger.info("lon - min: {}, max: {}, mean: {}".format(np.nanmin(self.lon), np.nanmax(self.lon), np.mean(self.lon)))
        # logger.info("lat - min: {}, max: {}, mean: {}".format(np.nanmin(self.lat), np.nanmax(self.lat), np.mean(self.lat)))

        self.numx = len(self.x)
        self.numy = len(self.y)
        self.xmin, self.xmax = self.x.min(), self.x.max()
        self.ymin, self.ymax = self.y.min(), self.y.max()
        # self.delta_x = np.abs(self.X1[1] - self.X1[0])
        # self.delta_y = np.abs(self.X2[1] - self.X2[0])
        self.delta_x = np.abs(self.dx)
        self.delta_y = np.abs(self.dy)
        self.pixelsize = np.maximum(self.delta_x, self.delta_y)

        self.initial_time = initial_time
        self.start_time = None
        self.end_time = None
        self.time_step = None
        # self.projected = False

        # Run constructor of parent Reader class
        super(Reader, self).__init__()

    def get_variables(self, requestedVariables, time=None, x=None, y=None, z=None):
        xorg = np.array(x)
        yorg = np.array(y)
        logger.debug("x_in - min: {}, max: {}, mean: {}, size: {}".format(np.nanmin(xorg), np.nanmax(xorg), np.mean(xorg), len(xorg)))
        logger.debug("y_in - min: {}, max: {}, mean: {}, size: {}".format(np.nanmin(yorg), np.nanmax(yorg), np.mean(yorg), len(yorg)))

        requestedVariables, time, x, y, z, outside = self.check_arguments(
            requestedVariables, time, x, y, z)

        variables = {}
        k1 = 2.0 * 1 / self.r0
        k2 = 2.0 * 2 / self.r0
        k3 = 2.0 * 3 / self.r0
        eps1 = 0.075
        eps2 = 0.4
        eps3 = 0.3
        c3 = 0.461 * self.U0
        c2 = 0.205 * self.U0
        c1 = c3 + ((np.sqrt(5) - 1) / 2.) * (k2 / k1) * (c2 - c3)

        lon, lat = self.xy2lonlat(x, y)
        # X1 = np.deg2rad(x)
        X1 = np.radians(lon)
        X1 = X1 if np.all(X1 >= .0) else X1+np.pi
        X1 = X1 * self.r0
        # X2 = np.deg2rad(x) * self.r0
        X2 = np.radians(lat)
        # X2 = X2 if np.all(X2 >= .0) else X2 + np.pi
        X2 = X2 * self.r0  #  + (self.r0 / 2.0)
        logger.debug("dx: {}, dy: {}".format(self.dx, self.dy))

        logger.debug("X1 - min: {}, max: {}, mean: {}".format(np.nanmin(X1), np.nanmax(X1), np.mean(X1)))
        logger.debug("X2 - min: {}, max: {}, mean: {}".format(np.nanmin(X2), np.nanmax(X2), np.mean(X2)))
        logger.debug("lon - min: {}, max: {}, mean: {}".format(np.nanmin(lon), np.nanmax(lon), np.mean(lon)))
        logger.debug("lat - min: {}, max: {}, mean: {}".format(np.nanmin(lat), np.nanmax(lat), np.mean(lat)))

        t = (time-self.initial_time).total_seconds() if time is not None else 0
        logger.debug("TIME - t: {}, t0: {}, time: {}".format(t.total_seconds(), self.initial_time.total_seconds(), t))
        # time_f = np.fmod(t, self.Tp)
        time_f = t
        f1 = eps1 * np.exp(-1j * k1 * c1 * time_f)  # value
        f2 = eps2 * np.exp(-1j * k2 * c2 * time_f)  # value
        f3 = eps3 * np.exp(-1j * k3 * c3 * time_f)  # value
        # x1 = X1 - self.dx / 2.0
        # x2 = X2 - self.dy / 2.0
        x1 = X1
        x2 = X2
        # Sigma1 = eps1 * np.cos(k1 * (x1 - c1 * time_f))  # value
        # Sigma2 = eps2 * np.cos(k2 * (x1 - c2 * time_f))  # value
        # Sigma3 = eps3 * np.cos(k3 * (x1 - c3 * time_f))  # value
        # realSum = Sigma1 + Sigma2 + Sigma3
        F1 = f1 * np.exp(1j * k1 * x1)  # vec
        F2 = f2 * np.exp(1j * k2 * x1)  # vec
        F3 = f3 * np.exp(1j * k3 * x1)  # vec
        logger.debug("F1.shape: {} ; F2.shape: {} ; F3.shape: {}".format(F1.shape, F2.shape, F3.shape))
        G = np.real(np.sum([F1, F2, F3], axis=0))
        G_x = np.real(np.sum([1j * k1 * F1, 1j * k2 * F2, 1j * k3 * F3], axis=0))
        logger.debug("G.shape: {} ; G_x.shape: {}".format(G.shape, G_x.shape))
        # U = self.U0 / (np.cosh(x2/self.L)**2) + 2 * self.U0 * np.sinh(x2/self.L) / (np.cosh(x2/self.L)**3) * G
        U = (self.U0 / (np.cosh(x2/self.L)**2) ) +  2.0 * self.U0 * np.multiply(np.divide(np.sinh(x2/self.L), (np.cosh(x2/self.L) ** 3)), G)
        # V = self.U0 * self.L * (1.0/np.cosh(x2/self.L))**2 * G_x
        V = np.multiply(self.U0 * self.L * (1.0 / np.cosh(x2 / self.L)) ** 2, G_x)
        logger.debug("U.shape: {}, min: {}, max: {}, mean: {}".format(U.shape, np.nanmin(U), np.nanmax(U), np.mean(U)))
        logger.debug("V.shape: {}, min: {}, max: {}, mean: {}".format(V.shape, np.nanmin(V), np.nanmax(V), np.mean(V)))

        variables['land_binary_mask'] = np.zeros(x.shape, dtype=np.int32)
        variables['time'] = time
        # variables['x'] = lon
        # variables['y'] = lat
        variables['x'] = X1
        variables['y'] = X2
        variables['x_sea_water_velocity'] = U
        variables['y_sea_water_velocity'] = V
        variables['u_eastward'] = np.array(variables['x_sea_water_velocity'])
        variables['v_northward'] = np.array(variables['y_sea_water_velocity'])
        variables['eastward_sea_water_velocity'] = np.array(variables['x_sea_water_velocity'])
        variables['northward_sea_water_velocity'] = np.array(variables['y_sea_water_velocity'])

        return variables

    @property
    def variables(self) -> list[str]:
        return ['land_binary_mask',
                'x_sea_water_velocity',
                'y_sea_water_velocity',
                'u_eastward',
                'v_northward',
                'eastward_sea_water_velocity',
                'northward_sea_water_velocity']
