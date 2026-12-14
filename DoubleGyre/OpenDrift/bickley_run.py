from datetime import datetime, timedelta
from opendrift.models.oceandrift import OceanDrift
from opendrift.readers import reader_netCDF_CF_generic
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
# o.set_config('general:use_auto_landmask', False)
o.set_config('environment:fallback:land_binary_mask', 0)

# o.add_readers_from_list(['https://thredds.met.no/thredds/dodsC/fou-hi/norkystv3_800m_m00_be'])
# proj_def = '+proj=lonlat +x_0=0.0 +y_0=0.0 +lon_0=0 +lat_0=0 +lat_ts=0 +units=m +a=10007.545 +b=3500.0 +no_defs'  #  +e=0
# proj_def = '+proj=eqc +x_0=10007.545 +y_0=0 +lon_0=0 +lat_0=0 +lat_ts=0 +units=m +a=10007.545 +b=3500.0 +no_defs'  #  +e=0
proj_def = '+proj=merc +x_0=10007.545 +y_0=0 +lon_0=0 +lat_0=0 +lat_ts=0 +units=m +a=10007.545 +b=3500.0 +k_0=3.1413'  #  +e=0

# reader_bickleyU = reader_netCDF_CF_generic.Reader(filename="/projects/svcg-vis-data/hydrodynamics/BickleyJet/half-daily/field_U_*.nc", zarr_storage_options=None, name="bickleyU", proj4=proj_def, standard_name_mapping={'x': 'x', 'y': 'y', 'depthu': 'z', 'time': 'time', 'U': 'x_sea_water_velocity'}, open_mfdataset_options={'engine': 'netcdf4'})
# reader_bickleyU = reader_netCDF_CF_generic.Reader(filename="/projects/svcg-vis-data/hydrodynamics/BickleyJet/half-daily/field_U_*.nc", zarr_storage_options=None, name="bickleyU", proj4=proj_def, standard_name_mapping={'x': 'x', 'y': 'y', 'depthu': 'z', 'time': 'time', 'U': 'u_eastward'}, open_mfdataset_options={'engine': 'netcdf4'})
reader_bickleyU = reader_netCDF_CF_generic.Reader(filename="/projects/svcg-vis-data/hydrodynamics/BickleyJet/half-daily/field_U_*.nc", zarr_storage_options=None, name="bickleyU", proj4=proj_def, standard_name_mapping={'x': 'x', 'y': 'y', 'depthu': 'z', 'time': 'time', 'U': 'eastward_sea_water_velocity', 'eastward_sea_water_velocity': 'u_eastward'}, open_mfdataset_options={'engine': 'netcdf4'})

# reader_bickleyU = reader_netCDF_CF_generic.Reader(filename="/projects/svcg-vis-data/hydrodynamics/BickleyJet/half-daily/field_U_*.nc", zarr_storage_options=None, name="bickleyU", proj4=proj_def, standard_name_mapping={'longitude': 'x', 'latitude': 'y', 'depth': 'depthu', 'time': 'time', 'eastward_sea_water_velocity': 'U'}, open_mfdataset_options={'engine': 'netcdf4'})  
#  'concat_dim': 'time_counter', 'combine': 'nested'
#  'coords': 'time', 'data_vars': 'minimal', 'decode_times': True, 
reader_bickleyU = compute_bounds(reader_bickleyU)

# reader_bickleyV = reader_netCDF_CF_generic.Reader(filename="/projects/svcg-vis-data/hydrodynamics/BickleyJet/half-daily/field_V_*.nc", zarr_storage_options=None, name="bickleyV", proj4=proj_def, standard_name_mapping={'x': 'x', 'y': 'y', 'depthv': 'z', 'time': 'time','V': 'y_sea_water_velocity'}, open_mfdataset_options={'engine': 'netcdf4'})
# reader_bickleyV = reader_netCDF_CF_generic.Reader(filename="/projects/svcg-vis-data/hydrodynamics/BickleyJet/half-daily/field_V_*.nc", zarr_storage_options=None, name="bickleyV", proj4=proj_def, standard_name_mapping={'x': 'x', 'y': 'y', 'depthv': 'z', 'time': 'time','V': 'v_northward'}, open_mfdataset_options={'engine': 'netcdf4'})
reader_bickleyV = reader_netCDF_CF_generic.Reader(filename="/projects/svcg-vis-data/hydrodynamics/BickleyJet/half-daily/field_V_*.nc", zarr_storage_options=None, name="bickleyV", proj4=proj_def, standard_name_mapping={'x': 'x', 'y': 'y', 'depthv': 'z', 'time': 'time','V': 'northward_sea_water_velocity', 'northward_sea_water_velocity': 'v_northward'}, open_mfdataset_options={'engine': 'netcdf4'})

# reader_bickleyV = reader_netCDF_CF_generic.Reader(filename="/projects/svcg-vis-data/hydrodynamics/BickleyJet/half-daily/field_V_*.nc", zarr_storage_options=None, name="bickleyV", proj4=proj_def, standard_name_mapping={'longitude': 'x', 'latitude': 'y', 'depth': 'depthv', 'time': 'time','northward_sea_water_velocity': 'V'}, open_mfdataset_options={'engine': 'netcdf4'})  
#  'concat_dim': 'time_counter', 'combine': 'nested'
#  'coords': 'time', 'data_vars': 'minimal', 'decode_times': True, 
# reader_bickleyW = reader_netCDF_CF_generic.Reader(filename="/projects/svcg-vis-data/hydrodynamics/BickleyJet/half-daily/field_W_*.nc", zarr_storage_options=None, name="bickleyW", proj4=proj_def ,standard_name_mapping={'x': 'x', 'y': 'y', 'z': 'depthu', 'time': 'time_counter','upward_sea_water_velocity': ''})
reader_bickleyU = compute_bounds(reader_bickleyU)

# variables['land_binary_mask'] = np.zeros(x.shape)
o.add_reader([reader_bickleyU,reader_bickleyV])
print (reader_bickleyU)
print (reader_bickleyV)
# exit()
    
# o.seed_elements(lon=4.85, lat=60, time=datetime(2000,1,1,0,0,0), number=240996, radius=1000)
# o.seed_cone(lon=[20000.0, 20000.0], lat=[-1750.0, 1750.0], time=reader_bickleyU.start_time, number=120498, radius=[1.0, 1.0])
# o.seed_cone(lon=[57.0, 57.0], lat=[-32.225, 32.225], time=reader_bickleyU.start_time, number=240996, radius=[1.0, 1.0])
o.seed_cone(lon=[57.0, 57.0], lat=[-32.225, 32.225], time=reader_bickleyU.start_time, number=120498, radius=[1.0, 1.0])

ofpath = os.path.join("/data","p314306","git","LOTS_simulation_scripts","BickleyJet2D","OpenDrift","bickley2d_trajectories.nc")
# o.run(time_step=timedelta(hours=1), duration=timedelta(minutes=8764), time_step_output=timedelta(minutes=180), outfile=ofpath)
o.run(time_step=timedelta(minutes=60), duration=timedelta(minutes=1440), time_step_output=timedelta(minutes=180), outfile=ofpath)
# o.animation(filename='animation.mp4', background=['x_sea_water_velocity', 'y_sea_water_velocity'])
# o.animation(filename='animation.mp4', background=['u_eastward', 'v_northward'])
o.animation(filename='animation.mp4')
