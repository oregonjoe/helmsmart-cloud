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


def get_point_timestamp(point)

try:
  
    if 'time' in point and point['time'] is not None:
        mydatetimestr = str(point['time'])
        ##log.info('freeboard_environmental:: mydatetimestr %s:  ' % mydatetimestr)
        
        # convert string to datetime opject
        mydatetime = datetime.datetime.strptime(mydatetimestr, '%Y-%m-%dT%H:%M:%S%z')
        ##log.info('freeboard_environmental:: mydatetime %s:  ' % mydatetime)

        # set timezone of new datetime opbect
        mydatetimetz = mydatetime.replace(tzinfo=ZoneInfo(mytimezone))
        ##log.info('freeboard_environmental:: mydatetimetz %s:  ' % mydatetimetz)    

        ## This dosnt work for python 3.11 anymore
        ## throws an OverFlow error
        ##dtt = mydatetimetz.timetuple()
        ##ts = int(mktime(dtt)*1000)
        ## So we need to convert datetime directly to seconds and add in timezone offesets

        # get seconds offset for selected timezone
        tzoffset = mydatetimetz.utcoffset().total_seconds()
        ##log.info('freeboard_environmental:: tzoffset %s:  ' % tzoffset)           

        # adjust GMT time for slected timezone for display purposes
        ts = int((mydatetime.timestamp() + tzoffset) * 1000 )
        ##log.info('freeboard_environmental:: ts %s:  ' % ts)

        
        
    if '_time' in point and point['_time'] is not None:         
        # convert string to datetime opject
        mydatetime =point['_time']
        ##log.info('freeboard_environmental:: mydatetime %s:  ' % mydatetime)

        # set timezone of new datetime opbect
        mydatetimetz = mydatetime.replace(tzinfo=ZoneInfo(mytimezone))
        ##log.info('freeboard_environmental:: mydatetimetz %s:  ' % mydatetimetz)    

        ## This dosnt work for python 3.11 anymore
        ## throws an OverFlow error
        ##dtt = mydatetimetz.timetuple()
        ##ts = int(mktime(dtt)*1000)
        ## So we need to convert datetime directly to seconds and add in timezone offesets

        # get seconds offset for selected timezone
        tzoffset = mydatetimetz.utcoffset().total_seconds()
        ##log.info('freeboard_environmental:: tzoffset %s:  ' % tzoffset)           

        # adjust GMT time for slected timezone for display purposes
        ts = int((mydatetime.timestamp() + tzoffset) * 1000 )
        ##log.info('freeboard_environmental:: ts %s:  ' % ts)

        
        
    if 'hstime' in point and point['hstime'] is not None:         
        # convert string to datetime opject
        mydatetime =point['hstime']
        ##log.info('freeboard_environmental:: mydatetime %s:  ' % mydatetime)

        # set timezone of new datetime opbect
        mydatetimetz = mydatetime.replace(tzinfo=ZoneInfo(mytimezone))
        ##log.info('freeboard_environmental:: mydatetimetz %s:  ' % mydatetimetz)    

        ## This dosnt work for python 3.11 anymore
        ## throws an OverFlow error
        ##dtt = mydatetimetz.timetuple()
        ##ts = int(mktime(dtt)*1000)
        ## So we need to convert datetime directly to seconds and add in timezone offesets

        # get seconds offset for selected timezone
        tzoffset = mydatetimetz.utcoffset().total_seconds()
        ##log.info('freeboard_environmental:: tzoffset %s:  ' % tzoffset)           

        # adjust GMT time for slected timezone for display purposes
        ts = int((mydatetime.timestamp() + tzoffset) * 1000 )
        ##log.info('freeboard_environmental:: ts %s:  ' % ts)

  except:
    if debug_all: log.info('get_point_timestamp: Error point %s:', point)

    e = sys.exc_info()[0]
    if debug_all: log.info("get_point_timestamp Error in point: %s" % e)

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





def insert_influxdb(deviceid, databaseprefix, mydataIDBC):


  if debug_all: log.info('helmsmart_influxdb:  insert_influxdb device=%s databaseprefix %s points = %s', deviceid, databaseprefix, len(mydataIDBC))


  if "IFDBv1_" in databaseprefix:
    influxdbV1.insert_influxdbv1(deviceid, databaseprefix, mydataIDBC)

  elif "IFDBv2_" in databaseprefix:
     influxdbV2.insert_influxdbv2(deviceid, databaseprefix, mydataIDBC)

  elif "IFDBv3_" in databaseprefix:
     influxdbV3.insert_influxdbv3(deviceid, databaseprefix, mydataIDBC)       

