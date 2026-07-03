"""
Author: Dr. Christian Kehl
Date: 28-06-2026
"""
from datetime import datetime, timedelta
from opendrift.models.oceandrift import OceanDrift
from reader_bickley_asField import Reader
import os
import numpy as np


def compute_bounds(reader):
    reader.numx = len(reader.x)
    reader.numy = len(reader.y)
    reader.xmin, reader.xmax = reader.x.min(), reader.x.max()
    reader.ymin, reader.ymax = reader.y.min(), reader.y.max()
    reader.delta_x = np.abs(reader.x[1] - reader.x[0])
    reader.delta_y = np.abs(reader.y[1] - reader.y[0])
    return reader


o = OceanDrift(loglevel=20)
# o = OceanDrift(loglevel=0)
# o.list_configspec()
o.set_config('drift:advection_scheme', 'runge-kutta4')
o.set_config('seed:wind_drift_factor', None)
o.set_config('drift:vertical_advection', False)
o.set_config('drift:vertical_mixing', False)
o.set_config('drift:stokes_drift', False)
o.set_config('general:seafloor_action', 'lift_to_seafloor')
o.set_config('seed:seafloor', False)
o.set_config('general:use_auto_landmask', False)
o.set_config('environment:fallback:land_binary_mask', 0)

reader_bickley = Reader()
print(reader_bickley)
o.add_reader(reader_bickley)

# o.seed_elements(lon=4.85, lat=60, time=datetime(2000,1,1,0,0,0), number=240996, radius=1000)
# o.seed_cone(lon=[20000.0, 20000.0], lat=[-1750.0, 1750.0], time=reader_bickleyU.start_time, number=120498, radius=[1.0, 1.0])
# o.seed_cone(lon=[57.0, 57.0], lat=[-32.225, 32.225], time=reader_bickleyU.start_time, number=240996, radius=[1.0, 1.0])
o.seed_cone(lon=[179.0, 179.0], lat=[-60.0, 60.0], time=reader_bickley.initial_time, number=120498, radius=[1.0, 1.0])

ofpath = os.path.join("/data", "p314306", "git", "LOTS_simulation_scripts", "BickleyJet2D", "OpenDrift",
                      "bickleyjet2d_trajectories.nc")
# o.run(time_step=timedelta(hours=1), duration=timedelta(minutes=8764), time_step_output=timedelta(minutes=180), outfile=ofpath)
# o.run(time_step=timedelta(minutes=60), duration=timedelta(minutes=1440), time_step_output=timedelta(minutes=180), outfile=ofpath)
o.run(time_step=timedelta(minutes=60), duration=timedelta(days=365), time_step_output=timedelta(minutes=180), outfile=ofpath)

# o.animation(filename='animation.mp4', background=['x_sea_water_velocity', 'y_sea_water_velocity'])
# o.animation(filename='animation.mp4', background=['u_eastward', 'v_northward'])
# o.animation(filename='animation.mp4', corners=[-179.0, 179.0, -85.0, 85.0], background=['u_eastward', 'v_northward'])
# o.animation(filename='animation.mp4', corners=[-179.0, 179.0, -85.0, 85.0], background=['sea_water_speed'])
# o.animation(filename='animation.mp4', corners=[-179.0, 179.0, -85.0, 85.0], buffer=0, hide_landmask=True)
o.animation(filename='animation_full.mp4', corners=[-179.0, 179.0, -85.0, 85.0], buffer=0, hide_landmask=True)