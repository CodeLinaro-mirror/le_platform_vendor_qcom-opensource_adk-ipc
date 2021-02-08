/*
Copyright (c) 2018-2021, The Linux Foundation. All rights reserved.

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
*/

#include <map>
#include <string>
#include <tuple>
#include <iostream>

#include <unistd.h>
#include "adk/ipc/servicelistener.h"
#include "adk/ipc/traits.h"
#include <sdbus-c++/sdbus-c++.h>

namespace adk {
namespace ipc {

std::unique_ptr<sdbus::IConnection> lconn;
std::unique_ptr<sdbus::IProxy> lconnProxy;

Listener::Listener(const std::string& servname)
    : servicename_(servname) {}

bool Listener::LaunchConnection() {
    std::cout << "Listener::LaunchConnection()" << std::endl;

    try {
        lconn = sdbus::createSessionBusConnection(servicename_.c_str());
        lconn->enterEventLoopAsync();
    }
    catch(const sdbus::Error& e) {
        std::cout << "Got error " << e.getName() << " with message " << e.getMessage() << std::endl;
    }
    return StartSignalListeners();
}

void Listener::ListenMessageSignalWithArgs(const Callback_t& callback) {

    const char* objectPath = Traits::object_path();
    lconnProxy = sdbus::createProxy(*lconn, servicename_, objectPath);

    const char* interfaceName = Traits::interface_name();

    lconnProxy->uponSignal("Message").onInterface(interfaceName).call(
        [callback](std::string& arg0,std::string& arg1, std::map<std::string,AdkVariant>& variant_map){

            auto msg = std::make_tuple(arg0, arg1, variant_map);
            callback(msg);
        }
    );

    lconnProxy->finishRegistration();
}

}  // namespace ipc
}  // namespace adk
