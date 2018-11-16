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
@file $File: LE.UM.1.3/adk/adk-ipc/tools/adkipc-monitor.py
@ingroup
@brief
This python tool is for dBus monitor.
@version $Change:
@details
@b Description
This python tool is for dBus monitor.
It's capable of
 - Monitoring dBus signals
 - Filters signals 
 - Store dbus siganls to local file
 - Set timeout for dBus monitor
@b Usage
$File: @file $File: LE.UM.1.3/adk/adk-ipc/tools/adkipc-monitor.py
Example:
python adkipc-monitor.py
#Set filter
adkipc-monitor.py -f /com/qualcomm/qti/adk1
#Store to file
adkipc-monitor.py -w log.txt
#Set timeout in sec
adkipc-monitor.py -t 30
#Set verbose -v for all dbus messages
adkipc-monitor.py -v
"""

import sys
import os
import time
from optparse import OptionParser

try:
    import dbus
    import dbus.service
except:
    print("Install dbus-1-python.rpm")
try:
    import gobject
except:
    from gi.repository import GObject as gobject

from dbus.mainloop.glib import DBusGMainLoop
DBusGMainLoop(set_as_default=True)

sys.path.append(os.path.abspath('/data/messages_python'))
from messages_pb2 import AdkMessage

# distinguish msgo: message object, and msgd: message dictionary (made from the object)
TYPE = ["-", "Call", "Return", "Error", "Signal",]
ARROW = ["?", "=>", ">>", "=>>", "=>*",]
LOOP = None

def default(abbr, val, defval):
    if (val != defval):
        return "%s: %s" % (abbr, val)
    else:
        return ""

def msgd_printer(m):
    if options.verbose:
        print (m["TIME"], TYPE[m["type"]], default("S", m["serial"], 0), default("RS", m["reply_serial"], 0), default("NR", m["no_reply"], False), \
            m["sender"], "->", m["destination"], default("AS", m["auto_start"], True), default("ERR", m["error_name"], None))
    print ("  ", m["path"], "%s.%s(%s) ((%s))" % (m["interface"], m["member"], ",".join(map(str, m["args_list"])), m["signature"]))
    data = process_dbus_data(m["args_list"])
    (manager,module,ret_msg) = get_status(data)
    print ("\n manager--> %s, message --> %s, payload -->%s\n" % (manager,module,ret_msg))
    if not "False" in str(options.output):
        if getattr(ret_msg, str(options.output)).HasField('status'):
            if getattr(ret_msg, str(options.output)).status == "success":
                print ("SUCCESS: expected message received")
                gobject.timeout_add(200, quit, LOOP)
                #os._exit(1)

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

def get_status(data):
    if len(data):
        items = str(data[2]['proto'])[11:-50].split(',')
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
        return(data[0],data[1],ret_msg)

class dBus_Monitor:
    class Output:
        def start(self):
            pass
        def msgd_handler(self, msgd):
            pass
        def stop(self):
            pass

    class Handler(Output):
        def __init__(self, msgd_handler):
            """msgd_handler: callable"""
            self.msgd_handler = msgd_handler

    class Recorder(Output):
        def __init__(self, fname):
            self.fname = fname

        def start(self, mode="w"):
            self.f = open(self.fname, mode)
            if mode == "w":
                self.f.write("[\n")

        def msgd_handler(self, msgd):
            self.f.write(str(msgd)+",\n")
            self.stop()
            self.start('a')

        def stop(self):
            self.f.close()

    class Filter(Output):
        def __init__(self, filter, out):
            self.filter = filter
            self.out = out

        def start(self):
            self.out.start()

        def msgd_handler(self, msgd):
            if self.match(msgd):
                self.out.msgd_handler(msgd)

        def stop(self):
            self.out.stop()

        def match(self, msgd):
            # Match substring in msgd python representation
            return repr(msgd).find(self.filter) != -1

    class NotFilter(Filter):
        def msgd_handler(self, msgd):
            if not self.match(msgd):
                self.out.msgd_handler(msgd)

    class Input:
        def start(self):
            pass

        def run(self):
            self.start()
            self.out.start()
            self.run_inner()
            self.out.stop()
            self.stop()

        def run_inner(self):
            pass

        def stop(self):
            pass

    class Monitor(Input):
        def __init__(self, which_bus, out):
            """which_bus: "system" or "session"
            out: Output"""
            if which_bus == "system":
                self.bus = dbus.SystemBus()
            else:
                self.bus = dbus.SessionBus()
                self.out = out

        def start(self):
            self.bus.add_match_string("")
            self.bus.add_message_filter(self.msg_filter)

        def stop(self):
            self.bus.remove_message_filter(self.msg_filter)
            self.bus.remove_match_string("")

        def msgd_maker(self, m):
            items = ["args_list", "auto_start", "destination", "error_name",
                 "interface", "member", "no_reply", "path", "reply_serial",
                 "sender", "serial", "signature", "type",]
            c = "{\n"
            for i in items:
                c = c + " '%s': m.get_%s(),\n" % (i, i)
            c = c + "}\n"
            try:
                dump = eval(c)
            except Exception as e:
                if options.verbose:
                    print (c)
                    print (e)
            dump["TIME"] = time.time()
            return dump

        # msg is dbus.lowlevel.Message
        def msg_filter(self, abus, msg):
            try:
                msgd = self.msgd_maker(msg)
                self.out.msgd_handler(msgd)
            # exceptions in signal handlers are eaten by the bindings,
            except Exception as e:
                if options.verbose:
                    print (e)

        def run_inner(self):
            loop = gobject.MainLoop()
            LOOP = loop
            if options.timeout is not None:
                print ("Monitoring will stop in %s sec" % options.timeout)
                gobject.timeout_add(int(options.timeout) * 1000, quit, loop)
            else:
                print ("Press Ctrl-C to stop.")
            loop.run()


if __name__ == '__main__':
    op = OptionParser()

    # INPUT
    op.add_option("-b", "--bus", dest="bus",
              help="monitor messages from the bus")
    op.add_option("-r", "--read", dest="read",
              help="read messages from file")

    # OUTPUT
    op.add_option("-p", "--print", dest="printer", action="store_true", default=False,
              help="print seen messages")
    op.add_option("-w", "--write", dest="writeto",
              help="write seen messages to file")
    op.add_option("-v", "--verbose", dest="verbose", action="store_true", default=False,
              help="debug logs")

    # FILTERS
    op.add_option("-f", "--filter", dest="filter",
              help="pass only matching messages", default='/com/qualcomm/qti/adk1')
    op.add_option("-F", "--notfilter", dest="notfilter",
              help="pass only nonmatching messages")

    #TIMEOUT
    op.add_option("-t", "--timeout", default=None,
              help="Timeout for dBus monitor")

    op.add_option("-o", "--output", default="False",
              help="Output message")

    (options, args) = op.parse_args()
    if options.timeout is None and not "False" in str(options.output):
        options.timeout = 20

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
                print ("%s not a file" % file)
                ret = False
        return(ret)

    print ("**** Setting the dBus session environment ****")
    dbus_env = read_system_file('/tmp/dbus-session')
    if dbus_env is not False:
        address = dbus_env[0].split('=',1)
        pid = dbus_env[1].split('=')
        os.putenv(address[0],address[1].strip('\n'));os.putenv(pid[0],pid[1].strip('\n'))
    else:
        print ("WARNING: export dbus_session failed")
        print ("Please manually run export $(cat /tmp/dbus-session)")

    if options.writeto != None:
        out = dBus_Monitor.Recorder(options.writeto)
    elif options.printer:
        out = dBus_Monitor.Handler(msgd_printer)
    else:
        out = dBus_Monitor.Handler(msgd_printer)

    if options.filter != None:
        out = dBus_Monitor.Filter(options.filter, out)
    if options.notfilter != None:
        out = dBus_Monitor.NotFilter(options.notfilter, out)

    if options.bus != None:
        input = dBus_Monitor.Monitor(options.bus, out)
    elif options.read != None:
        input = dBus_Monitor.Reader(options.read, out)
    else:
        input = dBus_Monitor.Monitor("session", out)
    try:
        input.run()
    except:
        pass
