/*
Copyright (c) 2018,2021, The Linux Foundation. All rights reserved.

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
#include <iostream>

#include "adk/ipc/serviceemitter.h"
#include "adk/ipc/traits.h"
#include <sdbus-c++/sdbus-c++.h>

namespace adk {
namespace ipc {

std::unique_ptr<sdbus::IConnection> econn;
std::unique_ptr<sdbus::IObject> emitterObj;

Emitter::Emitter(const std::string& servname)
    : servicename_(servname) {}

bool Emitter::LaunchConnection() {
    std::cout << "Emitter::LaunchADKConnection()" << std::endl;

    try {
        econn = sdbus::createSessionBusConnection(servicename_.c_str());
        econn->enterEventLoopAsync();
    }
    catch(const sdbus::Error& e) {
        std::cout << "Got error " << e.getName() << " with message " << e.getMessage() << std::endl;
    }

    if (RegisterSignal()) {
        return StartServerService();
    }

    return false;
}

bool Emitter::RegisterSignal(){

    // Create emitter D-Bus object.
    const char* objectPath = Traits::object_path();
    emitterObj = sdbus::createObject(*econn, objectPath);
    std::cout << "Enter Emitter::RegisterSignal() " << std::endl;
    try {
        // Register D-Bus signal on the emitter object, and exports the object.
        const char* interfaceName = Traits::interface_name();
        emitterObj->registerSignal("Message").onInterface(interfaceName).withParameters<std::string, std::string, std::map<std::string, AdkVariant>>();
        emitterObj->finishRegistration();
    }
    catch(const sdbus::Error& e) {
        std::cout << "Got error " << e.getName() << " with message " << e.getMessage() << std::endl;
        return false;
    }
    return true;
}


bool Emitter::EmitMessageSignal(std::string arg0, std::string arg1, std::map<std::string,AdkVariant> variant_map){

    std::cout << "Emitter::EmitMessageSignal()" << std::endl;

    try{
        const char* interfaceName = Traits::interface_name();
        emitterObj->emitSignal("Message").onInterface(interfaceName).withArguments(arg0,arg1,variant_map);
    }
    catch(const sdbus::Error& e){
        std::cout << "Got error " << e.getName() << " with message " << e.getMessage() << std::endl;
    }
    return true;
}

}  // namespace ipc
}  // namespace adk
