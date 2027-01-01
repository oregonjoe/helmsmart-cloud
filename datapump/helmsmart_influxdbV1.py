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

#022225 JLB added to convert PushSmart record to influxdb-cloud JSON
def convert_influxdb_cloud_tcpjson(psvalue,  deviceid):
  ifluxjson ={}
  
  try:

    PGN = "000000"
    #mydtt = datetime.strptime(mytime, "%Y-%m-%d %H:%M:%S")

    #dtt = mytime.timetuple()
    #ts = int(mktime(dtt) * 1000)
    ps_tms = int(time.time() * 1000)
 
    """
    cols = []
    cols.append('time')
    cols.append('psvalue')

    
    vals = []
    vals.append(ts)
    vals.append(value)
    ifluxjson ={"points": [vals], "name":key, "columns": cols}
    """
    #key = 'deviceid:{}.sensor:tcp.source:0.instance:0.type:pushsmart.parameter:raw.HelmSmart'.format(deviceid)
    value = psvalue.strip("b\'")
    valuepairs = value.split(",")
    # check if we have proper formatted pushsmart string
    if len(valuepairs) != 5:
      return {}
    
    elif valuepairs[0] != '$PCDIN':
      return {}

    #Check PGN length is correct
    elif len(valuepairs[1]) != 6:
      return {}

    #check if timestamp length is correct
    elif len(valuepairs[2]) != 8:
      return {}

    #check if source length is correct
    elif len(valuepairs[3]) != 2:
      return {}
    
    #check if payload is terminated with * checksum
    elif len(valuepairs[4]) < 8:    
      return {}

    #check if payload is terminated with * checksum
    elif (valuepairs[4][len(valuepairs[4])-3] != '*') and (valuepairs[4][len(valuepairs[4])-4] != '*'):
      return {}
      
    # all good fields so go ahead and set values and timestamp
    else:
      ps_tms = seasmart_timestamp(valuepairs[2])


    """  
    #Example KEY
    #key = 'deviceid:{}.sensor:tcp.source:0.instance:0.type:pushsmart.parameter:raw.HelmSmart'.format(deviceid)
    tagpairs = key.split(".")
    if debug_all: log.info('freeboard: convert_influxdbcloud_json tagpairs %s:  ', tagpairs)

    myjsonkeys={}

    tag0 = tagpairs[0].split(":")
    tag1 = tagpairs[1].split(":")
    tag2 = tagpairs[2].split(":")
    tag3 = tagpairs[3].split(":")
    tag4 = tagpairs[4].split(":")
    tag5 = tagpairs[5].split(":")
    
    """
    #"deviceid:001EC010AD69.sensor:environmental_data.source:0.instance:0.type:Outside_Temperature.parameter:temperature.HelmSmart"
    #myjsonkeys = { 'deviceid':tag0[1], 'sensor':tag1[1], 'source':tag2[1], 'instance':tag3[1], 'type':tag4[1], 'parameter':tag5[1]}
    #myjsonkeys = { 'deviceid':tag0[1], 'sensor':tag1[1], 'source':tag2[1], 'instance':tag3[1], 'type':PGN, 'parameter':'raw'}
    #if debug_all: log.info('freeboard: convert_influxdbcloud_json myjsonkeys %s:  ', myjsonkeys)

    #values = {'value':value}
    #values = {tag5[1]:value}
    measurement = 'HS_'+str(deviceid)+'_psraw'
    #ifluxjson ={"measurement":tagpairs[6], "time": ts, "tags":myjsonkeys, "fields": values}
    #ifluxjson ={"measurement":measurement, "time": ts, "tags":myjsonkeys, "fields": values}
    ifluxjson ={"measurement":measurement, "time":ps_tms*1000000,  'deviceid':deviceid, 'source':valuepairs[3], "raw": value}
    if debug_all: log.info('freeboard: convert_influxdbcloud_json %s:  ', ifluxjson)


    return ifluxjson

  except AttributeError as e:
    if debug_all: log.info('Sync: AttributeError in convert_influxdb_cloud_tcpjson %s:  ', mytime)
    #e = sys.exc_info()[0]

    if debug_all: log.info('Sync: AttributeError in convert_influxdb_cloud_tcpjson %s:  ' % str(e))
    
  except TypeError as e:
    if debug_all: log.info('Sync: TypeError in convert_influxdb_cloud_tcpjson %s:  ', mytime)
    #e = sys.exc_info()[0]

    if debug_all: log.info('Sync: TypeError in convert_influxdb_cloud_tcpjson %s:  ' % str(e))
    
  except NameError as e:
    if debug_all: log.info('Sync: NameError in convert_influxdb_cloud_tcpjson %s:  ', mytime)
    #e = sys.exc_info()[0]

    if debug_all: log.info('Sync: NameError in convert_influxdb_cloud_tcpjson %s:  ' % str(e))
    
  except:
    if debug_all: log.info('Sync: Error convert_influxdb_cloud_tcpjson %s:', mytime)

    e = sys.exc_info()[0]
    if debug_all: log.info("Sync.py Error in convert_influxdb_cloud_tcpjson: %s" % e)




#022025 JLB added influxdb Cloud insert test
def insert_influxdbCloud_TCPseries(deviceid, message):
  if debug_all_influxdb: log.info("start of insert_influxdbCloud_TCPseries insert...")

  try:
    
    IFDBCToken = os.environ.get('InfluxDBCloudToken')
    IFDBCOrg = os.environ.get('InfluxDBCloudOrg')
    IFDBCBucket = os.environ.get('InfluxDBCloudBucket')
    IFDBCURL = os.environ.get('InfluxDBCloudURL')

    IFDBhost = os.environ.get('IFDBhost')
    IFDBport = os.environ.get('IFDBport')
    IFDBusername = os.environ.get('IFDBusername')
    IFDBpassword = os.environ.get('IFDBpassword')
    IFDBdatabase = os.environ.get('IFDBdatabase')
    database="PushSmart_TCP"
    
    #shim = Shim(host, port, username, password, database)
    #db = influxdb.InfluxDBClient(host, port, username, password, database)
    #dbc = InfluxDBCloud(IFDBhost, IFDBport, IFDBusername, IFDBpassword, IFDBdatabase,  ssl=True)

    #dbc = InfluxDBCloud(url=IFDBCURL, token=IFDBCToken)
    client = InfluxDBClient3(host=IFDBCURL, token=IFDBCToken, org=IFDBCOrg)

    #write_api = client.write_api(write_options=SYNCHRONOUS)
    #write_options=SYNCHRONOUS
    #tcpmessages = message.split("\r\n")
    tcpmessages = message.split("\\r\\n")

    if debug_all: log.info("insert_influxdbCloud_TCPseries tcpmessages %s : %s", len(tcpmessages), tcpmessages)


    key = 'deviceid:{}.sensor:tcp.source:0.instance:0.type:pushsmart.parameter:raw.HelmSmart'.format(deviceid)
    
    influxdata = []
    for record in tcpmessages:
      
      #influxdata_record = convert_influxdb_cloud_tcpjson(record,  key)
      influxdata_record = convert_influxdb_cloud_tcpjson(record,  deviceid)
       
      if influxdata_record != {}:
        influxdata.append(influxdata_record)

    if debug_all: log.info("insert_influxdbCloud_TCPseries influxdata %s:", influxdata)

    """
    data = {
      "point1": {
        "deviceid": "001EC010AD69",
        "source": "82",
        "raw": "$PCDIN,01FD09,E7K6OT0A,82,FF410001A555FFFF*45",
        "time": 1740099837
      },
      "point2": {
        "deviceid": "001EC010AD69",
        "source": "82",
        "raw": "$PCDIN,01FD07,E7K6OT05,82,FF41A76CA5550504*3C",
        "time": 1740099838
      },
      "point3": {
        "deviceid": "001EC010AD69",
        "source": "82",
        "raw": "$PCDIN,01FD06,E7K6OT04,82,FFFFFFA76C0504FF*4D",
        "time": 1740099839
      },
      "point4": {
        "deviceid": "001EC010AD69",
        "source": "82",
        "raw": "$PCDIN,01FD02,E7K6OT03,82,FF240051B2F8FFFF*40",
        "time": 1740099840
      },
    }
    """


    data = {
      "point1": {
        "deviceid": "001EC010AD69",
        "source": "82",
        "raw": "$PCDIN,01FD09,E7K6OT0A,82,FF410001A555FFFF*45",
      },
      "point2": {
        "deviceid": "001EC010AD69",
        "source": "82",
        "raw": "$PCDIN,01FD07,E7K6OT05,82,FF41A76CA5550504*3C",
      },
      "point3": {
        "deviceid": "001EC010AD69",
        "source": "82",
        "raw": "$PCDIN,01FD06,E7K6OT04,82,FFFFFFA76C0504FF*4D",
      },
      "point4": {
        "deviceid": "001EC010AD69",
        "source": "82",
        "raw": "$PCDIN,01FD02,E7K6OT03,82,FF240051B2F8FFFF*40",
      },
    }

    """
    for key in data:
      point = (
        Point("HS_001EC010AD69_raw")
        .tag("deviceid", data[key]["deviceid"])
        .tag("source", data[key]["source"])
        .field(data[key]["source"], data[key]["raw"])
      )
    """
    """    
    for key in data:
      point = (
        Point("HS_001EC010AD69_psraw")
        .tag("deviceid", data[key]["deviceid"])
        .tag("source", data[key]["source"])
        .field("psraw", data[key]["raw"])
        .time(data[key]["time"])
      )
    """
    #if debug_all_influxdb: log.info("insert_influxdbCloud_TCPseries data %s:", data)
    """        
    for key in data:
      point = (
        Point("HS_001EC010AD69_psraw")
        .tag("deviceid", data[key]["deviceid"])
        .tag("source", data[key]["source"])
        .field("psraw", data[key]["raw"])
      )
    """
 
    for key in influxdata:
      point = (
        Point(key['measurement'])
        .tag("deviceid", key["deviceid"])
        .tag("source", key["source"])
        .field("psraw", key["raw"])
        .time(key["time"])
      )

      if debug_all_influxdb: log.info("insert_influxdbCloud_TCPseries point %s", point)    
      #client.write(database=database, write_precision="s", record=point)
      #client.write(database=database, record=point, write_precision="s")
      #client.write(database=database, record=point, write_precision='ms')
      # seems to be a big problem in specifiying a time percision other then nsec
      #client.write(database=database, record=point, write_precision="ms")     
      #client.write(database=database, record=point) 

    #client.write(database=database, record=point)

    #client = InfluxDBClient(url=IFDBCURL, token=IFDBCToken)  

    client.close()
    
#  except influxdb_client_3.InfluxDBError as e:
#    if debug_all_influxdb: log.info('Sync: inFlux error in insert_influxdbCloud_TCPseries write %s:  ' % str(e))
    
  except TypeError as e:
    if debug_all_influxdb: log.info('Sync: TypeError in insert_influxdbCloud_TCPseries write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all_influxdb: log.info('Sync: TypeError in insert_influxdbCloud_TCPseries write %s:  ' % str(e))
    
  except KeyError as e:
    if debug_all_influxdb: log.info('Sync: KeyError in insert_influxdbCloud_TCPseries write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all_influxdb: log.info('Sync: KeyError in insert_influxdbCloud_TCPseries write %s:  ' % str(e))   

  except NameError as e:
    if debug_all_influxdb: log.info('Sync: NameError in insert_influxdbCloud_TCPseries write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all_influxdb: log.info('Sync: NameError in insert_influxdbCloud_TCPseries write %s:  ' % str(e))   

  except ValueError as e:
    if debug_all_influxdb: log.info('Sync: ValueError in insert_influxdbCloud_TCPseries write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all_influxdb: log.info('Sync: ValueError in insert_influxdbCloud_TCPseries write %s:  ' % str(e))



  except:
    if debug_all_influxdb: log.info('Sync: Error in insert_influxdbCloud_TCPseries write %s:  ', deviceid)
    e = sys.exc_info()[0]
    if debug_all_influxdb: log.info("Error: %s" % e)
    
  if debug_all_influxdb: log.info("inserted into insert_influxdbCloud_TCPseries!")



  
#101414 JLB added influxdb insert test
def insert_influxdb_TCPseries(deviceid, message):
  if debug_all: log.info("start of influxdb_TCPseries insert...")
  """
  host = 'pinheads-wedontneedroads-1.c.influxdb.com' 
  port = 8086
  username = 'root'
  password = 'c73d5a8b1b07d17b'
  database = 'pushsmart'
  database = 'pushsmart-final'
  key = 'deviceid:{}.sensor:tcp.source:0.instance:0.type:pushsmart.parameter:raw.HelmSmart'.format(deviceid)
  

  db = InfluxDBClient(host, port, username, password, database)
  """
  
  #IFDBhost = 'hilldale-670d9ee3.influxcloud.net' 
  #IFDBport = 8086
  #IFDBusername = 'helmsmart'
  #IFDBpassword = 'Salm0n16'
  #IFDBdatabase = 'pushsmart-raw'

  IFDBhost = os.environ.get('IFDBhost')
  IFDBport = os.environ.get('IFDBport')
  IFDBusername = os.environ.get('IFDBusername')
  IFDBpassword = os.environ.get('IFDBpassword')
  IFDBdatabase = os.environ.get('IFDBdatabase')
  
  
  #shim = Shim(host, port, username, password, database)
  #db = influxdb.InfluxDBClient(host, port, username, password, database)
  dbc = InfluxDBCloud(IFDBhost, IFDBport, IFDBusername, IFDBpassword, IFDBdatabase,  ssl=True)
  
  key = 'deviceid:{}.sensor:tcp.source:0.instance:0.type:pushsmart.parameter:raw.HelmSmart'.format(deviceid)
  
  tcpmessages = message.split("\r\n")

  influxdata = []
  for record in tcpmessages:
    
    influxdata_record = convert_influxdb_cloud_tcpjson(record,  key)
    
    if influxdata_record != {}:
      influxdata.append(influxdata_record)

  #if debug_all: log.info("influxdb_TCPseries:%s", influxdata )
  
  try:
    #if debug_all: log.info('Sync:  InfluxDB write points ')
    if debug_all: log.info('Sync:  InfluxDB write TCP points %s',deviceid)
    #if debug_all: log.info('Sync:  InfluxDB write %s:  ', mydata)
    #db.write_points_with_precision(influxdata, time_precision='ms')
    #dbc.write_points(influxdata, time_precision='ms')
    
    log.info('Sync:  InfluxDB RAW TCP write points %s', len(influxdata))
    
  except InfluxDBClientError as e:
    if debug_all: log.info('Sync: inFlux error in influxdb_TCPseries write %s:  ' % str(e))
    
  except TypeError as e:
    if debug_all: log.info('Sync: TypeError in influxdb_TCPseries write %s:  ', influxdata)
    #e = sys.exc_info()[0]

    if debug_all: log.info('Sync: TypeError in influxdb_TCPseries write %s:  ' % str(e))
    
  except KeyError as e:
    if debug_all: log.info('Sync: KeyError in influxdb_TCPseries write %s:  ', influxdata)
    #e = sys.exc_info()[0]

    if debug_all: log.info('Sync: KeyError in influxdb_TCPseries write %s:  ' % str(e))   
    
  except:
    if debug_all: log.info('Sync: Error in influxdb_TCPseries write %s:  ', influxdata)
    e = sys.exc_info()[0]
    if debug_all: log.info("Error: %s" % e)
    
  if debug_all: log.info("inserted into influxdb_TCPseries!")    
      



#legacy influxdb long term insert
def insert_influxdbv1(deviceid, databaseprefix, mydataIDBC):


  if debug_all: log.info('insert_influxdbv1: device=%s databaseprefix %s points = %s', deviceid, databaseprefix, len(mydataIDBC))

  try:

    IFDBhost = os.environ.get(databaseprefix + '_URL')
    IFDBport = os.environ.get(databaseprefix + '_Port')
    IFDBusername = os.environ.get(databaseprefix + '_Org')
    IFDBpassword = os.environ.get(databaseprefix + '_Token')
    IFDBdatabase = os.environ.get(databaseprefix + '_Bucket')
    

    dbc = InfluxDBCloud(IFDBhost, IFDBport, IFDBusername, IFDBpassword, IFDBdatabase,  ssl=True)
    if debug_all: log.info('insert_influxdbv1:  InfluxDB write device=%s  points = %s', deviceid, len(mydataIDBC))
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
    mydataIDBC.append(ifluxjson)
    """

    
    if debug_all: log.info('insert_influxdbv1: convert_influxdbcloud_json tagpairs length %s:  ', len(mydataIDBC))

    
    dbc.write_points(mydataIDBC, time_precision='ms')

    if debug_all: log.info("insert_influxdbv1: write_points influxDB! %s", deviceid)

    
  #except influxdb.InfluxDBClientError as e:   
  except InfluxDBClientError as e:

    if debug_all: log.error('insert_influxdbv1: InfluxDBServerError error in InfluxDB-Cloud write %s:  ' % str(e))

  except InfluxDBServerError as e:
    if debug_all: log.info('insert_influxdbv1:  InfluxDB write device=%s  points = %s', deviceid, len(mydataIDBC))
    if debug_all: log.info('insert_influxdbv1: inFlux error in InfluxDBServer write %s:  ' % str(e))    
    if debug_all: log.error('insert_influxdbv1: inFlux error in InfluxDBServer write %s:  ' % str(e))
    pass
    
  except TypeError as e:
    if debug_all: log.error('insert_influxdbv1: TypeError in InfluxDB write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all: log.error('insert_influxdbv1: TypeError in InfluxDB write %s:  ' % str(e))
    
  except KeyError as e:
    if debug_all: log.error('insert_influxdbv1: KeyError in InfluxDB write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all: log.error('insert_influxdbv1: KeyError in InfluxDB write %s:  ' % str(e))

  except NameError as e:
    if debug_all: log.error('insert_influxdbv1: NameError in InfluxDB write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all: log.error('insert_influxdbv1: NameError in InfluxDB write %s:  ' % str(e))   
    
  except AttributeError as e:
    if debug_all: log.error('insert_influxdbv1: AttributeError in InfluxDB write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all: log.error('insert_influxdbv1: AttributeError in InfluxDB write %s:  ' % str(e))
    
  except:
    if debug_all: log.error('insert_influxdbv1: Error in InfluxDB write %s:  ', deviceid)
    e = sys.exc_info()[0]
    if debug_all: log.error("Error: %s" % e)
    
  if debug_all: log.info("insert_influxdbv1: inserted into influxDB! %s", deviceid)            



    
def query_influxdbv1_environmental(databaseprefix, deviceid, mode,  serieskeys, startepoch, endepoch, resolution):

    log.info('query_influxdbv1_environmental: deviceid %s:  ', deviceid)

    measurement = "HelmSmart"
    measurement = 'HS_' + str(deviceid)
    

    IFDBhost = os.environ.get(databaseprefix + '_URL')
    IFDBport = os.environ.get(databaseprefix + '_Port')
    IFDBusername = os.environ.get(databaseprefix + '_Org')
    IFDBpassword = os.environ.get(databaseprefix + '_Token')
    IFDBdatabase = os.environ.get(databaseprefix + '_Bucket')
    
    dbc = InfluxDBCloud(IFDBhost, IFDBport, IFDBusername, IFDBpassword, IFDBdatabase,  ssl=True)



    if mode == "median":
        query = ('select  median(temperature) AS temperature, median(atmospheric_pressure) AS  atmospheric_pressure, median(humidity) AS humidity , median(altitude) AS altitude from {} '
                     'where {} AND time > {}s and time < {}s '
                     'group by time({}s) ') \
                .format( measurement, serieskeys,
                        startepoch, endepoch,
                        resolution)

    elif mode == "max":
        query = ('select  max(temperature) AS temperature, max(atmospheric_pressure) AS  atmospheric_pressure, max(humidity) AS humidity, max(altitude) AS altitude from {} '
                     'where {} AND time > {}s and time < {}s '
                     'group by time({}s) ') \
                .format( measurement, serieskeys,
                        startepoch, endepoch,
                        resolution)

    elif mode == "min":
        query = ('select  min(temperature) AS temperature, min(atmospheric_pressure) AS  atmospheric_pressure, min(humidity) AS humidity, min(altitude) AS altitude from {} '
                     'where {} AND time > {}s and time < {}s '
                     'group by time({}s) ') \
                .format( measurement, serieskeys,
                        startepoch, endepoch,
                        resolution)

        
    else:
      
      query = ('select  mean(temperature) AS temperature, mean(atmospheric_pressure) AS  atmospheric_pressure, mean(humidity) AS humidity, mean(altitude) AS altitude from {} '
                     'where {} AND time > {}s and time < {}s '
                     'group by time({}s) ') \
                .format( measurement, serieskeys,
                        startepoch, endepoch,
                        resolution)
 

    log.info("query_influxdbv1_environmental data Query %s", query)

    try:
        response= dbc.query(query)
        
    except TypeError as e:
        log.info('query_influxdbv1_environmental: Type Error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv1_environmental: Type Error in InfluxDB mydata append %s:  ' % str(e))
            
    except KeyError as e:
        log.info('query_influxdbv1_environmental: Key Error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv1_environmental: Key Error in InfluxDB mydata append %s:  ' % str(e))

    except NameError as e:
        log.info('query_influxdbv1_environmental: Name Error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv1_environmental: Name Error in InfluxDB mydata append %s:  ' % str(e))
            
    except IndexError as e:
        log.info('query_influxdbv1_environmental: Index error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv1_environmental: Index Error in InfluxDB mydata append %s:  ' % str(e))  

    except ValueError as e:
      #log.info('freeboard: Index error in InfluxDB mydata append %s:  ', response)
      log.info('query_influxdbv1_environmental: Value Error in InfluxDB  %s:  ' % str(e))

    except AttributeError as e:
      #log.info('freeboard: Index error in InfluxDB mydata append %s:  ', response)
      log.info('query_influxdbv1_environmental: AttributeError in InfluxDB  %s:  ' % str(e))     

    except InfluxDBClientError as e:
      log.info('query_influxdbv1_environmental: Exception Error in InfluxDB  %s:  ' % str(e))
            
    except:
        log.info('query_influxdbv1_environmental: Error in InfluxDB mydata append %s:', response)
        e = sys.exc_info()[0]
        log.info("query_influxdbv1_environmental: Error: %s" % e)
        pass

    if response is None:
        log.info('query_influxdbv1_environmental: InfluxDB Query has no data ')
        return []
      

    if not response:
        log.info('query_influxdbv1_environmental: InfluxDB Query has no data ')
        return []

    #log.info('query_influxdbv1_environmental:  InfluxDB-Cloud response  %s:', response)
    
      
    points = list(response.get_points())

    return points


	
def query_influxdbv1_winddata(databaseprefix, deviceid, mode,  serieskeys, startepoch, endepoch, resolution):

    log.info('query_influxdbv1_winddata: deviceid %s:  ', deviceid)

    measurement = "HelmSmart"
    measurement = 'HS_' + str(deviceid)
    

    IFDBhost = os.environ.get(databaseprefix + '_URL')
    IFDBport = os.environ.get(databaseprefix + '_Port')
    IFDBusername = os.environ.get(databaseprefix + '_Org')
    IFDBpassword = os.environ.get(databaseprefix + '_Token')
    IFDBdatabase = os.environ.get(databaseprefix + '_Bucket')
    
    dbc = InfluxDBCloud(IFDBhost, IFDBport, IFDBusername, IFDBpassword, IFDBdatabase,  ssl=True)



    if mode == "median":
      
      query = ('select  median(wind_direction) AS wind_direction, median(wind_speed) AS  wind_speed , median(wind_gusts) AS  wind_gusts from {} '
                     'where {} AND time > {}s and time < {}s '
                     'group by time({}s)  ') \
                .format( measurement, serieskeys,
                        startepoch, endepoch,
                        resolution)
      
    elif mode == "max":
      
      query = ('select  max(wind_direction) AS wind_direction, max(wind_speed) AS  wind_speed , max(wind_gusts) AS  wind_gusts from {} '
                     'where {} AND time > {}s and time < {}s '
                     'group by time({}s)  ') \
                .format( measurement, serieskeys,
                        startepoch, endepoch,
                        resolution)

      
    elif mode == "min":
      
      query = ('select  min(wind_direction) AS wind_direction, min(wind_speed) AS  wind_speed, min(wind_gusts) AS  wind_gusts from {} '
                     'where {} AND time > {}s and time < {}s '
                     'group by time({}s)  ') \
                .format( measurement, serieskeys,
                        startepoch, endepoch,
                        resolution)      
      
    else:       
      query = ('select  mean(wind_direction) AS wind_direction, mean(wind_speed) AS  wind_speed, mean(wind_gusts) AS  wind_gusts from {} '
                     'where {} AND time > {}s and time < {}s '
                     'group by time({}s)  ') \
                .format( measurement, serieskeys,
                        startepoch, endepoch,
                        resolution)

 

    log.info("query_influxdbv1_winddata data Query %s", query)

    try:
        response= dbc.query(query)
        
    except TypeError as e:
        log.info('query_influxdbv1_winddata: Type Error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv1_winddata: Type Error in InfluxDB mydata append %s:  ' % str(e))
            
    except KeyError as e:
        log.info('query_influxdbv1_winddata: Key Error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv1_winddata: Key Error in InfluxDB mydata append %s:  ' % str(e))

    except NameError as e:
        log.info('query_influxdbv1_winddata: Name Error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv1_winddata: Name Error in InfluxDB mydata append %s:  ' % str(e))
            
    except IndexError as e:
        log.info('query_influxdbv1_winddata: Index error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv1_winddata: Index Error in InfluxDB mydata append %s:  ' % str(e))  

    except ValueError as e:
      #log.info('freeboard: Index error in InfluxDB mydata append %s:  ', response)
      log.info('query_influxdbv1_winddata: Value Error in InfluxDB  %s:  ' % str(e))

    except AttributeError as e:
      #log.info('freeboard: Index error in InfluxDB mydata append %s:  ', response)
      log.info('query_influxdbv1_winddata: AttributeError in InfluxDB  %s:  ' % str(e))     

    except InfluxDBClientError as e:
      log.info('query_influxdbv1_winddata: Exception Error in InfluxDB  %s:  ' % str(e))
            
    except:
        log.info('query_influxdbv1_winddata: Error in InfluxDB mydata append %s:', response)
        e = sys.exc_info()[0]
        log.info("query_influxdbv1_winddata: Error: %s" % e)
        pass

    if response is None:
        log.info('query_influxdbv1_winddata: InfluxDB Query has no data ')
        return []
      

    if not response:
        log.info('query_influxdbv1_winddata: InfluxDB Query has no data ')
        return []

    #log.info('query_influxdbv1_winddata:  InfluxDB-Cloud response  %s:', response)
    
      
    points = list(response.get_points())

    return points

def query_influxdbv1_location(databaseprefix, deviceid, mode,  serieskeys, startepoch, endepoch, resolution):

    log.info('query_influxdbv1_location: deviceid %s:  ', deviceid)

    measurement = "HelmSmart"
    measurement = 'HS_' + str(deviceid)
    

    IFDBhost = os.environ.get(databaseprefix + '_URL')
    IFDBport = os.environ.get(databaseprefix + '_Port')
    IFDBusername = os.environ.get(databaseprefix + '_Org')
    IFDBpassword = os.environ.get(databaseprefix + '_Token')
    IFDBdatabase = os.environ.get(databaseprefix + '_Bucket')
    
    dbc = InfluxDBCloud(IFDBhost, IFDBport, IFDBusername, IFDBpassword, IFDBdatabase,  ssl=True)


      
    query = ('select  median(lat) AS lat, median(lng) AS  lng  , median(siv) AS  siv from {} '
                   'where {} AND time > {}s and time < {}s '
                   'group by time({}s)') \
              .format( measurement, serieskeys,
                      startepoch, endepoch,
                      resolution)

 

    log.info("query_influxdbv1_location data Query %s", query)

    try:
        response= dbc.query(query)
        
    except TypeError as e:
        log.info('query_influxdbv1_location: Type Error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv1_location: Type Error in InfluxDB mydata append %s:  ' % str(e))
            
    except KeyError as e:
        log.info('query_influxdbv1_location: Key Error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv1_location: Key Error in InfluxDB mydata append %s:  ' % str(e))

    except NameError as e:
        log.info('query_influxdbv1_winddata: Name Error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv1_winddata: Name Error in InfluxDB mydata append %s:  ' % str(e))
            
    except IndexError as e:
        log.info('query_influxdbv1_location: Index error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv1_location: Index Error in InfluxDB mydata append %s:  ' % str(e))  

    except ValueError as e:
      #log.info('freeboard: Index error in InfluxDB mydata append %s:  ', response)
      log.info('query_influxdbv1_location: Value Error in InfluxDB  %s:  ' % str(e))

    except AttributeError as e:
      #log.info('freeboard: Index error in InfluxDB mydata append %s:  ', response)
      log.info('query_influxdbv1_location: AttributeError in InfluxDB  %s:  ' % str(e))     

    except InfluxDBClientError as e:
      log.info('query_influxdbv1_location: Exception Error in InfluxDB  %s:  ' % str(e))
            
    except:
        log.info('query_influxdbv1_location: Error in InfluxDB mydata append %s:', response)
        e = sys.exc_info()[0]
        log.info("query_influxdbv1_location: Error: %s" % e)
        pass

    if response is None:
        log.info('query_influxdbv1_location: InfluxDB Query has no data ')
        return []
      

    if not response:
        log.info('query_influxdbv1_location: InfluxDB Query has no data ')
        return []

    #log.info('query_influxdbv1_winddata:  InfluxDB-Cloud response  %s:', response)
    
      
    points = list(response.get_points())

    return points
