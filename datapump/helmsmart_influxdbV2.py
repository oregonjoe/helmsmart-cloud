import os
import requests
import sys
import json
from itertools import groupby, islice
from datetime import datetime, timedelta
import time
from time import mktime
import boto3

import logging


# *******************************************************************
# Debug Output defines
# Comment to enable/disable
# ********************************************************************
debug_all = True
#debug_all = False



#logging.basicConfig(level=logging.INFO)
#log = logging

#The logging levels of python is arranged in the following order:
#CRITICAL
#ERROR
#WARNING
#INFO
#DEBUG
#NOTSET
#If you set the root logger level when configuring as logging.DEBUG, it will write all the logs with the levels above that.

logging.basicConfig(level=logging.DEBUG)
#logging.basicConfig(level=logging.ERROR)
#logging.basicConfig(level=logging.CRITICAL)
log = logging


from influxdb import InfluxDBClient as InfluxDBCloud
from influxdb.client import InfluxDBClientError
from influxdb.client import InfluxDBServerError

import influxdb_client, os, time
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS
from influxdb_client.rest import ApiException


from influxdb_client_3 import InfluxDBClient3, Point, WriteOptions
from influxdb_client_3.exceptions import InfluxDBWriteException, InfluxDBPartialWriteException, InfluxDB3ClientQueryException






#AWS influxdb2 long term insert
def insert_influxdbv2(deviceid, databaseprefix, mydataIDBC):

  
  aws_client = boto3.client("timestream-influxdb", region_name="us-west-2")
  
  response = aws_client.list_db_instances()
  for db in response.get("items", []):
      print(f"Name: {db['name']} | Status: {db['status']} | Endpoint: {db.get('endpoint')}")
  


  try:


    #dbc = InfluxDBCloud(IFDBhost, IFDBport, IFDBusername, AWSIFDBpassword, AWSIFDBdatabase,  ssl=True)
    #write_client = influxdb_client.InfluxDBClient(url=url, token=token, org=org)
    #client = InfluxDBCloud(host=url, token=token, database=bucket, org=org)
    if debug_all: log.info('insert_aws_influxdb2:  InfluxDB write device=%s  points = %s', deviceid, len(mydataIDBC))
    #if debug_all: log.info('insert_aws_influxdb2:  InfluxDB write device=%s  points = %s', deviceid, mydataIDBC)
    #db.write_points_with_precision(mydata, time_precision='ms')


    #Add count of number of records written to local status
    #mydataIDBC.append(convert_influxdbcloud_json(record[TIMESTAMP], int(len(mydataIDBC)),   'deviceid:' + deviceid + '.sensor:helmsmartstat.source:FF.instance:0.type:NULL.parameter:write_records.HelmSmart'   ) )         

    """
    #Add count of number of records written to global status
    ts = int(time.time()) * 1000
    #if debug_all: log.info('insert_influxdb_cloud: convert_influxdbcloud_json ts %s:  ', ts)
  
    myjsonkeys = { 'deviceid': device}
    #if debug_all: log.info('freeboard: convert_influxdbcloud_json myjsonkeys %s:  ', myjsonkeys)
    
      
    values = {'records':len(mydataIDBC)}
    measurement = 'HelmSmartDB'
    #if debug_all: log.info('insert_influxdb_cloud: convert_influxdbcloud_json values %s:  ', values)
    
    ifluxjson ={"measurement":measurement, "time": ts, "tags":myjsonkeys, "fields": values}
    mydataI
    DBC.append(ifluxjson)
    """
    points=[]
    bucket=os.environ.get(databaseprefix + '_Bucket')
    #bucket="pushsmart2"


    IFDBCURL = os.environ.get(databaseprefix + '_URL')
    IFDBCOrg = os.environ.get(databaseprefix + '_Org')
    IFDBCToken = os.environ.get(databaseprefix + '_Token')
    IFDBCBucket = os.environ.get(databaseprefix + '_Bucket')
	
    with  influxdb_client.InfluxDBClient(url=IFDBCURL, token=IFDBCToken, org=IFDBCOrg, debug=False) as client:
    
      #write_api = client.write_api(write_options=SYNCHRONOUS)
      write_api = client.write_api(write_options=SYNCHRONOUS)


      """
      # You can still pass a dictionary structure similar to v1 write_points()
      point_dict = {
          "measurement": "cpu_load_short",
          "tags": {"host": "server01"},
          "fields": {"value": 0.64},
          "time": "2026-12-25T17:00:00Z"
      }
      """
      """      
      for value in range(5):
        point = (
          Point("measurement1")
          .tag("tagname1", "tagvalue1")
          .field("field1", value)
        )
        
        points.append(point)
        #write_api.write(bucket=bucket, org="ChetcoDigital", record=point)
        time.sleep(1) # separate points by 1 second
      """
      """
      point = (
          Point("sensor_metrics")
          .tag("region", "us-west-2")
          .field("cpu_utilization", 64.5)
      )
      """

      """
      records = [
          {
              "measurement": "HS_552376721143",
              "tags": {'deviceid': '552376721143', 'sensor': 'sytem_time', 'instance': '0', 'type': 'SeaSmart RTC', 'parameter': 'days'},
              "fields":{'days': 20812.0, 'source': '82',
              "time": datetime.now(timezone.utc)
          },
          {
              "measurement": "HS_552376721143",
              "tags": {'deviceid': '552376721143', 'sensor': 'sytem_time', 'instance': '0', 'type': 'SeaSmart RTC', 'parameter': 'ms'},
              "fields": {"value": 24.1},
              "time": datetime.now(timezone.utc)
          }
      ]
      """
      
        
      if debug_all: log.info('insert_aws_influxdb2: convert_influxdbcloud_json tagpairs length %s:  ', len(mydataIDBC))
      #write_api.write(bucket=bucket, record=point)
      write_api.write(bucket=bucket, org="ChetcoDigital", record=mydataIDBC, write_precision=WritePrecision.MS)
      #write_api.write(bucket=bucket, org="ChetcoDigital", record=point)
      #write_client.write(database=database, record=points) 
      #dbc.write_points(mydataIDBC, time_precision='ms')

      if debug_all: log.info("insert_aws_influxdb2: write_points influxDB! %s", deviceid)

      #write_api.flush()
      #write_api.close()
      """        
      # 2. Query Data (using Flux)
      query_api = client.query_api()
      #query = f'from(bucket: "{bucket}") |> range(start: -1h)'
      query = f'from(bucket: "{bucket}") |> range(start: 0)'
      tables = query_api.query(query, org=org)

      if debug_all: log.info("insert_aws_influxdb2: query_points tables! %s", tables)
      for table in tables:
        if debug_all: log.info("insert_aws_influxdb2: query_points table! %s", table)
      """
    
  #except influxdb.InfluxDBClientError as e:   
  except InfluxDBClientError as e:

    if debug_all: log.error('insert_aws_influxdb2: InfluxDBServerError error in InfluxDB-Cloud write %s:  ' % str(e))

  except InfluxDBServerError as e:
    if debug_all: log.info('insert_aws_influxdb2:  InfluxDB write device=%s  points = %s', deviceid, len(mydataIDBC))
    if debug_all: log.info('insert_aws_influxdb2: inFlux error in InfluxDBServer write %s:  ' % str(e))    
    if debug_all: log.error('insert_aws_influxdb2: inFlux error in InfluxDBServer write %s:  ' % str(e))
    pass


  except ApiException as e:
      print(f"HTTP Status: {e.status}")
      print(f"Reason: {e.reason}")
      print(f"Body: {e.body}")
    
  except TypeError as e:
    if debug_all: log.error('insert_aws_influxdb2: TypeError in InfluxDB write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all: log.error('insert_aws_influxdb2: TypeError in InfluxDB write %s:  ' % str(e))
    
  except KeyError as e:
    if debug_all: log.error('insert_aws_influxdb2: KeyError in InfluxDB write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all: log.error('insert_aws_influxdb2: KeyError in InfluxDB write %s:  ' % str(e))

  except NameError as e:
    if debug_all: log.error('insert_aws_influxdb2: NameError in InfluxDB write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all: log.error('insert_aws_influxdb2: NameError in InfluxDB write %s:  ' % str(e))   
    
  except AttributeError as e:
    if debug_all: log.error('insert_aws_influxdb2: AttributeError in InfluxDB write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all: log.error('insert_aws_influxdb2: AttributeError in InfluxDB write %s:  ' % str(e))
    
  except:
    if debug_all: log.error('insert_aws_influxdb2: Error in InfluxDB write %s:  ', deviceid)
    e = sys.exc_info()[0]
    if debug_all: log.error("Error: %s" % e)
    
  if debug_all: log.info("inserted into insert_aws_influxdb2! %s", deviceid)            


def query_influxdbv2_environmental(databaseprefix, deviceid, mode,  Instance, startepoch, endepoch, resolution):

    log.info('query_influxdbv2_environmental: deviceid %s:  databaseprefix %s ', deviceid, databaseprefix)

    measurement = "HelmSmart"
    measurement = 'HS_' + str(deviceid)
    

    IFDBhost = os.environ.get(databaseprefix +  '_URL')
    IFDBCOrg = os.environ.get(databaseprefix + '_Org')
    IFDBCToken = os.environ.get(databaseprefix +'_Token')
    IFDBCBucket = os.environ.get(databaseprefix + '_Bucket')
   


    query = ('from(bucket: "{}") '
      '|> range(start: {}, stop: {}) '
      '|> filter(fn: (r) => r._measurement == "{}") '
      '|> filter(fn: (r) => r.deviceid == "{}") '
      '|> filter(fn: (r) => r.sensor == "environmental_data") '
      '|> filter(fn: (r) => r.instance == "{}") '
      '|> filter(fn: (r) => r.type == "Outside Temperature" or r.type == "Outside Humidity") '
      '|> filter(fn: (r) =>  '
      '    r._field == "temperature" or  '
      '    r._field == "atmospheric_pressure" or  '
      '    r._field == "humidity" or  '
      '    r._field == "altitude" '
      ') '
      '|> group(columns: ["_field"]) '
      '|> aggregateWindow(every: {}s, fn: {}, createEmpty: true) '
      '|> pivot(rowKey: ["_time"], columnKey: ["_field"], valueColumn: "_value") '
      '|> yield(name: "{}") ') \
        .format( IFDBCBucket, startepoch, endepoch, measurement, deviceid, Instance, resolution, mode , mode)

  
    log.info("inFluxDB2_environmental data V2 Query %s", query)
 

    log.info("query_influxdbv2_environmental data Query %s", query)

    with  influxdb_client.InfluxDBClient(url=IFDBhost, token=IFDBCToken, org=IFDBCOrg, debug=False) as client:

      query_api = client.query_api()
      #query = f'from(bucket: "pushsmart") |> range(start: -1h)  |> filter(fn: (r) => r["_measurement"] == "HS_001EC010AD69") |> filter(fn: (r) => r["sensor"] == "temperature_data") |> filter(fn: (r) => r["_field"] == "air_temperature") |> aggregateWindow(every: 5m, fn: mean, createEmpty: false) |> yield(name: "mean_temp")'

      log.info("inFluxDB2_environmental query_api Query %s", query)


      try:
        response = query_api.query(query, org=IFDBCOrg)
        
      except TypeError as e:
          log.info('query_influxdbv2_environmental: Type Error in InfluxDB mydata append %s:  ', response)
          log.info('query_influxdbv2_environmental: Type Error in InfluxDB mydata append %s:  ' % str(e))
              
      except KeyError as e:
          log.info('query_influxdbv2_environmental: Key Error in InfluxDB mydata append %s:  ', response)
          log.info('query_influxdbv2_environmental: Key Error in InfluxDB mydata append %s:  ' % str(e))

      except NameError as e:
          log.info('query_influxdbv2_environmental: Name Error in InfluxDB mydata append %s:  ', response)
          log.info('query_influxdbv2_environmental: Name Error in InfluxDB mydata append %s:  ' % str(e))
              
      except IndexError as e:
          log.info('query_influxdbv2_environmental: Index error in InfluxDB mydata append %s:  ', response)
          log.info('query_influxdbv2_environmental: Index Error in InfluxDB mydata append %s:  ' % str(e))  

      except ValueError as e:
        #log.info('freeboard: Index error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv2_environmental: Value Error in InfluxDB  %s:  ' % str(e))

      except AttributeError as e:
        #log.info('freeboard: Index error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv2_environmental: AttributeError in InfluxDB  %s:  ' % str(e))     

      except InfluxDBClientError as e:
        log.info('query_influxdbv2_environmental: Exception Error in InfluxDB  %s:  ' % str(e))
              
      except:
          log.info('query_influxdbv2_environmental: Error in InfluxDB mydata append %s:', response)
          e = sys.exc_info()[0]
          log.info("query_influxdbv2_environmental: Error: %s" % e)
          pass

    if response is None:
        log.info('query_influxdbv2_environmental: InfluxDB Query has no data ')
        return []
      

    if not response:
        log.info('query_influxdbv1_environmental: InfluxDB Query has no data ')
        return []

    log.info('query_influxdbv2_environmental:  InfluxDB-Cloud response  %s:', response)
    

    points = [record.values for table in response for record in table.records]

    #log.info('query_influxdbv2_environmental:  InfluxDB-Cloud points  %s:', points)          

    return points
	

def query_influxdbv2_winddata(databaseprefix, deviceid, mode,  Instance, startepoch, endepoch, resolution):

    log.info('query_influxdbv2_winddata: deviceid %s:  databaseprefix %s ', deviceid, databaseprefix)

    measurement = "HelmSmart"
    measurement = 'HS_' + str(deviceid)
    

    IFDBhost = os.environ.get(databaseprefix +  '_URL')
    IFDBCOrg = os.environ.get(databaseprefix + '_Org')
    IFDBCToken = os.environ.get(databaseprefix +'_Token')
    IFDBCBucket = os.environ.get(databaseprefix + '_Bucket')
   


    query = ('from(bucket: "{}") '
      '|> range(start: {}, stop: {}) '
      '|> filter(fn: (r) => r._measurement == "{}") '
      '|> filter(fn: (r) => r.deviceid == "{}") '
      '|> filter(fn: (r) => r.sensor == "wind_data") '
      '|> filter(fn: (r) => r.instance == "{}") '
      '|> filter(fn: (r) => r.type == "Apparent Wind" or r.type == "TWIND True North") '
      '|> filter(fn: (r) =>  '
      '    r._field == "wind_direction" or  '
      '    r._field == "wind_speed" or  '
      '    r._field == "wind_gusts" '
      ') '
      '|> group(columns: ["_field"]) '
      '|> aggregateWindow(every: {}s, fn: {}, createEmpty: true) '
      '|> pivot(rowKey: ["_time"], columnKey: ["_field"], valueColumn: "_value") '
      '|> yield(name: "{}") ') \
        .format( IFDBCBucket, startepoch, endepoch, measurement, deviceid, Instance, resolution, mode , mode)

  
    log.info("query_influxdbv2_winddata data V2 Query %s", query)
 

    log.info("query_influxdbv2_winddata data Query %s", query)

    with  influxdb_client.InfluxDBClient(url=IFDBhost, token=IFDBCToken, org=IFDBCOrg, debug=False) as client:

      query_api = client.query_api()
      #query = f'from(bucket: "pushsmart") |> range(start: -1h)  |> filter(fn: (r) => r["_measurement"] == "HS_001EC010AD69") |> filter(fn: (r) => r["sensor"] == "temperature_data") |> filter(fn: (r) => r["_field"] == "air_temperature") |> aggregateWindow(every: 5m, fn: mean, createEmpty: false) |> yield(name: "mean_temp")'

      log.info("query_influxdbv2_winddata query_api Query %s", query)


      try:
        response = query_api.query(query, org=IFDBCOrg)
        
      except TypeError as e:
          log.info('query_influxdbv2_winddata: Type Error in InfluxDB mydata append %s:  ', response)
          log.info('query_influxdbv2_winddata: Type Error in InfluxDB mydata append %s:  ' % str(e))
              
      except KeyError as e:
          log.info('query_influxdbv2_winddata: Key Error in InfluxDB mydata append %s:  ', response)
          log.info('query_influxdbv2_winddata: Key Error in InfluxDB mydata append %s:  ' % str(e))

      except NameError as e:
          log.info('query_influxdbv2_winddata: Name Error in InfluxDB mydata append %s:  ', response)
          log.info('query_influxdbv2_winddata: Name Error in InfluxDB mydata append %s:  ' % str(e))
              
      except IndexError as e:
          log.info('query_influxdbv2_winddata: Index error in InfluxDB mydata append %s:  ', response)
          log.info('query_influxdbv2_winddata: Index Error in InfluxDB mydata append %s:  ' % str(e))  

      except ValueError as e:
        #log.info('freeboard: Index error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv2_winddata: Value Error in InfluxDB  %s:  ' % str(e))

      except AttributeError as e:
        #log.info('freeboard: Index error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv2_winddata: AttributeError in InfluxDB  %s:  ' % str(e))     

      except InfluxDBClientError as e:
        log.info('query_influxdbv2_winddata: Exception Error in InfluxDB  %s:  ' % str(e))
              
      except:
          log.info('query_influxdbv2_winddata: Error in InfluxDB mydata append %s:', response)
          e = sys.exc_info()[0]
          log.info("query_influxdbv2_winddata: Error: %s" % e)
          pass

    if response is None:
        log.info('query_influxdbv2_environmental: InfluxDB Query has no data ')
        return []
      

    if not response:
        log.info('query_influxdbv2_winddata: InfluxDB Query has no data ')
        return []

    log.info('query_influxdbv2_winddata:  InfluxDB-Cloud response  %s:', response)
    

    points = [record.values for table in response for record in table.records]

    #log.info('query_influxdbv2_winddata:  InfluxDB-Cloud points  %s:', points)          

    return points

def query_influxdbv2_location(databaseprefix, deviceid, mode,  posttype, startepoch, endepoch, resolution):

    log.info('query_influxdbv2_location: deviceid %s:  databaseprefix %s ', deviceid, databaseprefix)

    measurement = "HelmSmart"
    measurement = 'HS_' + str(deviceid)
    

    IFDBhost = os.environ.get(databaseprefix +  '_URL')
    IFDBCOrg = os.environ.get(databaseprefix + '_Org')
    IFDBCToken = os.environ.get(databaseprefix +'_Token')
    IFDBCBucket = os.environ.get(databaseprefix + '_Bucket')
   


    query = ('from(bucket: "{}") '
      '|> range(start: {}, stop: {}) '
      '|> filter(fn: (r) => r._measurement == "{}") '
      '|> filter(fn: (r) => r.deviceid == "{}") '
      '|> filter(fn: (r) => r.sensor == "position_rapid") '
      '|> filter(fn: (r) => r.type == "{}") '
      '|> filter(fn: (r) =>  '
      '    r._field == "lat" or  '
      '    r._field == "lng" or  '
      '    r._field == "siv" '
      ') '
      '|> group(columns: ["_field"]) '
      '|> aggregateWindow(every: {}s, fn: {}, createEmpty: true) '
      '|> pivot(rowKey: ["_time"], columnKey: ["_field"], valueColumn: "_value") '
      '|> yield(name: "{}") ') \
        .format( IFDBCBucket, startepoch, endepoch, measurement, deviceid, posttype, resolution, mode , mode)


    with  influxdb_client.InfluxDBClient(url=IFDBhost, token=IFDBCToken, org=IFDBCOrg, debug=False) as client:

      query_api = client.query_api()
      #query = f'from(bucket: "pushsmart") |> range(start: -1h)  |> filter(fn: (r) => r["_measurement"] == "HS_001EC010AD69") |> filter(fn: (r) => r["sensor"] == "temperature_data") |> filter(fn: (r) => r["_field"] == "air_temperature") |> aggregateWindow(every: 5m, fn: mean, createEmpty: false) |> yield(name: "mean_temp")'

      log.info("query_influxdbv2_location query_api Query %s", query)


      try:
        response = query_api.query(query, org=IFDBCOrg)
        
      except TypeError as e:
          log.info('query_influxdbv2_location: Type Error in InfluxDB mydata append %s:  ', response)
          log.info('query_influxdbv2_location: Type Error in InfluxDB mydata append %s:  ' % str(e))
              
      except KeyError as e:
          log.info('query_influxdbv2_location: Key Error in InfluxDB mydata append %s:  ', response)
          log.info('query_influxdbv2_location: Key Error in InfluxDB mydata append %s:  ' % str(e))

      except NameError as e:
          log.info('query_influxdbv2_location: Name Error in InfluxDB mydata append %s:  ', response)
          log.info('query_influxdbv2_location: Name Error in InfluxDB mydata append %s:  ' % str(e))
              
      except IndexError as e:
          log.info('query_influxdbv2_location: Index error in InfluxDB mydata append %s:  ', response)
          log.info('query_influxdbv2_location: Index Error in InfluxDB mydata append %s:  ' % str(e))  

      except ValueError as e:
        #log.info('freeboard: Index error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv2_winddata: Value Error in InfluxDB  %s:  ' % str(e))

      except AttributeError as e:
        #log.info('freeboard: Index error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv2_location: AttributeError in InfluxDB  %s:  ' % str(e))     

      except InfluxDBClientError as e:
        log.info('query_influxdbv2_location: Exception Error in InfluxDB  %s:  ' % str(e))
              
      except:
          log.info('query_influxdbv2_location: Error in InfluxDB mydata append %s:', response)
          e = sys.exc_info()[0]
          log.info("query_influxdbv2_location: Error: %s" % e)
          pass

    if response is None:
        log.info('query_influxdbv2_location: InfluxDB Query has no data ')
        return []
      

    if not response:
        log.info('query_influxdbv2_location: InfluxDB Query has no data ')
        return []

    log.info('query_influxdbv2_location:  InfluxDB-Cloud response  %s:', response)
    

    points = [record.values for table in response for record in table.records]

    #log.info('query_influxdbv2_location:  InfluxDB-Cloud points  %s:', points)          

    return points
	
	
