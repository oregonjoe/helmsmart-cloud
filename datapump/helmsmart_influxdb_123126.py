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


import datapump.helmsmart_influxdbV1_queries as influxdbV1
import datapump.helmsmart_influxdbV2_queries as influxdbV3
import datapump.helmsmart_influxdbV3_queries as influxdbV3



def convert_influxdbcloud_json(mytime, value, key):

  try:

    #mydtt = time.strptime(mytime, "%Y-%m-%d %H:%M:%S")    
    #mydtt = datetime.strptime(mytime, "%Y-%m-%d %H:%M:%S")
    #"2009-11-10T23:00:00Z"
    mydtt = mytime.timetuple()
    ts = int(mktime(mydtt) * 1000)
    #ts = mytime.replace(' ','T')
    #ts = ts + 'Z'


    

    tagpairs = key.split(".")
    #if debug_all: log.info('freeboard: convert_influxdbcloud_json tagpairs %s:  ', tagpairs)

    myjsonkeys={}
    #deviceid
    tag0 = tagpairs[0].split(":")
    #sensor
    tag1 = tagpairs[1].split(":")
    #source
    tag2 = tagpairs[2].split(":")
    #instance
    tag3 = tagpairs[3].split(":")
    #type
    tag4 = tagpairs[4].split(":")
    #parameter
    tag5 = tagpairs[5].split(":")

    #"deviceid:001EC010AD69.sensor:environmental_data.source:0.instance:0.type:Outside_Temperature.parameter:temperature.HelmSmart"
    #myjsonkeys = { 'deviceid':tag0[1], 'sensor':tag1[1], 'source':tag2[1], 'instance':tag3[1], 'type':tag4[1], 'parameter':tag5[1]}
    myjsonkeys = { 'deviceid':tag0[1], 'sensor':tag1[1], 'instance':tag3[1], 'type':tag4[1], 'parameter':tag5[1]}
    #if debug_all: log.info('freeboard: convert_influxdbcloud_json tagpairs %s:  ', myjsonkeys)

    #values = {'value':value}
    values = {tag5[1]:value, 'source':tag2[1]}
    measurement = 'HS_'+str(tag0[1])
    #ifluxjson ={"measurement":tagpairs[6], "time": ts, "tags":myjsonkeys, "fields": values}
    ifluxjson ={"measurement":measurement, "time": ts, "tags":myjsonkeys, "fields": values}
    #if debug_all: log.info('freeboard: convert_influxdbcloud_json %s:  ', ifluxjson)

    return ifluxjson

  except AttributeError as e:
    if debug_all: log.info('Sync: AttributeError in convert_influxdbcloud_json %s:  ', mytime)
    #e = sys.exc_info()[0]

    if debug_all: log.info('Sync: AttributeError in convert_influxdbcloud_json %s:  ' % str(e))
    
  except TypeError as e:
    if debug_all: log.info('Sync: TypeError in convert_influxdbcloud_json %s:  ', mytime)
    #e = sys.exc_info()[0]

    if debug_all: log.info('Sync: TypeError in convert_influxdbcloud_json %s:  ' % str(e))
    
  except NameError as e:
    if debug_all: log.info('Sync: NameError in convert_influxdbcloud_json %s:  ', mytime)
    #e = sys.exc_info()[0]

    if debug_all: log.info('Sync: NameError in convert_influxdbcloud_json %s:  ' % str(e))
    
  except:
    if debug_all: log.info('Sync: Error convert_influxdbcloud_json %s:', mytime)

    e = sys.exc_info()[0]
    if debug_all: log.info("Sync.py Error in convert_influxdbcloud_json: %s" % e)

    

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
      



def insert_influxdb(deviceid, databaseprefix, mydataIDBC):


  if debug_all: log.info('helmsmart_influxdb:  insert_influxdb device=%s databaseprefix %s points = %s', deviceid, databaseprefix, len(mydataIDBC))


  if "IFDBv1_" in databaseprefix:
    influxdbV1.insert_influxdbv1(deviceid, databaseprefix, mydataIDBC)

  elif "IFDBv2_" in databaseprefix:
     influxdbV2.insert_influxdbv2(deviceid, databaseprefix, mydataIDBC)

  elif "IFDBv3_" in databaseprefix:
     influxdbV3.insert_influxdbv3(deviceid, databaseprefix, mydataIDBC)       
"""
#legacy influxdb long term insert
def insert_influxdbv1(deviceid, databaseprefix, mydataIDBC):


  if debug_all: log.info('helmsmart_influxdb:  insert_influxdb device=%s databaseprefix %s points = %s', deviceid, databaseprefix, len(mydataIDBC))

  try:

    IFDBhost = os.environ.get(databaseprefix + '_URL')
    IFDBport = os.environ.get(databaseprefix + '_Port')
    IFDBusername = os.environ.get(databaseprefix + '_Org')
    IFDBpassword = os.environ.get(databaseprefix + '_Token')
    IFDBdatabase = os.environ.get(databaseprefix + '_Bucket')
    

    dbc = InfluxDBCloud(IFDBhost, IFDBport, IFDBusername, IFDBpassword, IFDBdatabase,  ssl=True)
    if debug_all: log.info('Sync:  InfluxDB write device=%s  points = %s', deviceid, len(mydataIDBC))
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

    
    if debug_all: log.info('insert_influxdb_cloud: convert_influxdbcloud_json tagpairs length %s:  ', len(mydataIDBC))

    
    dbc.write_points(mydataIDBC, time_precision='ms')

    if debug_all: log.info("Sync: write_points influxDB! %s", deviceid)

    
  #except influxdb.InfluxDBClientError as e:   
  except InfluxDBClientError as e:

    if debug_all: log.error('Sync: InfluxDBServerError error in InfluxDB-Cloud write %s:  ' % str(e))

  except InfluxDBServerError as e:
    if debug_all: log.info('Sync:  InfluxDB write device=%s  points = %s', deviceid, len(mydataIDBC))
    if debug_all: log.info('Sync: inFlux error in InfluxDBServer write %s:  ' % str(e))    
    if debug_all: log.error('Sync: inFlux error in InfluxDBServer write %s:  ' % str(e))
    pass
    
  except TypeError as e:
    if debug_all: log.error('Sync: TypeError in InfluxDB write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all: log.error('Sync: TypeError in InfluxDB write %s:  ' % str(e))
    
  except KeyError as e:
    if debug_all: log.error('Sync: KeyError in InfluxDB write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all: log.error('Sync: KeyError in InfluxDB write %s:  ' % str(e))

  except NameError as e:
    if debug_all: log.error('Sync: NameError in InfluxDB write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all: log.error('Sync: NameError in InfluxDB write %s:  ' % str(e))   
    
  except AttributeError as e:
    if debug_all: log.error('Sync: AttributeError in InfluxDB write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all: log.error('Sync: AttributeError in InfluxDB write %s:  ' % str(e))
    
  except:
    if debug_all: log.error('Sync: Error in InfluxDB write %s:  ', deviceid)
    e = sys.exc_info()[0]
    if debug_all: log.error("Error: %s" % e)
    
  if debug_all: log.info("inserted into influxDB! %s", deviceid)            



# short term influxdb insert 
def insert_influxdb3_cloud(deviceid, databaseprefix, mydataIDBC):
  
  if debug_all: log.info("start of insert_influxdb3_cloud insert %s records", len(mydataIDBC))


  try:

    """	
    IFDBCToken = os.environ.get('InfluxDBCloudToken')
    IFDBCOrg = os.environ.get('InfluxDBCloudOrg')
    IFDBCBucket = os.environ.get('InfluxDBCloudBucket')
    IFDBCURL = os.environ.get('InfluxDBCloudURL')

    database=os.environ.get('IFDBDatabase')	

    IFDBCToken = os.environ.get('InfluxDBCloudToken')
    IFDBCOrg = os.environ.get('InfluxDBCloudOrg')
    IFDBCBucket = os.environ.get('InfluxDBCloudBucket')
    IFDBCURL = os.environ.get('InfluxDBCloudURL')

    IFDBCToken = "apiv3_NJVGXkT11VAFQovFqFfH-XvXeQzkxnCWAdaiPbYjlLsLPXeINBaAlRv-yPjCMlkimQimqQGSmUpRrcGbbZ76Lw"
    IFDBCOrg = "ChetcoDigital"
    IFDBCBucket = "pushsmart"
    IFDBCURL = "https://lhdeox5bfz-bqakhiy5n55val.timestream-influxdb.us-west-2.on.aws:8181"
	
	
    client = InfluxDBClient3(host=IFDBCURL, token=IFDBCToken, database=IFDBCBucket, org=IFDBCOrg)

    """
    
    IFDBCURL = os.environ.get(databaseprefix + '_URL')
    IFDBCOrg = os.environ.get(databaseprefix + '_Org')
    IFDBCToken = os.environ.get(databaseprefix + '_Token')
    IFDBCBucket = os.environ.get(databaseprefix + '_Bucket')
	
    #dbc = InfluxDBCloud(host, port, username, password, database,  ssl=True)	
    #dbc = InfluxDBClient3(host=IFDBCURL, token=IFDBCToken, database=IFDBDatabase, org=IFDBCOrg)
    client = InfluxDBClient3(host=IFDBCURL, token=IFDBCToken, database=IFDBCBucket, org=IFDBCOrg)


    if debug_all: log.info('insert_influxdb3_cloud: client initilized %s:  ', deviceid)

    points = []
    
    for key in mydataIDBC:

      """      
      point = (
        Point(key['measurement'])
        .tag( key["tags"])
        .field(key["fields"])
        .time(key["time"])
      )
      """
      tags = key.get("tags", "")
      fields = key.get("fields", "")

      #if debug_all: log.info('insert_influxdb3_cloud: convert_influxdbcloud_json tags %s:  ', tags)
      #if debug_all: log.info('insert_influxdb3_cloud: convert_influxdbcloud_json fields %s:  ', fields)

      try:

        ps_tms = int(time.time() * 1000)
        #"time":ps_tms*1000000

        
        point = (
          Point(key['measurement'])
          .tag("deviceid", tags.get('deviceid','000000000000'))
          .tag("sensor", tags.get('sensor', 'unknown'))
          .tag("source", fields.get('source', '0'))
          .tag("instance", tags.get('instance', 'FF'))
          .tag("type", tags.get('type', 'unknown'))
          .tag("parameter", tags.get('parameter', 'records'))
          .field( tags.get('parameter', 'records'), fields[tags.get('parameter','records')])
          .time( ps_tms*1000000)
        )
        #if debug_all: log.info('insert_influxdb3_cloud: convert_influxdbcloud_json point %s:  ', point)
        #client.write(database=database, record=point)
        
        points.append(point)
        
      #except InfluxDBClient3.InfluxDBError as e:
      # if debug_all: log.error('Sync: InfluxDBServerError error in InfluxDB3-Cloud write %s:  ' % str(e))

      except AttributeError as e:
        if debug_all: log.error('insert_influxdb3_cloud: KEY AttributeError in InfluxDB3-Cloud points %s:  ', key)
        if debug_all: log.error("insert_influxdb3_cloud: KEY AttributeError in InfluxDB3-Cloud points: %s" % e)
        pass

      except InfluxDBWriteException as e:
        if debug_all: log.error('insert_influxdb3_cloud: KEY InfluxDBServerError error in InfluxDB3-Cloud write %s:  ' % str(e))
        pass
       
      except:
        
        if debug_all: log.error('insert_influxdb3_cloud: KEY Error in InfluxDB3-Cloud create point %s:  ', key)
        e = sys.exc_info()[0]
        if debug_all: log.error("Error: %s" % e)
        #print(f"Message: {e}")
        #print(f"Args: {e.args}")
        #traceback.print_exc()

        pass
        

    if debug_all: log.info('insert_influxdb3_cloud: convert_influxdbcloud_json points %s:  ', len(points))
    
    #client.write_points(mydataIDBC, time_precision='ms')
    client.write(database=IFDBCBucket, record=points) 
    #shim.write_multi(mydata)
    if debug_all: log.info("insert_influxdb3_cloud: write_points influxDB3-Cloud! %s", deviceid)


    #query = "SELECT * FROM 'HS_001EC010AD69' WHERE time >= now() - interval '1 hour' "   
    #response= client.query(query=query, language="sql")
    #log.info('insert_influxdb3_cloud:  InfluxDB-Cloud response  %s:', response)
    
  #except influxdb.InfluxDBClientError as e:   
  except InfluxDBWriteException as e:
    if debug_all: log.error('insert_influxdb3_cloud: InfluxDBServerError error in InfluxDB3-Cloud write %s:  ' % str(e))

  except InfluxDB3ClientQueryException as e:
    if debug_all: log.error('insert_influxdb3_cloud: InfluxDB3ClientQueryException error in InfluxDB3-Cloud write %s:  ' % str(e))

  except TypeError as e:
    if debug_all: log.error('insert_influxdb3_cloud: TypeError in InfluxDB3-Cloud write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all: log.error('insert_influxdb3_cloud: TypeError in InfluxDB3-Cloud write %s:  ' % str(e))
    
  except KeyError as e:
    if debug_all: log.error('insert_influxdb3_cloud: KeyError in InfluxDB3-Cloud write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all: log.error('insert_influxdb3_cloud: KeyError in InfluxDB3-Cloud write %s:  ' % str(e))

  except NameError as e:
    if debug_all: log.error('insert_influxdb3_cloud: NameError in InfluxDB3-Cloud write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all: log.error('insert_influxdb3_cloud: NameError in InfluxDB3-Cloud write %s:  ' % str(e))   
    
  except AttributeError as e:
    if debug_all: log.error('insert_influxdb3_cloud: AttributeError in InfluxDB3-Cloud write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all: log.error('insert_influxdb3_cloud: AttributeError in InfluxDB3-Cloud write %s:  ' % str(e))
    
  except:
    e = sys.exc_info()[0]
    #print(f"Message: {e}")
    #print(f"Args: {e.args}")

    if debug_all: log.error('insert_influxdb3_cloud: Base Error in InfluxDB3-Cloud write %s:  ', deviceid)
    e = sys.exc_info()[0]
    if debug_all: log.error("Error: %s" % e)
    
  if debug_all: log.info("inserted into influxDB3-Cloud! %s", deviceid)            
"""
"""
#AWS influxdb2 long term insert
def insert_aws_influxdb2(deviceid, databaseprefix, mydataIDBC):

  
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
	
    with  influxdb_client.InfluxDBClient(url=IFDBCURL, token=IFDBCToken, org=IFDBCOrg, debug=True) as client:
    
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
"""
"""
#legacy influxdb long term insert
def insert_influxdbv1v2(deviceid, mydataIDBC):

  try:


    
    IFDBhost = os.environ.get('AWSIFDBhost')
    IFDBport = os.environ.get('AWSIFDBport')
    IFDBusername = os.environ.get('AWSIFDBusername')
    IFDBpassword = os.environ.get('AWSInfluxDBCloudToken')
    IFDBdatabase = os.environ.get('AWSIFDBdatabase')

    IFDBhost = "https://0v17xvut1z-bqakhiy5n55val.timestream-influxdb.us-west-2.on.aws"
    IFDBdatabase = 'pushsmart'

    dbc = InfluxDBCloud(IFDBhost, IFDBport, IFDBusername, IFDBpassword, IFDBdatabase,  ssl=True)
    if debug_all: log.info('insert_influxdbv1v2:  InfluxDB write device=%s  points = %s', deviceid, len(mydataIDBC))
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

    
    if debug_all: log.info('insert_influxdbv1v2: convert_influxdbcloud_json tagpairs length %s:  ', len(mydataIDBC))

    
    dbc.write_points(mydataIDBC, time_precision='ms')

    if debug_all: log.info("insert_influxdbv1v2: write_points influxDB! %s", deviceid)

    
  #except influxdb.InfluxDBClientError as e:   
  except InfluxDBClientError as e:

    if debug_all: log.error('insert_influxdbv1v2: InfluxDBServerError error in InfluxDB-Cloud write %s:  ' % str(e))

  except InfluxDBServerError as e:
    if debug_all: log.info('insert_influxdbv1v2:  InfluxDB write device=%s  points = %s', deviceid, len(mydataIDBC))
    if debug_all: log.info('insert_influxdbv1v2: inFlux error in InfluxDBServer write %s:  ' % str(e))    
    if debug_all: log.error('insert_influxdbv1v2: inFlux error in InfluxDBServer write %s:  ' % str(e))
    pass
    
  except TypeError as e:
    if debug_all: log.error('insert_influxdbv1v2: TypeError in InfluxDB write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all: log.error('insert_influxdbv1v2: TypeError in InfluxDB write %s:  ' % str(e))
    
  except KeyError as e:
    if debug_all: log.error('insert_influxdbv1v2: KeyError in InfluxDB write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all: log.error('insert_influxdbv1v2: KeyError in InfluxDB write %s:  ' % str(e))

  except NameError as e:
    if debug_all: log.error('insert_influxdbv1v2: NameError in InfluxDB write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all: log.error('insert_influxdbv1v2: NameError in InfluxDB write %s:  ' % str(e))   
    
  except AttributeError as e:
    if debug_all: log.error('insert_influxdbv1v2: AttributeError in InfluxDB write %s:  ', deviceid)
    #e = sys.exc_info()[0]

    if debug_all: log.error('insert_influxdbv1v2: AttributeError in InfluxDB write %s:  ' % str(e))
    
  except:
    if debug_all: log.error('insert_influxdbv1v2: Error in InfluxDB write %s:  ', deviceid)
    e = sys.exc_info()[0]
    if debug_all: log.error("Error: %s" % e)
    
  if debug_all: log.info("inserted into influxDBv2! %s", deviceid)   
"""

"""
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

    with  influxdb_client.InfluxDBClient(url=IFDBhost, token=IFDBCToken, org=IFDBCOrg, debug=True) as client:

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

    log.info('query_influxdbv2_environmental:  InfluxDB-Cloud points  %s:', points)          

    return points
"""


"""          
def query_influxdbv3_environmental(databaseprefix, deviceid, mode,  serieskeys, Interval, resolution):

    log.info('query_influxdbv3_environmental: deviceid %s:  databaseprefix %s ', deviceid, databaseprefix)

    measurement = "HelmSmart"
    measurement = 'HS_' + str(deviceid)
    

    IFDBhost = os.environ.get(databaseprefix +  '_URL')
    IFDBCOrg = os.environ.get(databaseprefix + '_Org')
    IFDBCToken = os.environ.get(databaseprefix +'_Token')
    IFDBCBucket = os.environ.get(databaseprefix + '_Bucket')
    log.info('query_influxdbv3_environmental: IFDBCOrg %s:  ', IFDBCOrg)
    log.info('query_influxdbv3_environmental: IFDBCBucket %s:  ', IFDBCBucket)
    log.info('query_influxdbv3_environmental: IFDBhost %s:  ', IFDBhost)
    log.info('query_influxdbv3_environmental: IFDBCToken %s:  ', IFDBCToken)
    
    log.info('query_influxdbv3_environmental: (databaseprefix +" _Token") %s:  ',  (databaseprefix +'_Token') )
    log.info('query_influxdbv3_environmental: (databaseprefix +" _Token") %s:  ', os.environ.get('IFDBv3_00_Token'))
    log.info('query_influxdbv3_environmental: (databaseprefix +" _Token") %s:  ', os.environ.get( (databaseprefix +'_Token')))
    #dbc = InfluxDBCloud(host, port, username, password, database,  ssl=True)	
    #dbc = InfluxDBClient3(host=IFDBCURL, token=IFDBCToken, database=IFDBDatabase, org=IFDBCOrg)
    dbc = InfluxDBClient3(host=IFDBhost, token=IFDBCToken, database=IFDBCBucket, org=IFDBCOrg)



    if mode == "median":
      query = ('select  DATE_BIN(INTERVAL {}, time) AS hstime, median(temperature) AS temperature, median(atmospheric_pressure) AS  atmospheric_pressure, median(humidity) AS humidity from "{}" '
                     'where {} AND time >= now() - INTERVAL {} '
                     'group by 1, hstime '
                     'order by 1 DESC ') \
                .format( resolution, measurement, serieskeys,  Interval)

    elif mode == "max":
      query = ('select  DATE_BIN(INTERVAL {}, time) AS hstime, max(temperature) AS temperature, max(atmospheric_pressure) AS  atmospheric_pressure, max(humidity) AS humidity from "{}" '
                     'where {} AND time >= now() - INTERVAL {} '
                     'group by 1, hstime '
                     'order by 1 DESC ') \
                .format( resolution, measurement, serieskeys,  Interval)

    elif mode == "min":
      query = ('select  DATE_BIN(INTERVAL {}, time) AS hstime, min(temperature) AS temperature, min(atmospheric_pressure) AS  atmospheric_pressure, min(humidity) AS humidity from "{}" '
                     'where {} AND time >= now() - INTERVAL {} '
                     'group by 1, hstime '
                     'order by 1 DESC ') \
                .format( resolution, measurement, serieskeys,  Interval)

        
    else:
      query = ('select  DATE_BIN(INTERVAL {}, time) AS hstime, mean(temperature) AS temperature, mean(atmospheric_pressure) AS  atmospheric_pressure, mean(humidity) AS humidity from "{}" '
                     'where {} AND time >= now() - INTERVAL {} '
                     'group by 1, hstime '
                     'order by 1 DESC ') \
                .format( resolution, measurement, serieskeys,  Interval)
 

    log.info("query_influxdbv3_environmental data Query %s", query)

    try:
        response= dbc.query(query=query, language="sql")
        
    except TypeError as e:
        log.info('query_influxdbv3_environmental: Type Error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv3_environmental: Type Error in InfluxDB mydata append %s:  ' % str(e))
            
    except KeyError as e:
        log.info('query_influxdbv3_environmental: Key Error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv3_environmental: Key Error in InfluxDB mydata append %s:  ' % str(e))

    except NameError as e:
        log.info('query_influxdbv3_environmental: Name Error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv3_environmental: Name Error in InfluxDB mydata append %s:  ' % str(e))
            
    except IndexError as e:
        log.info('query_influxdbv1_environmental: Index error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv1_environmental: Index Error in InfluxDB mydata append %s:  ' % str(e))  

    except ValueError as e:
      #log.info('freeboard: Index error in InfluxDB mydata append %s:  ', response)
      log.info('query_influxdbv3_environmental: Value Error in InfluxDB  %s:  ' % str(e))

    except AttributeError as e:
      #log.info('freeboard: Index error in InfluxDB mydata append %s:  ', response)
      log.info('query_influxdbv3_environmental: AttributeError in InfluxDB  %s:  ' % str(e))     

    except InfluxDBClientError as e:
      log.info('query_influxdbv3_environmental: Exception Error in InfluxDB  %s:  ' % str(e))
            
    except:
        log.info('query_influxdbv3_environmental: Error in InfluxDB mydata append %s:', response)
        e = sys.exc_info()[0]
        log.info("query_influxdbv3_environmental: Error: %s" % e)
        pass

    if response is None:
        log.info('query_influxdbv3_environmental: InfluxDB Query has no data ')
        return []
      

    if not response:
        log.info('query_influxdbv3_environmental: InfluxDB Query has no data ')
        return []

    #log.info('query_influxdbv3_environmental:  InfluxDB-Cloud response  %s:', response)
    
      
    points = response.to_pylist()

    return points
"""
"""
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
"""

"""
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

    with  influxdb_client.InfluxDBClient(url=IFDBhost, token=IFDBCToken, org=IFDBCOrg, debug=True) as client:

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

    log.info('query_influxdbv2_winddata:  InfluxDB-Cloud points  %s:', points)          

    return points
"""

"""
def query_influxdbv3_winddata(databaseprefix, deviceid, mode,  serieskeys, Interval, resolution):

    log.info('query_influxdbv3_winddata: deviceid %s:  databaseprefix %s ', deviceid, databaseprefix)

    measurement = "HelmSmart"
    measurement = 'HS_' + str(deviceid)
    

    IFDBhost = os.environ.get(databaseprefix +  '_URL')
    IFDBCOrg = os.environ.get(databaseprefix + '_Org')
    IFDBCToken = os.environ.get(databaseprefix +'_Token')
    IFDBCBucket = os.environ.get(databaseprefix + '_Bucket')

    dbc = InfluxDBClient3(host=IFDBhost, token=IFDBCToken, database=IFDBCBucket, org=IFDBCOrg)



    if mode == "median":
      query = ('select  DATE_BIN(INTERVAL {}, time) AS hstime, median(wind_direction) AS wind_direction, median(wind_speed) AS  wind_speed, median(wind_gusts) AS wind_gusts from "{}" '
                     'where {} AND time >= now() - INTERVAL {} '
                     'group by 1, hstime '
                     'order by 1 DESC ') \
                .format( resolution, measurement, serieskeys,  Interval)

    elif mode == "max":
      query = ('select  DATE_BIN(INTERVAL {}, time) AS hstime, max(wind_direction) AS wind_direction, max(wind_speed) AS  wind_speed, max(wind_gusts) AS wind_gusts from "{}" '
                     'where {} AND time >= now() - INTERVAL {} '
                     'group by 1, hstime '
                     'order by 1 DESC ') \
                .format( resolution, measurement, serieskeys,  Interval)

    elif mode == "min":
      query = ('select  DATE_BIN(INTERVAL {}, time) AS hstime, min(wind_direction) AS wind_direction, min(wind_speed) AS  wind_speed, min(wind_gusts) AS wind_gusts from "{}" '
                     'where {} AND time >= now() - INTERVAL {} '
                     'group by 1, hstime '
                     'order by 1 DESC ') \
                .format( resolution, measurement, serieskeys,  Interval)

        
    else:
      query = ('select  DATE_BIN(INTERVAL {}, time) AS hstime, mean(wind_direction) AS wind_direction, mean(wind_speed) AS  wind_speed, mean(wind_gusts) AS wind_gusts from "{}" '
                     'where {} AND time >= now() - INTERVAL {} '
                     'group by 1, hstime '
                     'order by 1 DESC ') \
                .format( resolution, measurement, serieskeys,  Interval)
 

    log.info("query_influxdbv3_winddata data Query %s", query)

    try:
        response= dbc.query(query=query, language="sql")
        
    except TypeError as e:
        log.info('query_influxdbv3_winddata: Type Error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv3_winddata: Type Error in InfluxDB mydata append %s:  ' % str(e))
            
    except KeyError as e:
        log.info('query_influxdbv3_winddata: Key Error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv3_winddata: Key Error in InfluxDB mydata append %s:  ' % str(e))

    except NameError as e:
        log.info('query_influxdbv3_winddata: Name Error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv3_winddata: Name Error in InfluxDB mydata append %s:  ' % str(e))
            
    except IndexError as e:
        log.info('query_influxdbv3_winddata: Index error in InfluxDB mydata append %s:  ', response)
        log.info('query_influxdbv3_winddata: Index Error in InfluxDB mydata append %s:  ' % str(e))  

    except ValueError as e:
      #log.info('freeboard: Index error in InfluxDB mydata append %s:  ', response)
      log.info('query_influxdbv3_winddata: Value Error in InfluxDB  %s:  ' % str(e))

    except AttributeError as e:
      #log.info('freeboard: Index error in InfluxDB mydata append %s:  ', response)
      log.info('query_influxdbv3_winddata: AttributeError in InfluxDB  %s:  ' % str(e))     

    except InfluxDBClientError as e:
      log.info('query_influxdbv3_winddata: Exception Error in InfluxDB  %s:  ' % str(e))
            
    except:
        log.info('query_influxdbv3_winddata: Error in InfluxDB mydata append %s:', response)
        e = sys.exc_info()[0]
        log.info("query_influxdbv3_winddata: Error: %s" % e)
        pass

    if response is None:
        log.info('query_influxdbv3_winddata: InfluxDB Query has no data ')
        return []
      

    if not response:
        log.info('query_influxdbv3_winddata: InfluxDB Query has no data ')
        return []

    #log.info('query_influxdbv3_environmental:  InfluxDB-Cloud response  %s:', response)
    
      
    points = response.to_pylist()

    return points
	
"""
