#!/usr/bin/env python3

"""
Copyright (c) 2018, The Linux Foundation. All rights reserved.
Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are
met:
    * Redistributions of source code must retain the above copyright
      notice, this list of conditions and the following disclaimer.
    * Redistributions in binary form must reproduce the above
      copyright notice, this list of conditions and the following
      disclaimer in the documentation and/or other materials provided
      with the distribution.
    * Neither the name of The Linux Foundation nor the names of its
      contributors may be used to endorse or promote products derived
      from this software without specific prior written permission.
THIS SOFTWARE IS PROVIDED "AS IS" AND ANY EXPRESS OR IMPLIED
WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NON-INFRINGEMENT
ARE DISCLAIMED.  IN NO EVENT SHALL THE COPYRIGHT OWNER OR CONTRIBUTORS
BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR
BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY,
WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE
OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN
IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
@file $File: LE.UM.1.3/adk/adk-ipc/tools/adkipc-send.py
@ingroup
@brief
This python tool intended to emit signals to dbus.
server.
@version $Change:
@details
@b Description
This python tool intended to emit signals to dbus.
It's capable of
 - Emitting Message Signals
@b Usage
$File: @file $File: LE.UM.1.3/adk/adk-ipc/tools/adkipc-send.py
Example:
python /usr/bin/adkipc-send.py arg1(mandatory) arg2(optional) arg3(optional) -arg4(optional) -arg5(optional) -arg6(optional)
              arg1: Module name (example: connectivity_wifi_disable etc)
              arg2: Command Key:Value pair (example: "{'set': True}"                                            )
              arg3: (-m)dBus monitor (example: -m option will enable the dBus monitoring (default set for 5sec)
              arg4: (-t)dBus monitor timeout (example: -t option will override the dBus monitoring time)
              arg5: (-e)Don't export dBus session (example: -e option will run export $(cat /tmp/dbus-session))
              arg6: (-v)verbose (example: -v option to show full dBus monitor log)
              
              Example Message:
              python /usr/bin/adkipc-send.py connectivity_wifi_enable 
              python /usr/bin/adkipc-send.py connectivity_wifi_connect "{'ssid': 'abc', 'password': 'xyz', 'homeap': True}" -m -t 3
Example call from other script
adkipc_send_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.append(adkipc_send_dir + "adkipc-send")
send = __import__('adkipc-send')
send.dBusSignal("arg1", "arg2")()
"""

import dbus
import dbus.service
from dbus.mainloop.glib import DBusGMainLoop
import sys,re
import os
import threading
import time
from dbus import Boolean
from dbus import Byte
from dbus import Int16
from dbus import Int32
from dbus import Int64
from dbus import UInt16
from dbus import UInt32
from dbus import UInt64
from dbus import Double
from dbus import ObjectPath
from dbus import Signature
from dbus import String
from dbus import Struct
from dbus import Array,ByteArray
from dbus import Dictionary as Dict

sys.path.append(os.path.abspath('/data/messages_python'))
from messages_pb2 import AdkMessage

try:
    import gobject
except:
    from gi.repository import GObject as gobject

DBUS_MONITOR_FILE = '/data/dbus-send-response.log'

class dbus_monitor(object):
    def __init__(self, filter='/com/qualcomm/qti/adk1', timeout=5, output="False"):
        self.filter = filter
        self.timeout = timeout

    def setup(self):
        sig = threading.Thread(target=self.monitor)
        return sig

    def monitor(self):
        command = "python3 /usr/bin/adkipc-monitor.py -w %s -f %s -t %s" % (DBUS_MONITOR_FILE, self.filter, self.timeout)
        os.system(command)

    @staticmethod
    def convert_to_python(dbus_log):
        namespace = {}
        exec("import dbus; " + "name="  + "".join(dbus_log) + "]", namespace)
        return(dbus_monitor().process_dbus_data(namespace["name"]))

    @staticmethod
    def process_dbus_data(payload):
        """Convert an incoming dbus message to just the payload in Python types for comparison"""
        def convert_item(item):
            """ Convert types including containers from dbus and python types
            to python only"""
            import dbus
            actions = {list: iterate_list,
                   dbus.Dictionary: iterate_dict,
                   dict: iterate_dict,
                   dbus.String: str,
                   str: str,
                   bool: bool,
                   float:float,
                   int: int,
                   dbus.Signature: str,
                   dbus.ObjectPath: str}

            try:
                translated_value = actions[type(item)](item)
            except KeyError:
                translated_value = item

            return translated_value

        def iterate_list(input_list):
            new_list = []
            for item in input_list:
                new_list.append(convert_item(item))
            return new_list

        def iterate_dict(input_list):
            new_dict = {}
            for key, value in input_list.items():
                new_key = convert_item(key)
                new_value = convert_item(value)
                if new_key != "key" and new_value != "Null":
                    new_dict[new_key] = new_value
            return new_dict
        return convert_item(payload)

    def get_status(self, data):
        if len(data):
            items = str(data[0]['args_list'][2]['proto'])[11:-50].split(',')
            s = []
            if len(items) > 1:
                for x in items:
                    if x.startswith('['):
                        x = x[1:]
                        s.append(chr(int(x[10:-1])))
                    else:
                         s.append(chr(int(x[11:-1])))
                s = ''.join(s)
        ret_msg = AdkMessage()
        ret_msg.ParseFromString(s.encode())
        return(data[0]['args_list'][0],data[0]['args_list'][1],ret_msg)

class dBusSignal(dbus.service.Object):
    """
    @brief Constructor function - Object representing signal emitter
    @param conn - session bus object, args -command line  parameters, object_path
    @return
    """
    def __init__(self, arg1, arg2, object_path='/com/qualcomm/qti/adk1', event_timeout = 1):
        self.arg1 = arg1
        self.arg2 = arg2
        self.event_timeout = event_timeout
        self.data = dbus.Dictionary()
        try:
            DBusGMainLoop(set_as_default=True)
            self.session_bus = dbus.SessionBus()
            dbus.service.Object.__init__(self, self.session_bus, object_path)
        except KeyError:
            print ("Can't register the object-path handler for '/com/qualcomm/qti/adk1': there is already a handler - continue")
        self.msg = AdkMessage()
        self.arg2=self.arg2.encode('utf-8', 'surrogateescape').decode('utf-8', 'replace')
        exec("""self.data_local=%s""" % self.arg2)
        for key, value in self.data_local.items():
            setattr(getattr(self.msg, self.arg1), str(key), value)
        self.payload = self.msg.SerializeToString()

    """
    @brief API to send the signal
    Example call from other script
    from adkipc-send import dBusSignal
    dBusSignal(arg1,arg2,arg3)()
    """
    def __call__(self):
        name = dbus.service.BusName('com.qualcomm.qti.adk1', self.session_bus)
        self.emitMessage()

    """
    @brief Start event loop and stop after timeout
    """
    def event(self):
        loop = gobject.MainLoop()
        gobject.timeout_add(self.event_timeout * 1000, quit, loop)
        loop.run()

    """
    @brief Covert the argument 2 payload into python dbus acceptable format
    @param
    @return data - comandline argument 2 string is coverted to python object
    """
    @property
    def get_complex_arg(self):
        self.data['proto'] = ByteArray(self.payload, variant_level=1)
        return(self.data)

    """
    @brief Emit signal Message
    """
    @dbus.service.signal('com.qualcomm.qti.adk.Events1')
    def Message(self, message1, message2, message3):
        # The message signal is emitted when this method exits
        pass

    """
    @brief Construct Message signal and send
    @return msg
    """
    @dbus.service.method('com.qualcomm.qti.adk.Events1')
    def emitMessage(self):
        print("Message Emitter: arg1 -> %s, arg2 -> %s, and arg3 -> %s" % (getattr(self.msg, self.arg1).__module__.split('.')[0], getattr(self.msg, self.arg1).__module__.split('.')[1][:-4], self.arg2.encode()))
        self.Message(getattr(self.msg, self.arg1).__module__.split('.')[0], getattr(self.msg, self.arg1).__module__.split('.')[1][:-4], self.get_complex_arg)
        return 'Message emitted'

    """
    @brief Exit event loop
    """
    def Exit(self):
        loop.quit()

if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] is '--h' or  sys.argv[1] is '--help' or sys.argv[1] is '-help' or  sys.argv[1] is '-h':
        print ("""ADKIPC SEND TOOL(usage) - To Emit Message onto dBus
              python /usr/bin/adkipc-send.py arg1(mandatory) arg2(optional) -arg3(optional) -arg4(optional) -arg5(optional) -arg6(optional)
              arg1: Module name (example: connectivity_wifi_disable etc)
              arg2: Command Key:Value pair - example: "{'set': True}"                                            )
              arg3: (-m)dBus monitor (example: -m option will enable the dBus monitoring (default set for 5sec)
              arg4: (-t)dBus monitor timeout (example: -t option will override the dBus monitoring time)
              arg5: (-e)Don't export dBus session (example: -e option will run export $(cat /tmp/dbus-session))
              arg6: (-v)verbose (example: -v option to show full dBus monitor log)
              Example Message:
              python3 /usr/bin/adkipc-send.py connectivity_wifi_enable
              python3 /usr/bin/adkipc-send.py connectivity_wifi_connect "{'ssid': 'abc', 'password': 'xyz', 'homeap': True}" -m -t 3""")
        sys.exit()

    from optparse import OptionParser
    parser = OptionParser()
    parser.add_option("-m", dest="monitor", action='store_true', default=False,
                      help="Monitor dBus", metavar="dBUSMonitor")
    parser.add_option("-t", dest="monitor_timeout", action='store', default="5",
                      help="Monitor dBus for specified time period")
    parser.add_option("-e", dest="export_dBus_session", action='store_true', default=True,
                      help="don't export $(cat /tmp/dbus-session)")
    parser.add_option("-v", dest="verbose", action='store_true', default=False,
                      help="Show full dBus monitor log")

    (options, args) = parser.parse_args()

    #Emit Message
    if (len(args) == 1 or args[1] is " " or args[1] is ""):
        arg2 = "{'set': True}"
    else:
        arg2 = args[1]

    def read_system_file(file=None):
        if file is None:
            print ("No file provided")
            ret = False
        else:
            if os.path.isfile(file):
                fd = open(file,"r")
                ret = fd.readlines()
                fd.close()
            else:
                print ("WARNING: export dbus_session failed")
                print ("Please manually run export $(cat /tmp/dbus-session)")
                ret = False
        return(ret)

    if options.export_dBus_session:
        print ("**** Setting the dBus session environment ****")
        dbus_env = read_system_file('/tmp/dbus-session')
        if dbus_env is not False:
            address = dbus_env[0].split('=',1)
            pid = dbus_env[1].split('=')
            os.putenv(address[0],address[1].strip('\n'));os.putenv(pid[0],pid[1].strip('\n'))
        else:
            print ("Error: reading /tmp/dbus-session file")

    if options.monitor:
        sig = dbus_monitor(timeout=options.monitor_timeout).setup()
        sig.start()
        time.sleep(1)
        dBusSignal(args[0], arg2)()
        sig.join()
        if options.monitor:
            ret_mon = read_system_file(DBUS_MONITOR_FILE)
            if ret_mon is not False:
                try:
                    ret_dbus_mon = dbus_monitor().convert_to_python(ret_mon)
                except:
                    print ("Error: No message from /com/qualcomm/qti/adk1 in dBus log file at /data/dbus-send-response.log")
                    exit(0)
                if options.verbose:
                    print ("**** Verbose Enabled ****")
                    print (ret_dbus_mon)

                response_seq = 1
                print ("**** Message Response ****")
                for data in range(len(ret_dbus_mon)):
                    for key, value in ret_dbus_mon[data].items():
                        if key is "args_list":
                            print ("Response(%s) on dBUS:-> %s" % (response_seq, value))
                            response_seq = response_seq + 1
                (manager,module,ret_msg) = dbus_monitor().get_status(ret_dbus_mon)
                print ("manager = %s, module = %s, payload=%s" % (manager,module,ret_msg))
            else:
                print ("Error: Reading dBus monitor log")
    else:
        dBusSignal(args[0], arg2)()
