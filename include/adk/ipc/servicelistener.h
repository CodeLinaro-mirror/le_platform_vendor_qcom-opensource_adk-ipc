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

#ifndef INCLUDE_ADK_IPC_SERVICELISTENER_H_
#define INCLUDE_ADK_IPC_SERVICELISTENER_H_

#include <map>
#include <string>
#include <tuple>
#include <sdbus-c++/Types.h>

typedef sdbus::Variant AdkVariant;
typedef std::tuple<std::string, std::string,
                             std::map<std::string, AdkVariant>> AdkMessageSignalPayload;

namespace adk {
namespace ipc {

typedef std::function<void(AdkMessageSignalPayload &)> Callback_t;

/**
 * @brief Listener is an abstract specialized class
 * to proxy "/com/qualcomm/qti/adk1" D-Bus objects on the bus.
 * It allows connection to the session bus and subscription
 * of Message and Status signals listeners on the bus.
 */

class Listener {

 public:

  virtual ~Listener() = default;

  /**
    * @brief LaunchConnection should be called after the specialized derived
    * service instantiation to properly initialize the connection to the ADK bus.
    * It will explicitly request a dbus connection name for this module and it
    * will generate a call to SubscribeSignalListeners()
    * @return false if an error condition prevents the service from being
    * successfully launched, true otherwise.
    */
  virtual bool LaunchConnection();

  /**
   * @brief ListenMessageSignalWithArgs allows clients to subscribe listeners
   * to specific Message signals
   * @param callback The callback to be invoked when the signal is emitted.
   * @return None
   */
  virtual void ListenMessageSignalWithArgs(const Callback_t& callback);

 protected:
  /**
  * @brief Constructs an instance of Emitter
  * @param servname Service Name to be registered
  */
  explicit Listener(const std::string& servname);

  // Explicitly disable copy and assignment operators
  Listener(const Listener&) = delete;
  Listener& operator=(const Listener&) = delete;

  /**
    * @brief StartSignalListeners must be implemented by derived classes.
    * It will be called after dbus initialization has been completed to allow
    * initalization of the derived service.
    * The implementation of this method should not block.
    * @return false if an error condition prevents this service from being
    * ready to start listening, true otherwise.
    */
  virtual bool StartSignalListeners() = 0;

 private:
  const std::string servicename_;

};
}  // namespace ipc
}  // namespace adk
#endif  // INCLUDE_ADK_IPC_SERVICELISTENER_H_

