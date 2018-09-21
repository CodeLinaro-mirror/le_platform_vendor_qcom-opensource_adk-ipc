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
python /usr/bin/adkipc-send.py arg1(mandatory) arg2(mandatory) arg3(optional) -arg4(optional) -arg5(optional) -arg6(optional)
              arg1: Manager name (example: connectivity, led, button etc)
              arg2: Command name (example: wifi.enable, led.pattern etc)
              arg3: Command Key:Value pair (example: 'ssid':"String('Null', variant_level=1)",
                                             'password':"String('Null', variant_level=1)",
                                             'auth':"String('Null', variant_level=1)")
              arg4: (-m)dBus monitor (example: -m option will enable the dBus monitoring (default set for 5sec)
              arg5: (-t)dBus monitor timeout (example: -t option will override the dBus monitoring time)
              arg6: (-e)export dBus session (example: -e option will run export $(cat /tmp/dbus-session))
              arg7: (-v)verbose (example: -v option to show full dBus monitor log)
              Note: Make sure you export dbus session (export $(cat /tmp/dbus-session)) before emitting any message or use -e option.
              Example Message:
              python /usr/bin/adkipc-send.py connectivity wifi.enable
              python /usr/bin/adkipc-send.py connectivity wifi.disable -e
              python /usr/bin/adkipc-send.py connectivity wifi.enable -m -t 3
              python ipc.py connectivity wifi.connect "{'ssid':String('vt', variant_level=1), 'password':String('Null', variant_level=1), 'auth':String('Null', variant_level=1)}"
              python /usr/bin/adkipc-send.py led led.pattern "{'pattern': String(1, variant_level=1)}" -m
Example call from other script
adkipc_send_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.append(adkipc_send_dir + "adkipc-send")
send = __import__('adkipc-send')
send.dBusSignal("arg1", "arg2", "arg3")()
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
#from dbus import UTF8String
from dbus import Struct
from dbus import Array,ByteArray
from dbus import Dictionary as Dict
try:
    import gobject
except:
    from gi.repository import GObject as gobject

DBUS_MONITOR_FILE = '/data/dbus-send-response.log'

class dbus_monitor(object):
    def __init__(self, filter='/com/qualcomm/qti/adk1', timeout=5):
        self.filter = filter
        self.timeout = timeout

    def setup(self):
        sig = threading.Thread(target=self.monitor)
        return sig

    def monitor(self):
        command = "/usr/bin/adkipc-monitor.py -w %s -f %s -t %s" % (DBUS_MONITOR_FILE, self.filter, self.timeout)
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
                   int: int,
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
            for key, value in list(input_list.items()):
                new_key = convert_item(key)
                new_value = convert_item(value)
                if new_key != "key" and new_value != "Null":
                    new_dict[new_key] = new_value
            return new_dict

        return convert_item(payload)

class dBusSignal(dbus.service.Object):
    """
    @brief Constructor function - Object representing signal emitter
    @param conn - session bus object, args -command line  parameters, object_path
    @return
    """
    def __init__(self, arg1, arg2, arg3, object_path='/com/qualcomm/qti/adk1', event_timeout = 1):
        self.arg1 = arg1
        self.arg2 = arg2
        self.arg3 = arg3
        self.event_timeout = event_timeout
        self.data = dbus.Dictionary()
        try:
            DBusGMainLoop(set_as_default=True)
            self.session_bus = dbus.SessionBus()
            dbus.service.Object.__init__(self, self.session_bus, object_path)
        except KeyError:
            print("Can't register the object-path handler for '/com/qualcomm/qti/adk1': there is already a handler - continue")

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
    @brief Covert the argument 3 payload into python dbus acceptable format
    @param
    @return data - comandline argument 3 string is coverted to python object
    """
    @property
    def get_complex_arg(self):
        if self.arg3.startswith('{'):
            exec("""self.data=%s""" % self.arg3)
        else:
            exec("""self.data={%s}""" % self.arg3)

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
        print("Message Emitter: arg1 -> %s, arg2 -> %s, and arg3 -> %s" % (self.arg1, self.arg2, self.get_complex_arg))
        self.Message(self.arg1, self.arg2, self.get_complex_arg)
        return 'Message emitted'

    """
    @brief Exit event loop
    """
    def Exit(self):
        loop.quit()

if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[1] is '--h' or  sys.argv[1] is '--help' or sys.argv[1] is '-help' or  sys.argv[1] is '-h':
        print("""ADKIPC SEND TOOL(usage) - To Emit Message onto dBus
        python /usr/bin/adkipc-send.py arg1(mandatory) arg2(mandatory) arg3(optional) -arg4(optional) -arg5(optional) -arg6(optional) arg7(optional)
        arg1: Manager name (example: connectivity, led, button etc)
        arg2: Command name (example: wifi.enable, led.pattern etc)
        arg3: Command Key:Value pair(example:'ssid':String('Null', variant_level=1),
                                             'password':String('Null', variant_level=1),
                                             'auth':String('Null', variant_level=1))
        arg4: (-m)dBus monitor (example: -m option will enable the dBus monitoring (default set for 5sec)
        arg5: (-t)dBus monitor timeout (example: -t option will override the dBus monitoring time)
        arg6: (-e)export dBus session (example: -e option will run export $(cat /tmp/dbus-session))
        arg7: (-v)verbose (example: -v option to show full dBus monitor log)
        Note: Make sure you export dbus session (export $(cat /tmp/dbus-session)) before emitting any message or use -e option.
        Example Message:
        python /usr/bin/adkipc-send.py connectivity wifi.enable
        python /usr/bin/adkipc-send.py connectivity wifi.disable -e
        python /usr/bin/adkipc-send.py connectivity wifi.enable -m
        python /usr/bin/adkipc-send.py led led.pattern "{'pattern': String(1, variant_level=1)}" -m -t 10""")
        sys.exit()

    from optparse import OptionParser
    parser = OptionParser()
    parser.add_option("-m", dest="monitor", action='store_true', default=False,
                      help="Monitor dBus", metavar="dBUSMonitor")
    parser.add_option("-t", dest="monitor_timeout", action='store', default="5",
                      help="Monitor dBus for specified time period")
    parser.add_option("-e", dest="export_dBus_session", action='store_true', default=False,
                      help="export $(cat /tmp/dbus-session)")
    parser.add_option("-v", dest="verbose", action='store_true', default=False,
                      help="Show full dBus monitor log")

    (options, args) = parser.parse_args()

    #Emit Message
    if (len(args) == 2 or args[2] is " " or args[2] is ""):
        arg3 = "{'key': String('Null', variant_level=1)}"
    else:
        arg3 = args[2]

    def read_system_file(file=None):
        if file is None:
            print("No file provided")
            ret = False
        else:
            if os.path.isfile(file):
                fd = open(file,"r")
                ret = fd.readlines()
                fd.close()
            else:
                print("%s not a file" % file)
                ret = False
        return(ret)

    if options.export_dBus_session:
        print("**** Setting the dBus session environment ****")
        dbus_env = read_system_file('/tmp/dbus-session')
        if dbus_env is not False:
            address = dbus_env[0].split('=',1)
            pid = dbus_env[1].split('=')
            os.putenv(address[0],address[1].strip('\n'));os.putenv(pid[0],pid[1].strip('\n'))
        else:
            print("Error reading /tmp/dbus-session file")

    if options.monitor:
        sig = dbus_monitor(timeout=options.monitor_timeout).setup()
        sig.start()
        time.sleep(1)
        dBusSignal(args[0], args[1], arg3)()
        sig.join()
        ret_mon = read_system_file(DBUS_MONITOR_FILE)
        if ret_mon is not False:
            ret_dbus_mon = dbus_monitor().convert_to_python(ret_mon)
            if options.verbose:
                print("**** Verbose Enabled ****")
                print(ret_dbus_mon)
            response_seq = 1
            print("**** Message Response ****")
            for data in range(len(ret_dbus_mon)):
                for key, value in ret_dbus_mon[data].items():
                    if key is "args_list":
                        print("Response(%s) on dBUS:-> %s" % (response_seq, value))
                        response_seq = response_seq + 1
        else:
            print("Error reading dBus log")
    else:
        dBusSignal(args[0], args[1], arg3)()



