# The Safera Stove Guard BTE Protocol

The Safera Stove Guard BTE protocol exposes the proprietary service
`0000f00d-1212-efde-1523-785fef13d123`, this is also how a safera BTE device
can be detected.

It also exposes the standard `0000180a-0000-1000-8000-00805f9b34fb` service
(Device Information), and the member-assigned
`0000fe59-0000-1000-8000-00805f9b34fb` (Nordic Secure DFU, Device Firmware
Updates). The DFU service will not be covered here. The standard Device
Information service typically looks like this:

* `00002a29` -> "_Safera Oy_" (Manufacturer Name)
* `00002a24` -> "_IFU10B-PRO_" (Model Number)
* `00002a25` -> "_xx00-0000-xx00-00xx_" (Serial Number)
* `00002a27` -> "_2.1.127.0_" (Hardware Revision)
* `00002a26` -> "_9_" (Firmware Revision)
* `00002a28` -> "_66_" (Software Revision)

## Hardware Revision

The Hardware Revision number is interpreted like this:
`<major>.<minor>.<capabilities>.<mech_variant>`.

In the app, this is shown as `<major>.<minor>`.

### Major hardware version

The major version number indicates the main hardware version of the device.

Here is a table indicating known major versions and their device
type/functionality:

| hwMajor | StoveGuard | CookerHood | HomeCookerHood | ProCookerHood | Hub | SmallRemote | AQSensor | SenseI | SenseB | Battery | Accelerometer |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 |  |  |  |  |  |  |  | ✓ |  |  |  |
| 2 | ✓ |  |  |  |  |  |  |  | ✓ | ✓ | ✓ |
| 3 | ✓ | ✓ | ✓ |  |  |  |  |  |  |  | ✓ |
| 4 |  |  |  |  |  | ✓ |  |  |  | ✓ |  |
| 5 |  | ✓ |  | ✓ |  |  |  |  |  |  | ✓ |
| 6 |  | ✓ |  | ✓ | ✓ |  |  |  |  |  | ✓ |
| 7 | ✓ | ✓ | ✓ |  |  |  |  |  |  |  | ✓ |
| 8 |  | ✓ |  | ✓ |  |  |  |  |  |  | ✓ |
| 9 |  | ✓ |  | ✓ | ✓ |  |  |  |  |  | ✓ |
| 10 | ✓ |  |  |  |  |  |  |  | ✓ | ✓ | ✓ |
| 12 |  |  |  |  |  |  | ✓ |  |  | ✓ | ✓ |

### Minor hardware version

The minor hardware version presumably indicates a minor revision of the
hardware.

### Hardware capabilities

The capabilities byte is a bitfield indicating which hardware capabilities are
present. The value has been observed to include 257, so it encodes more than a
byte of values.

The bits are interpreted according to this table:

| Bit | Bit mask | Capability |
| --- | --- | --- |
| 0 | `0x0001` | VALID |
| 1 | `0x0002` | WIFI |
| 2 | `0x0004` | LPC_V1 (Supports TVOC and particles) |
| 3 | `0x0008` | Z_MOD (Supports TVOC sensor) |
| 4 | `0x0010` | TOF |
| 5 | `0x0020` | MIC |
| 6 | `0x0040` | EMF |
| 7 | `0x0080` | HOOD |
| 8 | `0x0100` | (unknown) |

### Mechanical variant

This seems to indicate a different look of the device, and is used in the app
to select different images of the device to present to the user.

## Exposed characteristics

The proprietary `f00d` service exposes the characteristics below.

Documented, fully or partially:
* `0000beef-1212-efde-1523-785fef13d123` ("beef"): SENSOR_REPORT (BLE: Read, Notify)
* `0000abcf-1212-efde-1523-785fef13d123` ("abcf"): EVENT_LOG (BLE: Read, Notify)
* `0000babe-1212-efde-1523-785fef13d123` ("babe"): DEVICE_COMMAND (BLE: Read, Write)
* `0000abdf-1212-efde-1523-785fef13d123` ("abdf"): DAY_STATISTICS (BLE: Read, Notify)
* `0000abd1-1212-efde-1523-785fef13d123` ("abd1"): CLOUD_WIFI_STATUS (BLE: Read, Notify)
* `0000abd2-1212-efde-1523-785fef13d123` ("abd2"): GDT_DATA (BLE: Read, Write, Notify)
* `0000abd3-1212-efde-1523-785fef13d123` ("abd3"): GDT_COMMAND (BLE: Read, Write)
* `0000abd4-1212-efde-1523-785fef13d123` ("abd4"): DCV_SENSOR_REPORT (BLE: Read, Notify)
* `0000dcba-1212-efde-1523-785fef13d123` ("dcba"): READ_SETTINGS (BLE: Read)
* `0000abba-1212-efde-1523-785fef13d123` ("abba"): WRITE_SETTINGS (BLE: Read, Write)

Not yet documented:
* `0000abcd-1212-efde-1523-785fef13d123` ("abcd"): LOG (BLE: Read, Notify)
* `0000abce-1212-efde-1523-785fef13d123` ("abce"): VOC (BLE: Read, Notify)
* `0000dcbb-1212-efde-1523-785fef13d123` ("dcbb"): READ_CONFIG_BANK (BLE: Read)

The Safera device can also be coupled with functionality for DCV (Demand
controlled ventilation), when it is integrated with a hood fan. The
DCV_SENSOR_REPORT characteristic is only present when this is the case.

**Note that all multi-byte values are in little-endian byte order, unless
otherwise noted.**

## Characteristic SENSOR_REPORT ("beef")

This is the main sensor data report characteristic, containing sensor data and
important real-time information. If subscribed to, it is notified periodically
(about every second) by the device.

### Record layout

The SENSOR_REPORT characteristic contains a fixed-size record of 54 bytes with
the following layout:

| Offset | Size | Field |
| --- | --- | --- |
| 0 | 2 | `ambient_temperature` |
| 2 | 2 | `surface_temperature` |
| 4 | 2 | `humidity` |
| 6 | 2 | `ambient_light` |
| 8 | 1 | `mounting_height` |
| 9 | 1 | `emf` |
| 10 | 2 | `air_quality_index` |
| 12 | 2 | `particle_index` |
| 14 | 1 | `voc_uba` |
| 15 | 2 | `co2_ppm` |
| 17 | 2 | `tvoc_ppb` |
| 19 | 4 | `miu_status` |
| 23 | 1 | `voc_status` |
| 24 | 1 | `heat_index` |
| 25 | 1 | `connected_accessories` |
| 26 | 1 | `battery_level` |
| 27 | 1 | `seconds_since_ok_press` |
| 28 | 1 | `alarm_status` |
| 29 | 2 | `tilt_angle` |
| 31 | 2 | `pitch_angle` |
| 33 | 1 | `device_state` |
| 34 | 2 | `sensor_errors` |
| 36 | 4 | `device_clock` |
| 40 | 2 | `pcu_errors` |
| 42 | 1 | `unused_1` |
| 43 | 1 | `activity_type` |
| 44 | 1 | `alarm_level` |
| 45 | 1 | `activity_level` |
| 46 | 2 | `power_consumption` |
| 48 | 2 | `unused_2` |
| 50 | 1 | `blec_command` |
| 51 | 1 | `pcu_lqi` |
| 52 | 1 | `pcu_ed` |

### Field details

#### ambient_temperature
- **Size:** 16 bit unsigned
- **Unit:** °C
- **Conversion:** temp = (raw * 0.01) - 50
- **Description:** Ambient temperature.

#### surface_temperature
- **Size:** 16 bit unsigned
- **Unit:** °C
- **Conversion:** temp = (raw * 0.01) - 50
- **Description:** Surface temperature.

Shown as “heat index” in the Safe Cooking page of the app. (Note that this is
different from the "heat index" shown in the Smart Cooking page)

#### humidity
- **Size:** 16 bit unsigned
- **Unit:** %RH
- **Conversion:** humidity = raw / 100
- **Description:** Relative humidity.

#### ambient_light
- **Size:** 16 bit unsigned
- **Unit:** lux (presumed)
- **Conversion:** ambient_light = raw / 32
- **Description:** Ambient light level.

#### mounting_height
- **Size:** 8 bit unsigned
- **Unit:** cm
- **Description:** Mounting height of the sensor.

#### emf
- **Size:** 8 bit unsigned
- **Description:** EMF value (unit/scale unknown).

#### air_quality_index
- **Size:** 16 bit unsigned
- **Description:** Air quality index value.

Many different AQI scales exist. The exact scale used here is not specified,
but the documentation says:

* 0-50: Good
* 51-100: Acceptable
* 101-200: Somewhat polluted
* 201-300: Bad
* 301-400: Very bad
* 401-500: Serious

#### particle_index
- **Size:** 16 bit unsigned
- **Conversion:** particle_index = raw / 5
- **Description:** Particle index value (unit/scale unknown).

#### voc_uba
- **Size:** 8 bit unsigned
- **Unit:** UBA VOC index
- **Conversion:** voc_uba = raw / 20
- **Description:** UBA AQI index value (1-5), or 0 for no data.

#### co2_ppm
- **Size:** 16 bit unsigned
- **Unit:** ppm
- **Description:** CO₂ concentration.

#### tvoc_ppb
- **Size:** 16 bit unsigned
- **Unit:** ppb
- **Description:** Total VOC (Volatile Organic Compounds) concentration.

#### miu_status
- **Size:** 32 bit unsigned
- **Description:** Device status word, details unknown.

The first byte has always been observed to be `0xf8`, and the second byte
`0x00` or `0x01`, with the rest of the bytes being `0x00`. The meaning of this
is unknown.

#### voc_status
- **Size:** 8 bit unsigned
- **Description:** VOC status byte. Details unknown.

This byte has only been observed to be `0x00`. Presumably it indicates no errors
with VOC sensor.

#### heat_index
- **Size:** 8 bit unsigned
- **Conversion:** heat_index = raw * 2
- **Description:** An index indicating the heat level of the cooking pan.

The value as returned is the estimated pan temperature in °C. This value is
shown as "heat index" in the Smart Cooking page of the app. (Note that this is
different from the "heat index" shown in the Safe Cooking page).

#### connected_accessories
- **Size:** 8 bit unsigned
- **Description:** Bitmask indicating connected accessories.

Bit `0x01` indicates PCU connected. Remaining bits are unused as of now.

#### battery_level
- **Size:** 8 bit unsigned
- **Unit:** %
- **Description:** Battery level percentage.

#### seconds_since_ok_press
- **Size:** 8 bit unsigned
- **Unit:** seconds
- **Description:** Seconds since the OK button was last pressed.

If the value would be larger than 255 seconds, 255 (`0xff`) is reported.

#### alarm_status
- **Size:** 8 bit unsigned
- **Description:** Alarm status code or countdown timer.

This field is `0x01` during normal operation, and is `0x00` if the power has
been cut to the stove. If the alarm is sounded, the value will count down each
second from 118 to 104, once every second.

#### tilt_angle
- **Size:** 16 bit signed
- **Unit:** degrees
- **Description:** Forward tilt angle.

A negative value means the top tilts towards the user, and a positive value
means it tilts away.

#### pitch_angle
- **Size:** 16 bit signed
- **Unit:** degrees
- **Description:** Sideways tilt angle.

A negative value means the left side tilts down, and a positive value means the
right side tilts down.

#### device_state
- **Size:** 8 bit unsigned
- **Description:** Device state enum. See Device state below.

#### sensor_errors
- **Size:** 16 bit unsigned
- **Description:** Sensor error, as a bitfield. See Sensor errors below.

#### device_clock
- **Size:** 32 bit unsigned
- **Unit:** seconds
- **Description:** The current value of the internal device clock.

Times reported in the EVENT_LOG characteristic are given in timestamps of the
device clock, and this field can be used to correlate those timestamps to a
known time. The clock seems to start at 0 when the device is first powered on.

#### pcu_errors
- **Size:** 16 bit unsigned
- **Description:** PCU error, as a bitfield. See PCU errors below.

#### unused_1
- **Size:** 8 bit unsigned
- **Description:** Unused. Always observed to be `0x02`.

#### activity_type
- **Size:** 8 bit unsigned
- **Description:** Activity type.

Values observed include 0 (idle) and 2 (cooking).

#### alarm_level
- **Size:** 8 bit unsigned
- **Unit:** %
- **Description:** Alarm level.

While the app will cut this value at 100%, the value of this field can go above
100%. At 100% the alarm sounds.

#### activity_level
- **Size:** 8 bit unsigned
- **Unit:** %
- **Description:** Activity level.

#### power_consumption
- **Size:** 16 bit unsigned
- **Unit:** Watt
- **Description:** Power consumption of the stove.

#### unused_2
- **Size:** 16 bit unsigned
- **Description:** Unused. Always observed to be `0x0000`.

#### blec_command
- **Size:** 8 bit unsigned
- **Description:** BLE command byte. Always observed to be `0x01`.

#### pcu_lqi
- **Size:** 8 bit signed
- **Description:** PCU link quality indicator, always negative.

#### pcu_ed
- **Size:** 8 bit unsigned
- **Description:** PCU energy detect (an RSSI-like metric).

### Device state enum values

| Value | Meaning |
| --- | --- |
| `0x00` | NONE |
| `0x01` | START |
| `0x02` | IDLE |
| `0x03` | SELF_CHECK |
| `0x05` | PAIRING_RCL2 |
| `0x06` | PAIRING_BLE |
| `0x07` | POWEROFF_WARNING |
| `0x08` | POWEROFF |
| `0x09` | FIRE_WARNING |
| `0x0a` | FIRE |
| `0x0b` | LOCKED_WARNING |
| `0x0c` | LOCKED_POWEROFF |
| `0x0d` | LOCKOFF_POWER_CHECK |
| `0x0e` | LOCKOFF_POWER_CHECK_WARN |
| `0x0f` | CURRENT_CAL |
| `0x10` | REMOTE_MAINTENANCE |

### PCU errors bitfield values

| Bit | Bit mask | Error message |
| --- | --- | --- |
| 0 | `0x0001` | Volt Meas |
| 1 | `0x0002` | Cur Meas |
| 2 | `0x0004` | Water Meas |
| 3 | `0x0008` | Processor |
| 4 | `0x0010` | Temp Sensor |
| 5 | `0x0020` | Power Supply |
| 6 | `0x0040` | Relay |
| 7 | `0x0080` | Overheat |
| 8 | `0x0100` | (unused) |
| 9 | `0x0200` | (unused) |
| 10 | `0x0400` | Overcurrent |

### Sensor errors bitfield values

| Bit | Bit mask | Error message |
| --- | --- | --- |
| 0 | `0x0001` | Temp Sensor |
| 1 | `0x0002` | TOF Sensor |
| 2 | `0x0004` | ADC Sensor |
| 3 | `0x0008` | Gas Sensor A |
| 4 | `0x0010` | Gas Sensor B |
| 5 | `0x0020` | Particle Sensor |
| 6 | `0x0040` | Orientation Sensor |
| 7 | `0x0080` | Humidity Sensor |
| 8 | `0x0100` | Orientation |
| 9 | `0x0200` | Battery Low |
| 10 | `0x0400` | Paired PCU missing |
| 11 | `0x0800` | Processor Error |
| 12 | `0x1000` | Sensor Lens Dirty |
| 13 | `0x2000` | Battery Critically Low |
| 14 | `0x4000` | External Memory |
| 15 | `0x8000` | IO Expander |

## Characteristic EVENT_LOG ("abcf")

This characteristic contains a log of recent events recorded by the device. It
corresponds to the time line shown in the Smart Cooking page of the app. If
subscribed to, it is notified when new events are logged by the device.

### Record layout

Each EVENT_LOG payload begins with a 16-bit count, followed by that many
fixed-size event entries.

| Offset | Size | Field |
| --- | --- | --- |
| 0 | 2 | `event_count` |
| 2 | 5 × `event_count` | `events[i]` |

Each `events[i]` entry (5 bytes) has:

| Offset (entry) | Size | Field |
| --- | --- | --- |
| 0 | 1 | `event_type` |
| 1 | 4 | `event_timestamp` |

### Field details

#### event_count
- **Size:** 16 bit unsigned
- **Description:** Number of event entries that follow.

#### events[i]
- **Size:** 5 bytes per entry
- **Description:** Repeating event entry; see subfields.

#### event_type
- **Size:** 8 bit signed
- **Description:** Event type code. See Event type enum values below.

#### event_timestamp
- **Size:** 32 bit unsigned
- **Unit:** seconds (device clock)
- **Description:** Timestamp from the device clock corresponding to the event.

### Event type enum values

| Value | Meaning |
| --- | --- |
| 1 | COOKING_START |
| 2 | HEATING_START |
| 3 | FRYING_START |
| 4 | BOILING_START |
| 5 | GENERAL_ACTION |
| 6 | STEAK_IN |
| 99 | INVESTIGATING |
| 100 | OK_BUTTON_PRESSED |
| 101 | AUX1_BUTTON_PRESSED |
| 102 | AUX2_BUTTON_PRESSED |
| 103 | MIU_STOVE_ALARM |
| 104 | MIU_STOVE_CUTOFF |
| 105 | MIU_EXTINGUISH_ALARM |
| 106 | MIU_EXTINGUISH_DONE |
| 107 | ALARM_RESUMED |
| -56 | CURRENT_FLOW_START |
| -55 | TEMPERATURE_RISE_START |
| -2 | CLOSED_ROUTINE |
| -1 | ROUTINE |

## Characteristic CLOUD_WIFI_STATUS ("abd1")

### Record layout

| Offset | Size | Field |
| --- | --- | --- |
| 0 | 32 | `ssid` |
| 32 | 1 | `rssi` |
| 33 | 1 | `mgr_state` |
| 34 | 1 | `mgr_state_value` |
| 35 | 1 | `wifi_connection_status` |
| 36 | 1 | `cloud_connection_status` |
| 37 | 1 | `last_command_status` |
| 39 | 4 | `last_cloud_timestamp` |
| 43 | 16 | `device_name` |
| 59 | 12 | `version` |
| 71 | 4 | `local_ip` |

### Field details

#### ssid
- **Size:** 32 bytes
- **Unit:** ASCII
- **Conversion:** ASCII, terminator `0x0a`, zero-padded
- **Description:** Wi-Fi SSID string with newline terminator, padded with zeros.

#### rssi
- **Size:** 8 bit signed
- **Unit:** dBm
- **Description:** Wi-Fi RSSI (e.g., `0xa4` → -92 dBm).

#### mgr_state
- **Size:** 8 bit unsigned
- **Description:** Wi-Fi manager state enum.

#### mgr_state_value
- **Size:** 8 bit unsigned
- **Description:** Wi-Fi manager state value/detail.

#### wifi_connection_status
- **Size:** 8 bit unsigned
- **Description:** Wi-Fi connection status enum.

#### cloud_connection_status
- **Size:** 8 bit unsigned
- **Description:** Cloud connection status enum.

#### last_command_status
- **Size:** 8 bit unsigned
- **Description:** Status/result of last Wi-Fi/cloud command.

#### last_cloud_timestamp
- **Size:** 32 bit unsigned
- **Unit:** seconds (Unix epoch)
- **Description:** Unix timestamp for last successful cloud communication.

#### device_name
- **Size:** 16 bytes
- **Unit:** ASCII
- **Conversion:** ASCII, zero-padded
- **Description:** Device name, zero-padded. A typical value is "Sense_AB12EF".

#### version
- **Size:** 12 bytes
- **Unit:** ASCII
- **Conversion:** ASCII, zero-padded
- **Description:** Some unknown version string, zero-padded.

Presumably this is the cloud API version. Only the value `1.1` has been
observed.

#### local_ip
- **Size:** 4 bytes
- **Unit:** IPv4 address
- **Conversion:** Little-endian IPv4 (e.g., `c0 a8 01 63` → `192.168.1.99`)
- **Description:** Local IP address of the device.

## Characteristic DEVICE_COMMAND ("babe")

### Record layout

The DEVICE_COMMAND characteristic contains a fixed-size record of 8 bytes with
the following layout:

| Offset | Size | Field |
| --- | --- | --- |
| 0 | 4 | `command_code` |
| 4 | 4 | `command_param` |

Reading this characteristic returns the last command sent; writing -- the
normal usecase -- sends a new command with the given code and parameter.

### Command codes

These are the known device command codes. Some of the commands have additional
documentation below, where argument and/or purpose is explained.

| Code | Command |
| --- | --- |
| `0x1000` | SET_DAY_STATISTICS_DAY |
| `0x1001` | FORGET_THIS_DEVICE |
| `0x1002` | BT_KEEP_ALIVE |
| `0x1003` | FORCE_ALL_SENSORS_ON |
| `0x1004` | CLEAR_SMART_COOKING_EVENT_LIST |
| `0x1005` | SET_CLOCK_UNIX |
| `0x1006` | SENSOR_BOOST_MODE_1H |
| `0x1007` | SET_PAN_TEMP_ALERT |
| `0x1008` | SET_TIMED_POWER_OFF |
| `0x1009` | SET_IMMEDIATE_POWER_OFF |
| `0x100a` | SET_TIMEZONE |
| `0x100b` | SET_PCU_RADIO_CHANNEL |
| `0x100c` | START_RCL_2_PAIRING |
| `0x100d` | HA_8_SET_BITMASK |
| `0x100e` | HA_8_CLEAR_BITMASK |
| `0x100f` | SET_MIU_LOCK |
| `0x1010` | OPEN_MIU_LOCK |
| `0x1011` | HA_8_WRITE_BITMASK |
| `0x1012` | FORCE_PCU_NODE_INFO_REFRESH |
| `0x1013` | REQUEST_FAST_BLE_MODE |
| `0x1014` | SET_MIU_RCL2_TX_POWER |
| `0x1015` | SET_MIU_BLE_TX_POWER |
| `0x1016` | SET_MIU_WIFI_TX_POWER |
| `0x1017` | SET_PCU_RCL2_TX_POWER |
| `0x1018` | IDENTIFY_DEVICE |
| `0x1019` | HUB_IDENTIFY_NODE |
| `0x101a` | HUB_DELETE_NODE |
| `0x101b` | CONFIG_READ_BANK |
| `0x101c` | PCU_CUR_CAL_START |
| `0x101d` | PCU_CUR_CAL_SELECT_OVEN |
| `0x101e` | PCU_CUR_CAL_SELECT_STOVE |
| `0x101f` | PCU_CUR_CAL_STOP |
| `0x1020` | CHILD_LOCK_ACTIVATE_IF_ENABLED |
| `0x1021` | STOVE_GUARD_TIMERS_CLEAR |
| `0x1022` | LTA_CLEAR_RESET |
| `0x1023` | ZMOD_DISABLE |
| `0x1024` | ZMOD_ENABLE |
| `0x1025` | REQUEST_LOG_DESC |
| `0x1026` | REQUEST_FACTORY_RESET |
| `0x1027` | DAYLOG_SENT_TO_CLOUD |
| `0x1028` | LPC_RESET |
| `0x1029` | EXT_FLASH_RESET |
| `0x102a` | EXCELITAS_RESET |
| `0x102b` | RCL2_SEEK_CHANNEL |
| `0x2001` | SET_HOOD_MOTOR_SPEED_STEP |
| `0x2002` | SET_HOOD_MOTOR1_SPEED_RAW |
| `0x2003` | SET_HOOD_MOTOR2_SPEED_RAW |
| `0x2004` | SET_HOOD_MOTOR_AUTO_MODE |
| `0x2005` | SET_HOOD_LIGHT_PRESET |
| `0x2006` | SET_HOOD_LIGHT_BRIGHTNESS |
| `0x2007` | SET_HOOD_LIGHT_TEMPERATURE |
| `0x2008` | SET_HOOD_LIGHT_AUTO_MODE |
| `0x2009` | SET_HOOD_FILTER_CHANGED |
| `0x200a` | SET_HOOD_LOCK |
| `0x200b` | OPEN_HOOD_LOCK |

#### SET_DAY_STATISTICS_DAY

Param is day number starting at 0.

#### BT_KEEP_ALIVE

Param value is unknown, only `0x3c` has been observed.

#### FORCE_ALL_SENSORS_ON

Param value is unknown, only `0x3c` has been observed.

#### CLEAR_SMART_COOKING_EVENT_LIST

Param is always 0.

#### SET_CLOCK_UNIX

Param is a Unix timestamp (32-bit unsigned integer).

#### SET_IMMEDIATE_POWER_OFF

Param is always 0.

#### SET_TIMEZONE

Param is a timezone offset in seconds, e.g. 3600 for +1 hour.

#### HA_8_SET_BITMASK

This command will turn on bits in a configuration value, according to a bitmask
and a configuration index.

The param is interpreted like this:

| Offset | Size | Field |
| --- | --- | --- |
| 0 | 2 | Always `0x0000` |
| 2 | 1 | Bitmask |
| 3 | 1 | Configuration index |

The configuration index is the same as the offset for the configuration in the
offset table as specified in the READ_SETTINGS characteristic.

#### HA_8_CLEAR_BITMASK

This command will turn off bits in a configuration value, according to a
bitmask and a configuration index. Note that a 1 in the bitmask means that the
corresponding bit will set to 0 in the configuration value.

The param is interpreted like this:

| Offset | Size | Field |
| --- | --- | --- |
| 0 | 2 | Always `0x0000` |
| 2 | 1 | Bitmask |
| 3 | 1 | Configuration index |

The configuration index is the same as the offset for the configuration in the
offset table as specified in the READ_SETTINGS characteristic.

#### HA_8_WRITE_BITMASK

This command will write a value to a configuration value, according to a
bitmask and a configuration index. Only the bits set in the bitmask are written
from the value; other bits are left unchanged.

The param is interpreted like this:

| Offset | Size | Field |
| --- | --- | --- |
| 0 | 1 | Always `0x00` |
| 1 | 1 | Value |
| 2 | 1 | Bitmask |
| 3 | 1 | Configuration index |

The configuration index is the same as the offset for the configuration in the
offset table as specified in the READ_SETTINGS characteristic.

#### REQUEST_FAST_BLE_MODE

Param value is unknown, only `0xb4` has been observed.

#### CONFIG_READ_BANK

Param selects config bank to read, only 2 has been observed. It should be followed by READ_CONFIG_BANK ("dcbb").

## Characteristic GDT_COMMAND ("abd3")

### Record layout

The GDT_COMMAND characteristic contains a fixed-size record of 8 bytes with the
following layout:

| Offset | Size | Field |
| --- | --- | --- |
| 0 | 4 | `gdt_command_code` |
| 4 | 4-6 (?) | `gdt_command_param` |

Reading this characteristic returns the last GDT command sent; writing -- the
normal usecase -- sends a new GDT command with the given code and parameter.

Some GDT commands needs additiona arguments, like SET_DEVICE_NAME. In this
case, the device name is first sent using SEND_GDT_DATA ("abd2"), followed by
the actual command in GDT_COMMAND ("abd3").

Some GDT commands return data, these are then returned after the command is
received in the GDT_DATA ("abd2") characteristic.

GDT likely refers to Google Android Data Transport API.

### GDT Command codes

These are the known GDT command codes. Some of the commands have additional
documentation below, where argument and/or purpose is explained.

| Code | GDT Command |
| --- | --- |
| `0x00000000` | START_WIFI_SCAN |
| `0x00000001` | STOP_WIFI_SCAN |
| `0x00000002` | SET_WIFI_CREDENTIALS |
| `0x00000003` | SET_DAY_STATISTICS_DAY_2 |
| `0x00000004` | SEND_HA8_GROUP |
| `0x00000005` | SEND_WIFI_CLOUD_TEST |
| `0x00000006` | PCU_INFO |
| `0x00000007` | RAW_PCU_REQ |
| `0x00000008` | SET_DEVICE_NAME |
| `0x00000009` | GET_HUB_NODE_NAMES |

#### SET_DAY_STATISTICS_DAY_2

Param is day number starting at 0.

It is not clear how or if the GDT command SET_DAY_STATISTICS_DAY_2 differs from
the device command SET_DAY_STATISTICS_DAY.

#### PCU_INFO

Param is always `0x00000000`.

#### RAW_PCU_REQ

Param is always `0x00000000`.

#### GET_HUB_NODE_NAMES

Param is always `0x00000000`.

## Characteristic DAY_STATISTICS ("abdf")

### Record layout

The DAY_STATISTICS characteristic contains a fixed-size record of 16 bytes with
the following layout:

| Offset | Size | Field |
| --- | --- | --- |
| 0 | 2 | `day_count` |
| 2 | 2 | `temp_ambient_mean` |
| 4 | 2 | `rh_mean` |
| 6 | 2 | `aqi_final_mean` |
| 8 | 2 | `eco2_mean` |
| 10 | 2 | `tvoc_mean` |
| 12 | 2 | `particle_index_mean` |
| 14 | 1 | `alarm_count` |
| 15 | 1 | `cooking_count` |

All values are unsigned. The day to return is selected using the
SET_DAY_STATISTICS_DAY command in DEVICE_COMMAND ("babe").

#### temp_ambient_mean
- **Unit:** °C
- **Conversion:** temp = (raw * 0.01) - 50
- **Description:** Average ambient temperature. A value of 0 indicates no data.

#### rh_mean
- **Unit:** %RH
- **Conversion:** humidity = raw / 100. A value of 0 indicates no data.

## Characteristic DCV_SENSOR_REPORT ("abd4")

### Record layout

Each DCV_SENSOR_REPORT payload begins with a 4 byte header including an
entry_count number, followed by that many fixed-size DCV sensor report entries.

| Offset | Size | Field |
| --- | --- | --- |
| 0 | 1 | `data_version` |
| 1 | 1 | `entry_count` |
| 2 | 2 | `dcv_flags` |
| 4 | 15 × `entry_count` | `dcv_entries[i]` |

Each `dcv_entries[i]` entry (15 bytes) has:

| Offset (entry) | Size | Field |
| --- | --- | --- |
| 0 | 1 | `hub_side_lqi` |
| 1 | 1 | `hub_side_ed` |
| 2 | 1 | `vent_control_final` |
| 3 | 1 | `vent_control_auto` |
| 4 | 1 | `motor_1_speed` |
| 5 | 1 | `stove_guard_alarm` |
| 6 | 1 | `aqi` |
| 7 | 1 | `activity` |
| 8 | 1 | `rht_comfort_level` |
| 9 | 2 | `status_flags` |
| 11 | 2 | `error_flags` |
| 13 | 1 | `sensor_side_lqi` |
| 14 | 1 | `sensor_side_ed` |

### Field details

#### data_version
- **Size:** 8 bit unsigned
- **Description:** Data version. Currently always `0x01`.

#### entry_count
- **Size:** 8 bit unsigned
- **Description:** Number of DCV sensor report entries that follow.

#### dcv_flags
- **Size:** 16 bit unsigned
- Description:** DCV flags bitfield.

The only known flag is bit 0 (`0x0001`), which indicates that multiple DCV
nodes are connected. The client should call the GDT command
`GET_HUB_NODE_NAMES` to get more information about these nodes.

#### dcv_entries[i]
- **Size:** 1 bytes per entry
- **Description:** Repeating event entry; see subfields.

#### hub_side_lqi
- **Size:** 8 bit signed
- **Description:** Hub side link quality indicator, always negative.

#### hub_side_ed
- **Size:** 8 bit unsigned
- **Description:** Hub side energy detect (an RSSI-like metric).

#### vent_control_final
- **Size:** 8 bit unsigned
- **Description:** Vent control, details unknown.

#### vent_control_auto
- **Size:** 8 bit unsigned
- **Description:** Vent control, details unknown.

#### motor_1_speed
- **Size:** 8 bit unsigned
- **Description:** Motor 1 speed value.

#### stove_guard_alarm
- **Size:** 8 bit unsigned
- **Description:** Stove guard alarm status.

#### aqi
- **Size:** 8 bit unsigned
- **Description:** Air quality index value.

#### activity
- **Size:** 8 bit unsigned
- **Description:** Activity level.

#### rht_comfort_level
- **Size:** 8 bit unsigned
- **Description:** RHT (Relative Humidity and Temperature) comfort level.

#### status_flags
- **Size:** 16 bit unsigned
- **Description:** Status flags bitfield.

The only known flag is bit 0 (`0x0001`), which seem to indicate that this DCV
is active or enabled.

#### error_flags
- **Size:** 16 bit unsigned
- **Description:** Error flags bitfield. Details unknown.

#### sensor_side_lqi
- **Size:** 8 bit signed
- **Description:** Sensor side link quality indicator, always negative.

#### sensor_side_ed
- **Size:** 8 bit unsigned
- **Description:** Sensor side energy detect (an RSSI-like metric).

## Characteristic READ_SETTINGS ("dcba")

READ_SETTINGS returns the device configuration as a raw byte array. Every
possible configuration value has an index, which is used as offset in this
array. The index value is also used to refer to this configuration in various
DEVICE_COMMAND commands, such as HA_8_SET_BITMASK, HA_8_CLEAR_BITMASK, and
HA_8_WRITE_BITMASK, and in the WRITE_SETTINGS characteristic.

For some, but not all configuration indices, more information can be found
below the table.

### Record layout

The READ_SETTINGS characteristic contains a fixed-size record of 201 bytes with
the following layout:

| Offset | Configuration name |
| --- | --- |
| `0x00` | `RCL2_SETTINGS` |
| `0x01` | `RCL2_CHANNELS` |
| `0x02` | `RCL2_TX_POWER` |
| `0x03` | `MIU_LOCK_PIN0` |
| `0x04` | `BUTTON1_SHORTCUT` |
| `0x05` | `BUTTON2_SHORTCUT` |
| `0x06` | `EXTRA_MODES_1` |
| `0x07` | `FIRST_TEST_DETECTED` |
| `0x08` | `CHILD_LOCK` |
| `0x09` | `STOVE_TIMER_BITMAP` |
| `0x0a` | `HW_FLAGS_1` |
| `0x0b` | `AUX_MODE` |
| `0x0c` | `BLE_TX_POWER` |
| `0x0d` | `MIU_LOCK_SETTINGS` |
| `0x0e` | `OVEN_TIMER_BITMAP` |
| `0x0f` | `ZMOD_STATUS` |
| `0x10` | `CLOUD_STATUS` |
| `0x11` | `MIU_LOCK_PIN1` |
| `0x12` | `DEMO_MODE` |
| `0x13` | `MIU_LOCK_PIN2` |
| `0x14` | `LARGE_STOVE_DETECTED` |
| `0x15` | `CURRENT_CAL` |
| `0x16` | `CURRENT_LIMIT` |
| `0x17` | `WATER_LIMIT` |
| `0x18` | `CUR_INTEL_ENABLED` |
| `0x19` | `LOCKED_CLOCK_START` |
| `0x1a` | `STOVE_TYPE` |
| `0x1b` | `GEN_INTEL_OPT` |
| `0x1c` | `INDUCTION_OPT` |
| `0x1d` | `CERAMIC_OPT` |
| `0x1e` | `HA8_ALARM_SENS` |
| `0x1f` | `LOCKED_CLOCK_END` |
| `0x20` | `TILT_LOCKED` |
| `0x21` | `TILT_LOCKED_PITCH` |
| `0x22` | `TILT_LOCKED_ROLL` |
| `0x23` | `TILT_TOLERANCE` |
| `0x24` | `MIU_FT_STATE` |
| `0x25` | `ACCEL_SENSOR_CONFIG` |
| `0x26` | `BLE_SETTINGS` |
| `0x27` | `EXTRA_MODES_2` |
| `0x28` | `OVEN_CONNECTION_MODE` |
| `0x29` | `SENSOR_HEIGHT_MANUAL_OVERRIDE` |
| `0x2a` | `STOVE_WIDTH` |
| `0x2b` | `INSTALLATION_GUIDE_DONE` |
| `0x2c` | `FACTORY_RESET_DONE` |
| `0x2d` | `LPC_MODE` |
| `0x2e` | `LPC_CALIB1` |
| `0x2f` | `LPC_CALIB12` |
| `0x30` | `LPC_CALIB13` |
| `0x31` | `LPC_CALIB14` |
| `0x32` | `LPC_DATA_VERSION` |
| `0x33` | `LPC_CALIB15` |
| `0x34` | `LPC_CALIB5` |
| `0x35` | `LPC_CALIB6` |
| `0x36` | `LPC_CALIB7` |
| `0x37` | `LPC_CALIB8` |
| `0x38` | `LPC_CALIBSTATUS` |
| `0x39` | `LPC_CALIB9` |
| `0x3a` | `LPC_CALIB10` |
| `0x3b` | `LPC_CALIB11` |
| `0x3c` | `WIFI_HW_STATUS` |
| `0x3d` | `WIFI_SEND_IMMEDIATELY` |
| `0x3e` | `TIMEZONE_HOURS` |
| `0x3f` | `WIFI_SETTINGS` |
| `0x40` | `AQ_ALARMS_ENABLED` |
| `0x41` | `AQAL_TEMP_MIN` |
| `0x42` | `AQAL_TEMP_MAX` |
| `0x43` | `AQAL_HUM_MIN` |
| `0x44` | `AQAL_HUM_HYS` |
| `0x45` | `AQAL_HUM_MAX` |
| `0x46` | `AQAL_PM_25OK` |
| `0x47` | `AQAL_PM_25MAX` |
| `0x48` | `AQAL_ECO_2OK` |
| `0x49` | `AQAL_ECO_2MAX` |
| `0x4a` | `AQAL_TVOC_OK` |
| `0x4b` | `AQAL_TVOC_MAX` |
| `0x4c` | `SW_UPDATED_MAJOR` |
| `0x4d` | `SW_UPDATED_MINOR` |
| `0x4e` | `WIFI_TX_POWER` |
| `0x4f` | `AQAL_TEMP_HYS` |
| `0x50` | `HOOD_MOTOR1_SETTINGS` |
| `0x51` | `HOOD_MOTOR2_SETTINGS` |
| `0x52` | `HOOD_MOTOR_AUTO_STEP_COOKING_MIN_MAX` |
| `0x53` | `HOOD_MOTOR_AUTO_STEP_AFTER_VENTILATION_MIN_MAX` |
| `0x54` | `HOOD_MOTOR_AUTO_STEP_NO_COOKING_MIN_MAX` |
| `0x55` | `HOOD_MOTOR_SPEED_COUNT` |
| `0x56` | `HOOD_MOTOR1_SPEED0` |
| `0x57` | `HOOD_MOTOR1_SPEED1` |
| `0x58` | `HOOD_MOTOR1_SPEED2` |
| `0x59` | `HOOD_MOTOR1_SPEED3` |
| `0x5a` | `HOOD_MOTOR1_SPEED4` |
| `0x5b` | `HOOD_MOTOR1_SPEED5` |
| `0x5c` | `HOOD_MOTOR1_SPEED6` |
| `0x5d` | `HOOD_MOTOR2_SPEED0` |
| `0x5e` | `HOOD_MOTOR2_SPEED1` |
| `0x5f` | `HOOD_MOTOR2_SPEED2` |
| `0x60` | `HOOD_MOTOR2_SPEED3` |
| `0x61` | `HOOD_MOTOR2_SPEED4` |
| `0x62` | `HOOD_MOTOR2_SPEED5` |
| `0x63` | `HOOD_MOTOR2_SPEED6` |
| `0x64` | `HOOD_LIGHT_SETTING1` |
| `0x65` | `HOOD_LIGHT_SETTING2` |
| `0x66` | `HOOD_LIGHT_STEP_COUNT` |
| `0x67` | `HOOD_STEP1_BRIGHTNESS` |
| `0x68` | `HOOD_STEP2_BRIGHTNESS` |
| `0x69` | `HOOD_STEP3_BRIGHTNESS` |
| `0x6a` | `HOOD_STEP4_BRIGHTNESS` |
| `0x6b` | `HOOD_STEP1_COLOR_TEMPERATURE` |
| `0x6c` | `HOOD_STEP2_COLOR_TEMPERATURE` |
| `0x6d` | `HOOD_STEP3_COLOR_TEMPERATURE` |
| `0x6e` | `HOOD_STEP4_COLOR_TEMPERATURE` |
| `0x6f` | `HOOD_LIGHT_AUTO_STEP_COOKING` |
| `0x70` | `HOOD_LIGHT_AUTO_STEP_AFTER_VENTILATION` |
| `0x71` | `HOOD_LIGHT_AUTO_STEP_HUMAN_ACTIVITY` |
| `0x72` | `HOOD_LIGHT_AUTO_STEP_NONE` |
| `0x73` | `HOOD_LIGHT_COLOR_TEMPERATURE_LOW` |
| `0x74` | `HOOD_LIGHT_COLOR_TEMPERATURE_HIGH` |
| `0x75` | `HOOD_LIGHT_HW_TYPE` |
| `0x76` | `HOOD_LIGHT_PWM_FREQ` |
| `0x77` | `HOOD_LIGHT_BOOST_FACTOR` |
| `0x78` | `HOOD_VALVE_HW_TYPE` |
| `0x79` | `HOOD_VALVE_OP_MODE` |
| `0x7a` | `HOOD_VALVE_DRIVE_TIME_MAX_OPEN` |
| `0x7b` | `HOOD_VALVE_DRIVE_TIME_MAX_CLOSE` |
| `0x7c` | `HOOD_VALVE_MOTOR_STEPS_AVAILABLE` |
| `0x7d` | `HOOD_VALVE_ON_LIMIT` |
| `0x7e` | `HOOD_VALVE_POST_LIMIT_DELAY` |
| `0x7f` | `HOOD_VALVE_CUR_LIMIT_OPEN` |
| `0x80` | `HOOD_VALVE_CUR_LIMIT_CLOSE` |
| `0x81` | `HOOD_VALVE_CUR_LIMIT_HYS` |
| `0x82` | `HOOD_VALVE_VENTILATION_TIMEOUT` |
| `0x83` | `HOOD_VALVE_BR_VENTILATION_TIMEOUT` |
| `0x84` | `HOOD_VALVE_SETTINGS1` |
| `0x85` | `HOOD_FAN_SENSITIVITY` |
| `0x86` | `HOOD_FAN_RAMP_DOWN_SPEED` |
| `0x87` | `HOOD_PIO_VERSION` |
| `0x88` | `HOOD_HUMAN_PRESENCE_DELAY` |
| `0x89` | `HOOD_HUMAN_PRESENCE_SENS` |
| `0x8a` | `HOOD_HAND_WAVE_SENS` |
| `0x8b` | `HOOD_SETTING_VERSION` |
| `0x8c` | `HOOD_AUX_HW_TYPE` |
| `0x8d` | `HOOD_AUX1_TRIGGERS` |
| `0x8e` | `HOOD_AUX2_TRIGGERS` |
| `0x8f` | `HOOD_AUX3_OPTO_TRIGGERS` |
| `0x90` | `HOOD_AUX4_RELAY_TRIGGERS` |
| `0x91` | `HOOD_AUX1_SETTINGS1` |
| `0x92` | `HOOD_AUX2_SETTINGS1` |
| `0x93` | `HOOD_AUX3_SETTINGS1` |
| `0x94` | `HOOD_AUX4_SETTINGS1` |
| `0x95` | `HOOD_AUX1_SETTINGS2` |
| `0x96` | `HOOD_AUX2_SETTINGS2` |
| `0x97` | `HOOD_AUX3_SETTINGS2` |
| `0x98` | `HOOD_AUX4_SETTINGS2` |
| `0x99` | `HOOD_MAIN_TYPE` |
| `0x9a` | `HOOD_CH_FILTER_TIME_ADJ` |
| `0x9b` | `HOOD_GREASE_FILTER_TIME_ADJ` |
| `0x9c` | `HOOD_CH_FILTER_ZERODAY_HIGH` |
| `0x9d` | `HOOD_CH_FILTER_ZERODAY_LOW` |
| `0x9e` | `HOOD_GREASE_FILTER_ZERODAY_HIGH` |
| `0x9f` | `HOOD_GREASE_FILTER_ZERODAY_LOW` |
| `0xa0` | `HOOD_MOTOR_AQ_MODE` |
| `0xa1` | `HOOD_MOTOR_AQ_PM_SPEED2` |
| `0xa2` | `HOOD_MOTOR_AQ_PM_SPEED3` |
| `0xa3` | `HOOD_MOTOR_AQ_PM_SPEED4` |
| `0xa4` | `HOOD_MOTOR_AQ_TVOC_SPEED2` |
| `0xa5` | `HOOD_MOTOR_AQ_TVOC_SPEED3` |
| `0xa6` | `HOOD_MOTOR_AQ_TVOC_SPEED4` |
| `0xa7` | `HOOD_MOTOR_AQ_NO_CO_PM_SPEED1` |
| `0xa8` | `HOOD_MOTOR_AQ_NO_CO_PM_SPEED2` |
| `0xa9` | `HOOD_MOTOR_AQ_NO_CO_PM_SPEED3` |
| `0xaa` | `HOOD_MOTOR_AQ_NO_CO_PM_SPEED4` |
| `0xab` | `HOOD_MOTOR_AQ_NO_CO_TVOC_SPEED1` |
| `0xac` | `HOOD_MOTOR_AQ_NO_CO_TVOC_SPEED2` |
| `0xad` | `HOOD_MOTOR_AQ_NO_CO_TVOC_SPEED3` |
| `0xae` | `HOOD_MOTOR_AQ_NO_CO_TVOC_SPEED4` |
| `0xaf` | `HOOD_MOTOR_AQ_NO_CO_HUM_SPEED2` |
| `0xb0` | `HOOD_MOTOR_AQ_NO_CO_HUM_SPEED4` |
| `0xb1` | `HOOD_MOTOR_AQ_AFTERVENT_PM` |
| `0xb2` | `HOOD_MOTOR_AQ_AFTERVENT_TVOC` |
| `0xb3` | `HOOD_MOTOR_AQ_SETTINGS3` |
| `0xb4` | `HOOD_AUTO_MASTER_ENABLES` |
| `0xb5` | `HOOD_AUTO_SETTINGS1` |
| `0xb6` | `HOOD_AUTO_SETTINGS2` |
| `0xb7` | `HOOD_AFTER_VENTILATION_MIN` |
| `0xb8` | `HOOD_AFTER_VENTILATION_MAX` |
| `0xb9` | `HOOD_GENERAL_SETTING1` |
| `0xba` | `HOOD_GENERAL_SETTING2` |
| `0xbb` | `HOOD_MOTOR_BOOST_TIME_LIMIT` |
| `0xbc` | `HOOD_LIGHT_UI_BUTTON_STEP_SIZE` |
| `0xbd` | `HOOD_MOTOR_UI_BUTTON_STEP_SIZE` |
| `0xbe` | `HOOD_MOTOR_AIGAIN_MODE` |
| `0xbf` | `HOOD_MOTOR_AIGAIN1` |
| `0xc0` | `HOOD_MOTOR_AIGAIN2` |
| `0xc1` | `HOOD_MOTOR_AIGAIN3` |
| `0xc2` | `HOOD_MOTOR_AIGAIN4` |
| `0xc3` | `HOOD_LOCK_PIN0` |
| `0xc4` | `HOOD_LOCK_PIN1` |
| `0xc5` | `HOOD_LOCK_PIN2` |
| `0xc6` | `HOOD_LOCK_SETTINGS` |
| `0xc7` | `HOOD_INSTALLATION_LOCKS` |
| `0xc8` | `COUNT` |

### Field details

#### RCL2_CHANNELS
- **Conversion:** primary_channel = `(raw >> 4) + 0x0b`, secondary_channel = `(raw & 0x0f) + 0x0b`
- **Description:** PCU radio channel.

#### RCL2_TX_POWER
- **Description:** RCL2 transmit power (unit unknown).

#### BUTTON1_SHORTCUT
- **Description:** Shortcut temperature for button 1.

The temperature at which the button 1 shortcut sets the stove guard to
notify on. 0 means the functionality is disabled.

The app only allows setting it to 160, for "Frying fish (160°C)".

#### BUTTON2_SHORTCUT
- **Description:** Shortcut temperature for button 2.

The temperature at which the button 2 shortcut sets the stove guard to
notify on. 0 means the functionality is disabled.

The app only allows setting it to 175 for "Frying a vegan steak (175°C)" and
190 for "Frying a steak (190°C)".

#### EXTRA_MODES_1
- **Description:** Bitfield for extra modes.

Bit `0x02`: Use LDS for PCU shutdown.

#### FIRST_TEST_DETECTED
- **Description:** PCU first test done flag.

The first test is done when this is non-zero.

#### CHILD_LOCK
- **Description:** Bitfield for automatic child lock and extra restrictions

| Bit | Bit mask | Meaning |
| --- | --- | --- |
| 0 | `0x01` | Auto-lock enabled |
| 1 | `0x02` | Button 1 Toggles Child Lock |
| 2 | `0x04` | Extra restriction (CL Seq) |
| 3 | `0x08` | Extra restriction (AR Seq) |
| 4 | `0x10` | Extra restriction (CL SWB) |
| 5 | `0x20` | Extra restriction (AR SWB) |

#### STOVE_TIMER_BITMAP
- **Description:** Accessibility modes 1 bitfield.

| Bit | Bit mask | Meaning |
| --- | --- | --- |
| 0   | `0x01` | Auto-reset enabled |
| 1-3 | `0x0e` | Sound and light preferences |
| 4-6 | `0x70` | Stove timer value |
| 7   | `0x80` | OK button resets timers |

The Sound and light preferences value is interpreted as follows:

| Value | Meaning |
| --- | --- |
| `0` | Normal |
| `1` | Silent mode |
| `2` | Visually impaired mode (Emits beeps every 10 seconds when stove is in use) |
| `3` | Silent and blinkless |

The Stove timer value is interpreted as follows:

| Timer value | Minutes |
| --- | --- |
| `0` | 0 |
| `1` | 10 |
| `2` | 30 |
| `3` | 45 |
| `4` | 60 |
| `5` | 180 |
| `6` | 360 |
| `7` | 720 |

#### HW_FLAGS_1
- **Description:** Hardware flags 1 bitfield.

Note that the bits have inverted logic: a set bit means the feature is disabled.

| Bit | Bit mask | Meaning |
| --- | --- | --- |
| 0 | `0x01` | Unknown |
| 1 | `0x02` | ZMOD disabled |
| 2 | `0x04` | Microphone disabled |

#### AUX_MODE
- **Description:** How should the auxiliary sensor be used.

| Value | Meaning |
| --- | --- |
| 0x0 | DISABLED |
| 0x1 | SIMPLE_NORMAL |
| 0x2 | SIMPLE_INVERSE |

#### BLE_TX_POWER
- **Description:** BLE transmit power.

#### MIU_LOCK_SETTINGS
- **Description:** MIU lock settings bitfield.

A bit set in one of the following positions indicates that the corresponding
functionality is locked from change.

| Bit | Bit mask | Flag |
| --- | --- | --- |
| 0 | `0x01` | INSTALLATION_POSITION_AND_STOVE_TYPE |
| 1 | `0x02` | NEW_PCU_PAIRING |
| 2 | `0x04` | NEW_OTHER_RCL2_PAIRING |
| 3 | `0x08` | ACCESSIBILITY_SETTINGS |
| 4 | `0x10` | WIFI_SETTINGS |
| 5 | `0x20` | AQAL_SETTINGS |
| 6 | `0x40` | NEW_BLUETOOTH_PAIRING |
| 7 | `0x80` | NOT_USED_NOT_LOCKED |

#### OVEN_TIMER_BITMAP
- **Description:** Oven timer settings bitfield.

| Bit | Bit mask | Meaning |
| --- | --- | --- |
| 0 | `0x01` | Temperature safe reset enabled |
| 1-4 | `0x1e` | Unknown |
| 5-7 | `0xe0` | Oven timer value |

The Oven timer value is interpreted as follows:

| Timer value | Minutes |
| --- | --- |
| `0` | 0 |
| `1` | 30 |
| `2` | 60 |
| `3` | 120 |
| `4` | 180 |
| `5` | 360 |
| `6` | 720 |
| `7` | 1440 |

#### WATER_LIMIT
- **Description:** Water leak limit.

If the value is between `1` and `0x7f`, it indicates the water leak detection
is enabled, with the value gven by this byte. Toggling local water leak alarms
in the app will set it to the default value of `0x4b`.

#### LOCKED_CLOCK_START
- **Description:** Clock-based lock start time.

Determines if the clock-based lock is used, starting at the given hour. This
must be used in conjunction with LOCKED_CLOCK_END.

| Bit | Bit mask | Meaning |
| --- | --- | --- |
| 0   | `0x01` | Unused |
| 1-5 | `0x3e` | Lock hour (00-23) |
| 6   | `0x40` | Reserved/unused |
| 7   | `0x80` | Locked clock enabled |

#### STOVE_TYPE
- **Description:** Stove type.

The stove type, according to this table.

| Value | Stove type |
| --- | --- |
| 0  | AUTO_DETECT |
| 2  | CERAMIC |
| 3  | INDUCTION |
| 4  | IRON |
| 5  | COIL |
| 6  | GAS |
| 10 | DCKV_HOB_INDUCTION |
| 11 | DCKV_HOB_CERAMIC |
| 12 | DCKV_HOB_IRON |
| 13 | DCKV_HOB_GAS |
| 20 | DCKV_FRY_TOP_ELECTRIC |
| 21 | DCKV_FRY_TOP_GAS |
| 30 | DCKV_PRESS_GRILL |
| 40 | DCKV_WOK_ELECTRIC |
| 41 | DCKV_WOK_GAS |
| 42 | DCKV_TAPPANYAKI_ELECTRIC |
| 43 | DCKV_TAPPANYAKI_GAS |
| 50 | DCKV_GRILL_ELECTRIC |
| 51 | DCKV_GRILL_GAS |
| 52 | DCKV_GRILL_CHAR |
| 60 | DCKV_DEEP_FRYER |
| 70 | DCKV_OVEN |
| 71 | DCKV_PRESSURE_OVEN |
| 72 | DCKV_CONVEYOR_OVEN |
| 73 | DCKV_STEAM_OVEN |
| 80 | DCKV_DISHWASHER |
| 90 | DCKV_AQS |
| 100 | DKCV_LARGE_POT |
| 250 | DCKV_OTHER |

#### GEN_INTEL_OPT
- **Description:** Intelligent stove guard options bitfield.

Note that bits 4 and 5 have inverted logic: a set bit means the feature is disabled.

| Bit | Bit mask | Meaning |
| --- | --- | --- |
| 0-2 | `0x07` | Sleep mode value (bits 0-2) |
| 3   | `0x08` | Unknown |
| 4   | `0x10` | Intelligent stove timer disabled when set |
| 5   | `0x20` | Intelligent oven timer disabled when set |
| 6   | `0x40` | Unknown |
| 7   | `0x80` | Smoldering detection with gas enabled |

#### LOCKED_CLOCK_END
- **Description:** Clock-based lock end time.

Determines if the clock-based lock is used, starting at the given hour. This must
be used in conjunction with LOCKED_CLOCK_START.

| Bit | Bit mask | Meaning |
| --- | --- | --- |
| 0   | `0x01` | Unknown |
| 1-5 | `0x3e` | Unlock hour (00-23) |
| 6   | `0x40` | Unknown |
| 7   | `0x80` | Locked clock enabled |

#### BLE_SETTINGS
- **Description:** BLE settings bitfield.

| Bit | Bit mask | Meaning |
| --- | --- | --- |
| 0-6 | `0x7f` | Unknown |
| 7   | `0x80` | Blinkless pairing |

#### OVEN_CONNECTION_MODE
- **Description:** Oven connection mode

Oven connection mode, according to this table.

| Value | Oven connection mode |
| --- | --- |
| 0 | AUTO_DETECT |
| 1 | CONNECTED |
| 2 | NOT_CONNECTED |

#### SENSOR_HEIGHT_MANUAL_OVERRIDE
- **Unit:** cm
- **Description:** Install height.

#### STOVE_WIDTH
- **Unit:** cm
- **Description:** Stove width.

#### INSTALLATION_GUIDE_DONE
- **Description:** Installation guide completed flag.

The value `0xff` is written to this field the installation guide has been
completed.

#### LPC_MODE
- **Description:** LPC mode.

The value of this byte is a bit confusing. It seems to be a bitfield, but the bits are not
set independently. Instead, the following combinations are used:

When changing the high performance battery mode, the byte is switched between `0x01` (on) and `0x00` (off).
When changing the high performance mains mode, the byte is switched between `0x02` (on) and `0x00` (off).
When disabling the tVOC gas sensor, the byte is switched between `0x04` (on) and `0x02` (off).

| Bit | Bit mask | Meaning |
| --- | --- | --- |
| 0 | `0x01` | Particle Sensor High Performance Mode (Battery Mode) |
| 1 | `0x02` | Particle Sensor High Performance Mode (Mains Mode) |
| 2 | `0x04` | Enable tVOC gas sensor |

#### WIFI_HW_STATUS
- **Description:** WiFi hardware status.

Non-zero means WiFi hardware present.

#### WIFI_SEND_IMMEDIATELY
- **Description:** Cloud realtime notification bitfield.

Which events to send immediately to the cloud. This is a bitfield that is interpreted according to the following table:

| Bit | Bit mask | Feature |
| --- | --- | --- |
| 0 | `0x01` | Stove alarms |
| 1 | `0x02` | Cooking |
| 2 | `0x04` | Air quality |
| 3 | `0x08` | Buttons |
| 4 | `0x10` | Failures |
| 5 | `0x20` | Water leaks |

#### WIFI_SETTINGS
- **Description:** WiFi settings bitfield.

| Bit | Bit mask | Meaning |
| --- | --- | --- |
| 0   | `0x01` | WiFi enabled |
| 1-3 | `0x0e` | Unknown mode |
| 4-7 | `0xf0` | Unused |

#### AQ_ALARMS_ENABLED
- **Description:** Air quality alarms bitfield.

What the guard will do on air quality alarms.

| Bit | Bit mask | Meaning |
| --- | --- | --- |
| 0 | `0x01` | Beep |
| 1 | `0x02` | Blink |
| 2 | `0x04` | Send WiFi event |

#### AQAL_TEMP_MIN
- **Conversion:** temp = raw - 100
- **Unit:** °C
- **Description:** Air quality alarm limit minimum temperature.

Sets the minimum limit of the ambient temperature air quality alarms. If 0,
then the temperature alarm is disabled.

#### AQAL_TEMP_MAX
- **Conversion:** temp = raw - 100
- **Description:** Air quality alarm limit maximum temperature.

Sets the maximum limit of the ambient temperature air quality alarms. If 0,
then the temperature alarm is disabled.

#### AQAL_HUM_MIN
- **Description:** Air quality alarm limit minimum humidity.

Sets the minimum limit of the humidity air quality alarms. If 0, then the
humidify alarm is disabled.

#### AQAL_HUM_MAX
- **Description:** Air quality alarm limit maximum humidity

Sets the maximum limit of the humidity air quality alarms. If 0, then the
humidify alarm is disabled.

#### AQAL_PM_25MAX
- **Conversion:** aq = raw * 5
- **Description:** Air quality alarm limit maximum PM2.5.

Sets the maximum limit of the PM2.5 air quality alarms. If 0, then the PM2.5
alarm is disabled.

#### AQAL_ECO_2MAX
- **Conversion:** aq = (raw * 20) + 400
- **Description:** Air quality alarm limit maximum eCO2.

Sets the maximum limit of the eCO2 air quality alarms. If 0, then the eCO2
alarm is disabled.

#### AQAL_TVOC_MAX
- **Conversion:** aq = raw * 200
- **Description:** Air quality alarm limit maximum tVOC.

Sets the maximum limit of the tVOC air quality alarms. If 0, then the tVOC
alarm is disabled.

#### WIFI_TX_POWER
- **Description:** WiFi transmit power.

#### HOOD_MOTOR1_SETTINGS
- **Description:** Hood motor 1 settings.

#### HOOD_MOTOR2_SETTINGS
- **Description:** Hood motor 2 settings.

| Bit | Bit mask | Meaning |
| --- | --- | --- |
| 0   | `0x01` | Unknown |
| 1   | `0x02` | Analog output optimization enabled |
| 2-7 | `0xfc` | Unknown |

#### HOOD_MOTOR_AUTO_STEP_COOKING_MIN_MAX
- **Description:** Hood motor auto step during active cooking.

| Bit | Bit mask | Meaning |
| --- | --- | --- |
| 0-3 | `0x0f` | Auto step minimum value |
| 4-7 | `0xf0` | Auto step maximum value |

#### HOOD_MOTOR_AUTO_STEP_AFTER_VENTILATION_MIN_MAX
- **Description:** Hood motor auto step for ventilation after cooking.

| Bit | Bit mask | Meaning |
| --- | --- | --- |
| 0-3 | `0x0f` | Auto step minimum value |
| 4-7 | `0xf0` | Auto step maximum value |

#### HOOD_MOTOR_AUTO_STEP_NO_COOKING_MIN_MAX
- **Description:** Hood motor auto step when not cooking.

| Bit | Bit mask | Meaning |
| --- | --- | --- |
| 0-3 | `0x0f` | Auto step minimum value |
| 4-7 | `0xf0` | Auto step maximum value |

#### HOOD_MOTOR_SPEED_COUNT
- **Description:** Number of hood motor speed steps.

It indicates the maximum number of additional speed steps supported by the hood
motors. (Currently this is always `6`, for speed 0-6.)

#### HOOD_MOTOR1_SPEED0 - HOOD_MOTOR2_SPEED6
- **Conversion:** percent = (raw * 100) / 255
- **Description:** Hood motor 1/2 speed steps 0-6.

The motor speed steps, from 0 to 6, for hood motors 1 and 2.

#### HOOD_LIGHT_STEP_COUNT
- **Description:** Number of hood light step count.

It indicates the maximum number of additional light steps supported by the hood
lights. (Currently this is always `4`, for step 0-4.)

- **Description:** Hood light step count.

#### HOOD_STEP1_BRIGHTNESS - HOOD_STEP4_BRIGHTNESS
- **Conversion:** percent = (raw * 100) / 255
- **Description:** Hood brightness steps 1 to 4.

The brightness steps, from 1 to 4, for hood lights.

#### HOOD_STEP1_COLOR_TEMPERATURE - HOOD_STEP4_COLOR_TEMPERATURE
- **Conversion:** color_temp = ((raw / 255) * 2300) + 2700
- **Unit:** K
- **Description:** Hood color temperature steps 1 to 4.

The color temperature steps, from 1 to 4, for hood lights.

#### HOOD_LIGHT_AUTO_STEP_COOKING
- **Description:** Hood light to use when cooking.

#### HOOD_LIGHT_AUTO_STEP_AFTER_VENTILATION
- **Description:** Hood light step to use for after ventilation.

#### HOOD_LIGHT_AUTO_STEP_HUMAN_ACTIVITY
- **Description:** Hood light set to use when human movement is detected nearby.

#### HOOD_LIGHT_AUTO_STEP_NONE
- **Description:** Hood light step to use when no activity is detected.

#### HOOD_VALVE_OP_MODE
- **Description:** Hood valve operation mode.

| Value | Valve mode |
| --- | --- |
| 0 | INITIAL |
| 1 | SIMPLE |
| 2 | PWM |
| 255 | DISABLED |

#### HOOD_VALVE_MOTOR_STEPS_AVAILABLE
- **Description:** Hood valve motor steps availability bitmask.

| Bit | Bit mask | Meaning |
| --- | --- | --- |
| 0 | `0x01` | Motor step 0 enabled |
| 1 | `0x02` | Motor step 1 enabled |
| 2 | `0x04` | Motor step 2 enabled |
| 3 | `0x08` | Motor step 3 enabled |
| 4 | `0x10` | Motor step 4 enabled |
| 5 | `0x20` | Motor step 5 enabled |

#### HOOD_FAN_SENSITIVITY
- **Description:** Hood fan sensitivity.

#### HOOD_FAN_RAMP_DOWN_SPEED
- **Description:** Hood fan ramp-down speed.

#### HOOD_MAIN_TYPE
- **Description:** Hood main type.

#### HOOD_AUTO_MASTER_ENABLES
- **Description:** Hood auto functionality master switch bitfield.

| Bit | Bit mask | Flag |
| --- | --- | --- |
| 0 | `0x01` | MOTORS_AUTO_MASTER |
| 1 | `0x02` | LIGHTS_AUTO_MASTER |

#### HOOD_AUTO_SETTINGS1
- **Description:** Hood auto settings bitfield.

| Bit | Bit mask | Flag |
| --- | --- | --- |
| 0 | `0x01` | ALWAYS_SET_AUTO_AT_COOKING_START |
| 1 | `0x02` | ALWAYS_SET_AUTO_AT_COOKING_STOP |
| 2 | `0x04` | AQ_BASED_AFTER_VENTILATION_ENABLED |
| 3 | `0x08` | AFTER_VENTILATION_MIN_ENABLED |
| 4 | `0x10` | AFTER_VENTILATION_MAX_ENABLED |
| 5 | `0x20` | SET_AUTO_LIGHTS_ON_AT_REBOOT |
| 6 | `0x40` | SET_AUTO_MOTOR_ON_AT_REBOOT |

#### HOOD_AUTO_SETTINGS2
- **Description:** Hood auto settings 2.

#### HOOD_AFTER_VENTILATION_MIN
- **Unit:** minutes
- **Description:** Hood after-ventilation minimum time.

The minimum time the after ventilation fan will run, if the hood is not in AQ
mode. For this to be active, the AQ_BASED_AFTER_VENTILATION_ENABLED bit in
HOOD_AUTO_SETTINGS1 must not be set, and the AFTER_VENTILATION_MIN_ENABLED and
AFTER_VENTILATION_MAX_ENABLED bits must be set.

Turning on after-ventilation AQ-based mode in the app will set this to the
default value of `0x00`.

Turning on after-ventilation fixed time in the app will set this to the default
value of `0x1e`.

Turning on after-ventilation minimal mode in the app will set this to the
default value of `0x00`.

#### HOOD_AFTER_VENTILATION_MAX
- **Unit:** minutes
- **Description:** Hood after-ventilation maximum time.

The maximum time the after ventilation fan will run, if the hood is not in AQ
mode. For this to be active, the AQ_BASED_AFTER_VENTILATION_ENABLED bit in
HOOD_AUTO_SETTINGS1 must not be set, and the AFTER_VENTILATION_MIN_ENABLED and
AFTER_VENTILATION_MAX_ENABLED bits must be set.

Turning on after-ventilation AQ-based mode in the app will set this to the
default value of `0x78`.

Turning on after-ventilation fixed time in the app will set this to the default
value of `0x1e`.

Turning on after-ventilation minimal mode in the app will set this to the
default value of `0x00`.

#### HOOD_GENERAL_SETTING1
- **Description:** Hood general setting 1 bitfield.

| Bit | Bit mask | Flag |
| --- | --- | --- |
| 0 | `0x01` | BOOST_MANUAL_ENABLED |
| 1 | `0x02` | BOOST_AUTO_ENABLED |
| 2 | `0x04` | STEPLESS_OUTPUT_ENABLED |

#### HOOD_GENERAL_SETTING2
- **Description:** Hood general setting 2 bitfield.

| Bit | Bit mask | Flag |
| --- | --- | --- |
| 0 | `0x01` | ENABLE_PLUS_MINUS_LOCK |

#### HOOD_LOCK_SETTINGS
- **Description:** Hood lock settings bitfield.

| Bit | Bit mask | Flag |
| --- | --- | --- |
| 0 | `0x01` | VENTILATION_PRESET |
| 1 | `0x02` | VENTILATION_AUTO_MODE |
| 2 | `0x04` | AFTER_VENTILATION |
| 3 | `0x08` | VENTILATION_ADVANCED |
| 4 | `0x10` | AUX |
| 5 | `0x20` | LIGHT_PRESET |
| 6 | `0x40` | LIGHT_AUTO_MODE |

#### COUNT
- **Description:** Number of bytes in the settings array.

## Characteristic WRITE_SETTINGS ("abba")

WRITE_SETTINGS updates a single device configuration setting. See the device
commands HA_8_SET_BITMASK, HA_8_CLEAR_BITMASK and HA_8_WRITE_BITMASK for
alternative methods of changing only part of a configuration byte, in case of
bitfields. The configuration index values are the same as in the READ_SETTINGS
characteristic.

Reading from this characteristic presumably returns the last written index and
value.

### Record layout

The WRITE_SETTINGS characteristic contains a fixed-size record of 2 bytes with
the following layout:

| Offset | Size | Field |
| --- | --- | --- |
| 0 | 1 | Configuration index|
| 1 | 1 | Value |
