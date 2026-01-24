#!/usr/bin/env python3
import asyncio
import struct
import sys
from datetime import datetime, timedelta
from bleak import BleakScanner, BleakClient

SAFERA_SERVICE_UUID = "0000f00d-1212-efde-1523-785fef13d123"

CHARACTERISTICS = {
    "SENSOR_REPORT": {
        "short_uuid": "beef",
        "supports_notify": True,
    },
    "EVENT_LOG": {
        "short_uuid": "abcf",
        "supports_notify": True,
    },
    "DAY_STATISTICS": {
        "short_uuid": "abdf",
        "supports_notify": True,
    },
    "CLOUD_WIFI_STATUS": {
        "short_uuid": "abd1",
        "supports_notify": True,
    },
    "GDT_DATA": {
        "short_uuid": "abd2",
        "supports_notify": True,
    },
    "GDT_COMMAND": {
        "short_uuid": "abd3",
        "supports_notify": False,
    },
    "DCV_SENSOR_REPORT": {
        "short_uuid": "abd4",
        "supports_notify": True,
    },
    "DEVICE_COMMAND": {
        "short_uuid": "babe",
        "supports_notify": False,
    },
    "READ_SETTINGS": {
        "short_uuid": "dcba",
        "supports_notify": False,
    },
    "WRITE_SETTINGS": {
        "short_uuid": "abba",
        "supports_notify": False,
    },
    "LOG": {
        "short_uuid": "abcd",
        "supports_notify": True,
    },
    "VOC": {
        "short_uuid": "abce",
        "supports_notify": True,
    },
    "READ_CONFIG_BANK": {
        "short_uuid": "dcbb",
        "supports_notify": False,
    },
}

DEVICE_STATES = {
    0x00: "NONE",
    0x01: "START",
    0x02: "IDLE",
    0x03: "SELF_CHECK",
    0x05: "PAIRING_RCL2",
    0x06: "PAIRING_BLE",
    0x07: "POWEROFF_WARNING",
    0x08: "POWEROFF",
    0x09: "FIRE_WARNING",
    0x0A: "FIRE",
    0x0B: "LOCKED_WARNING",
    0x0C: "LOCKED_POWEROFF",
    0x0D: "LOCKOFF_POWER_CHECK",
    0x0E: "LOCKOFF_POWER_CHECK_WARN",
    0x0F: "CURRENT_CAL",
    0x10: "REMOTE_MAINTENANCE",
}

EVENT_TYPES = {
    1: "COOKING_START",
    2: "HEATING_START",
    3: "FRYING_START",
    4: "BOILING_START",
    5: "GENERAL_ACTION",
    6: "STEAK_IN",
    99: "INVESTIGATING",
    100: "OK_BUTTON_PRESSED",
    101: "AUX1_BUTTON_PRESSED",
    102: "AUX2_BUTTON_PRESSED",
    103: "MIU_STOVE_ALARM",
    104: "MIU_STOVE_CUTOFF",
    105: "MIU_EXTINGUISH_ALARM",
    106: "MIU_EXTINGUISH_DONE",
    107: "ALARM_RESUMED",
    -56: "CURRENT_FLOW_START",
    -55: "TEMPERATURE_RISE_START",
    -2: "CLOSED_ROUTINE",
    -1: "ROUTINE",
}

PCU_ERRORS = {
    0: "Volt Meas",
    1: "Cur Meas",
    2: "Water Meas",
    3: "Processor",
    4: "Temp Sensor",
    5: "Power Supply",
    6: "Relay",
    7: "Overheat",
    10: "Overcurrent",
}

SENSOR_ERRORS = {
    0: "Temp Sensor",
    1: "TOF Sensor",
    2: "ADC Sensor",
    3: "Gas Sensor A",
    4: "Gas Sensor B",
    5: "Particle Sensor",
    6: "Orientation Sensor",
    7: "Humidity Sensor",
    8: "Orientation",
    9: "Battery Low",
    10: "Paired PCU missing",
    11: "Processor Error",
    12: "Sensor Lens Dirty",
    13: "Battery Critically Low",
    14: "External Memory",
    15: "IO Expander",
}

DEVICE_COMMANDS = {
    0x1000: "SET_DAY_STATISTICS_DAY",
    0x1001: "FORGET_THIS_DEVICE",
    0x1002: "BT_KEEP_ALIVE",
    0x1003: "FORCE_ALL_SENSORS_ON",
    0x1004: "CLEAR_SMART_COOKING_EVENT_LIST",
    0x1005: "SET_CLOCK_UNIX",
    0x1006: "SENSOR_BOOST_MODE_1H",
    0x1007: "SET_PAN_TEMP_ALERT",
    0x1008: "SET_TIMED_POWER_OFF",
    0x1009: "SET_IMMEDIATE_POWER_OFF",
    0x100A: "SET_TIMEZONE",
    0x100B: "SET_PCU_RADIO_CHANNEL",
    0x100C: "START_RCL_2_PAIRING",
    0x100D: "HA_8_SET_BITMASK",
    0x100E: "HA_8_CLEAR_BITMASK",
    0x100F: "SET_MIU_LOCK",
    0x1010: "OPEN_MIU_LOCK",
    0x1011: "HA_8_WRITE_BITMASK",
    0x1012: "FORCE_PCU_NODE_INFO_REFRESH",
    0x1013: "REQUEST_FAST_BLE_MODE",
    0x1014: "SET_MIU_RCL2_TX_POWER",
    0x1015: "SET_MIU_BLE_TX_POWER",
    0x1016: "SET_MIU_WIFI_TX_POWER",
    0x1017: "SET_PCU_RCL2_TX_POWER",
    0x1018: "IDENTIFY_DEVICE",
    0x1019: "HUB_IDENTIFY_NODE",
    0x101A: "HUB_DELETE_NODE",
    0x101B: "CONFIG_READ_BANK",
    0x101C: "PCU_CUR_CAL_START",
    0x101D: "PCU_CUR_CAL_SELECT_OVEN",
    0x101E: "PCU_CUR_CAL_SELECT_STOVE",
    0x101F: "PCU_CUR_CAL_STOP",
    0x1020: "CHILD_LOCK_ACTIVATE_IF_ENABLED",
    0x1021: "STOVE_GUARD_TIMERS_CLEAR",
    0x1022: "LTA_CLEAR_RESET",
    0x1023: "ZMOD_DISABLE",
    0x1024: "ZMOD_ENABLE",
    0x1025: "REQUEST_LOG_DESC",
    0x1026: "REQUEST_FACTORY_RESET",
    0x1027: "DAYLOG_SENT_TO_CLOUD",
    0x1028: "LPC_RESET",
    0x1029: "EXT_FLASH_RESET",
    0x102A: "EXCELITAS_RESET",
    0x102B: "RCL2_SEEK_CHANNEL",
    0x2001: "SET_HOOD_MOTOR_SPEED_STEP",
    0x2002: "SET_HOOD_MOTOR1_SPEED_RAW",
    0x2003: "SET_HOOD_MOTOR2_SPEED_RAW",
    0x2004: "SET_HOOD_MOTOR_AUTO_MODE",
    0x2005: "SET_HOOD_LIGHT_PRESET",
    0x2006: "SET_HOOD_LIGHT_BRIGHTNESS",
    0x2007: "SET_HOOD_LIGHT_TEMPERATURE",
    0x2008: "SET_HOOD_LIGHT_AUTO_MODE",
    0x2009: "SET_HOOD_FILTER_CHANGED",
    0x200A: "SET_HOOD_LOCK",
    0x200B: "OPEN_HOOD_LOCK",
}

GDT_COMMANDS = {
    0x00: "START_WIFI_SCAN",
    0x01: "STOP_WIFI_SCAN",
    0x02: "SET_WIFI_CREDENTIALS",
    0x03: "SET_DAY_STATISTICS_DAY_2",
    0x04: "SEND_HA8_GROUP",
    0x05: "SEND_WIFI_CLOUD_TEST",
    0x06: "PCU_INFO",
    0x07: "RAW_PCU_REQ",
    0x08: "SET_DEVICE_NAME",
    0x09: "GET_HUB_NODE_NAMES",
}

CONFIG_CHILD_LOCK_BITS = {
    0: "auto-lock",
    1: "button1_toggles_cw",
    2: "cl_seq",
    3: "ar_seq",
    4: "cl_swb",
    5: "ar_swb",
}

CONFIG_MIU_LOCK_BITS = {
    0: "INSTALL_POS",
    1: "NEW_PCU",
    2: "NEW_RCL2",
    3: "ACCESSIBILITY",
    4: "WIFI",
    5: "AQAL",
    6: "NEW_BLE",
    7: "NOT_USED",
}

CONFIG_WIFI_SEND_BITS = {
    0: "alarm",
    1: "cooking",
    2: "aq",
    3: "buttons",
    4: "failures",
    5: "water_leak",
}

CONFIG_AQ_ALARMS_BITS = {0: "beep", 1: "blink", 2: "send_wifi"}

CONFIG_SUGGESTED_TEMPERATURE = {
  160: "Frying fish",
  175: "Frying vegan steak",
  190: "Frying steak",
}

CONFIG_STOVE_TIMER_MINUTES = {0: 0, 1: 10, 2: 30, 3: 45, 4: 60, 5: 180, 6: 360, 7: 720}

CONFIG_OVEN_TIMER_MINUTES = {0: 0, 1: 30, 2: 60, 3: 120, 4: 180, 5: 360, 6: 720, 7: 1440}

CONFIG_SOUND_MODE = {
    0: "normal",
    1: "silent",
    2: "visual_impaired",
    3: "silent_blinkless",
}

CONFIG_AUX_MODE = {0: "DISABLED", 1: "SIMPLE_NORMAL", 2: "SIMPLE_INVERSE"}

CONFIG_CONNECTION_MODES = {0: "AUTO", 1: "CONNECTED", 2: "NOT_CONNECTED"}

CONFIG_STOVE_TYPES = {
    0: "AUTO_DETECT",
    2: "CERAMIC",
    3: "INDUCTION",
    4: "IRON",
    5: "COIL",
    6: "GAS",
    10: "DCKV_HOB_INDUCTION",
    11: "DCKV_HOB_CERAMIC",
    12: "DCKV_HOB_IRON",
    13: "DCKV_HOB_GAS",
    20: "DCKV_FRY_TOP_ELECTRIC",
    21: "DCKV_FRY_TOP_GAS",
    30: "DCKV_PRESS_GRILL",
    40: "DCKV_WOK_ELECTRIC",
    41: "DCKV_WOK_GAS",
    42: "DCKV_TAPPANYAKI_ELECTRIC",
    43: "DCKV_TAPPANYAKI_GAS",
    50: "DCKV_GRILL_ELECTRIC",
    51: "DCKV_GRILL_GAS",
    52: "DCKV_GRILL_CHAR",
    60: "DCKV_DEEP_FRYER",
    70: "DCKV_OVEN",
    71: "DCKV_PRESSURE_OVEN",
    72: "DCKV_CONVEYOR_OVEN",
    73: "DCKV_STEAM_OVEN",
    80: "DCKV_DISHWASHER",
    90: "DCKV_AQS",
    100: "DKCV_LARGE_POT",
    250: "DCKV_OTHER",
}

CONFIG_INDEX = [
    "RCL2_SETTINGS",
    "RCL2_CHANNELS",
    "RCL2_TX_POWER",
    "MIU_LOCK_PIN0",
    "BUTTON1_SHORTCUT",
    "BUTTON2_SHORTCUT",
    "EXTRA_MODES_1",
    "FIRST_TEST_DETECTED",
    "CHILD_LOCK",
    "STOVE_TIMER_BITMAP",
    "HW_FLAGS_1",
    "AUX_MODE",
    "BLE_TX_POWER",
    "MIU_LOCK_SETTINGS",
    "OVEN_TIMER_BITMAP",
    "ZMOD_STATUS",
    "CLOUD_STATUS",
    "MIU_LOCK_PIN1",
    "DEMO_MODE",
    "MIU_LOCK_PIN2",
    "LARGE_STOVE_DETECTED",
    "CURRENT_CAL",
    "CURRENT_LIMIT",
    "WATER_LIMIT",
    "CUR_INTEL_ENABLED",
    "LOCKED_CLOCK_START",
    "STOVE_TYPE",
    "GEN_INTEL_OPT",
    "INDUCTION_OPT",
    "CERAMIC_OPT",
    "HA8_ALARM_SENS",
    "LOCKED_CLOCK_END",
    "TILT_LOCKED",
    "TILT_LOCKED_PITCH",
    "TILT_LOCKED_ROLL",
    "TILT_TOLERANCE",
    "MIU_FT_STATE",
    "ACCEL_SENSOR_CONFIG",
    "BLE_SETTINGS",
    "EXTRA_MODES_2",
    "OVEN_CONNECTION_MODE",
    "SENSOR_HEIGHT",
    "STOVE_WIDTH",
    "INSTALLATION_GUIDE_DONE",
    "FACTORY_RESET_DONE",
    "LPC_MODE",
    "LPC_CALIB1",
    "LPC_CALIB12",
    "LPC_CALIB13",
    "LPC_CALIB14",
    "LPC_DATA_VERSION",
    "LPC_CALIB15",
    "LPC_CALIB5",
    "LPC_CALIB6",
    "LPC_CALIB7",
    "LPC_CALIB8",
    "LPC_CALIBSTATUS",
    "LPC_CALIB9",
    "LPC_CALIB10",
    "LPC_CALIB11",
    "WIFI_HW_STATUS",
    "WIFI_SEND_IMMEDIATELY",
    "TIMEZONE_HOURS",
    "WIFI_SETTINGS",
    "AQ_ALARMS_ENABLED",
    "AQAL_TEMP_MIN",
    "AQAL_TEMP_MAX",
    "AQAL_HUM_MIN",
    "AQAL_HUM_HYS",
    "AQAL_HUM_MAX",
    "AQAL_PM25_OK",
    "AQAL_PM25_MAX",
    "AQAL_ECO2_OK",
    "AQAL_ECO2_MAX",
    "AQAL_TVOC_OK",
    "AQAL_TVOC_MAX",
    "SW_UPDATED_MAJOR",
    "SW_UPDATED_MINOR",
    "WIFI_TX_POWER",
    "AQAL_TEMP_HYS",
    "HOOD_MOTOR1_SETTINGS",
    "HOOD_MOTOR2_SETTINGS",
    "HOOD_MOTOR_AUTO_STEP_COOKING_MIN_MAX",
    "HOOD_MOTOR_AUTO_STEP_AFTER_VENTILATION_MIN_MAX",
    "HOOD_MOTOR_AUTO_STEP_NO_COOKING_MIN_MAX",
    "HOOD_MOTOR_SPEED_COUNT",
    "HOOD_MOTOR1_SPEED0",
    "HOOD_MOTOR1_SPEED1",
    "HOOD_MOTOR1_SPEED2",
    "HOOD_MOTOR1_SPEED3",
    "HOOD_MOTOR1_SPEED4",
    "HOOD_MOTOR1_SPEED5",
    "HOOD_MOTOR1_SPEED6",
    "HOOD_MOTOR2_SPEED0",
    "HOOD_MOTOR2_SPEED1",
    "HOOD_MOTOR2_SPEED2",
    "HOOD_MOTOR2_SPEED3",
    "HOOD_MOTOR2_SPEED4",
    "HOOD_MOTOR2_SPEED5",
    "HOOD_MOTOR2_SPEED6",
    "HOOD_LIGHT_SETTING1",
    "HOOD_LIGHT_SETTING2",
    "HOOD_LIGHT_STEP_COUNT",
    "HOOD_STEP1_BRIGHTNESS",
    "HOOD_STEP2_BRIGHTNESS",
    "HOOD_STEP3_BRIGHTNESS",
    "HOOD_STEP4_BRIGHTNESS",
    "HOOD_STEP1_COLOR_TEMPERATURE",
    "HOOD_STEP2_COLOR_TEMPERATURE",
    "HOOD_STEP3_COLOR_TEMPERATURE",
    "HOOD_STEP4_COLOR_TEMPERATURE",
    "HOOD_LIGHT_AUTO_STEP_COOKING",
    "HOOD_LIGHT_AUTO_STEP_AFTER_VENTILATION",
    "HOOD_LIGHT_AUTO_STEP_HUMAN_ACTIVITY",
    "HOOD_LIGHT_AUTO_STEP_NONE",
    "HOOD_LIGHT_COLOR_TEMPERATURE_LOW",
    "HOOD_LIGHT_COLOR_TEMPERATURE_HIGH",
    "HOOD_LIGHT_HW_TYPE",
    "HOOD_LIGHT_PWM_FREQ",
    "HOOD_LIGHT_BOOST_FACTOR",
    "HOOD_VALVE_HW_TYPE",
    "HOOD_VALVE_OP_MODE",
    "HOOD_VALVE_DRIVE_TIME_MAX_OPEN",
    "HOOD_VALVE_DRIVE_TIME_MAX_CLOSE",
    "HOOD_VALVE_MOTOR_STEPS_AVAILABLE",
    "HOOD_VALVE_ON_LIMIT",
    "HOOD_VALVE_POST_LIMIT_DELAY",
    "HOOD_VALVE_CUR_LIMIT_OPEN",
    "HOOD_VALVE_CUR_LIMIT_CLOSE",
    "HOOD_VALVE_CUR_LIMIT_HYS",
    "HOOD_VALVE_VENTILATION_TIMEOUT",
    "HOOD_VALVE_BR_VENTILATION_TIMEOUT",
    "HOOD_VALVE_SETTINGS1",
    "HOOD_FAN_SENSITIVITY",
    "HOOD_FAN_RAMP_DOWN_SPEED",
    "HOOD_PIO_VERSION",
    "HOOD_HUMAN_PRESENCE_DELAY",
    "HOOD_HUMAN_PRESENCE_SENS",
    "HOOD_HAND_WAVE_SENS",
    "HOOD_SETTING_VERSION",
    "HOOD_AUX_HW_TYPE",
    "HOOD_AUX1_TRIGGERS",
    "HOOD_AUX2_TRIGGERS",
    "HOOD_AUX3_OPTO_TRIGGERS",
    "HOOD_AUX4_RELAY_TRIGGERS",
    "HOOD_AUX1_SETTINGS1",
    "HOOD_AUX2_SETTINGS1",
    "HOOD_AUX3_SETTINGS1",
    "HOOD_AUX4_SETTINGS1",
    "HOOD_AUX1_SETTINGS2",
    "HOOD_AUX2_SETTINGS2",
    "HOOD_AUX3_SETTINGS2",
    "HOOD_AUX4_SETTINGS2",
    "HOOD_MAIN_TYPE",
    "HOOD_CH_FILTER_TIME_ADJ",
    "HOOD_GREASE_FILTER_TIME_ADJ",
    "HOOD_CH_FILTER_ZERODAY_HIGH",
    "HOOD_CH_FILTER_ZERODAY_LOW",
    "HOOD_GREASE_FILTER_ZERODAY_HIGH",
    "HOOD_GREASE_FILTER_ZERODAY_LOW",
    "HOOD_MOTOR_AQ_MODE",
    "HOOD_MOTOR_AQ_PM_SPEED2",
    "HOOD_MOTOR_AQ_PM_SPEED3",
    "HOOD_MOTOR_AQ_PM_SPEED4",
    "HOOD_MOTOR_AQ_TVOC_SPEED2",
    "HOOD_MOTOR_AQ_TVOC_SPEED3",
    "HOOD_MOTOR_AQ_TVOC_SPEED4",
    "HOOD_MOTOR_AQ_NO_CO_PM_SPEED1",
    "HOOD_MOTOR_AQ_NO_CO_PM_SPEED2",
    "HOOD_MOTOR_AQ_NO_CO_PM_SPEED3",
    "HOOD_MOTOR_AQ_NO_CO_PM_SPEED4",
    "HOOD_MOTOR_AQ_NO_CO_TVOC_SPEED1",
    "HOOD_MOTOR_AQ_NO_CO_TVOC_SPEED2",
    "HOOD_MOTOR_AQ_NO_CO_TVOC_SPEED3",
    "HOOD_MOTOR_AQ_NO_CO_TVOC_SPEED4",
    "HOOD_MOTOR_AQ_NO_CO_HUM_SPEED2",
    "HOOD_MOTOR_AQ_NO_CO_HUM_SPEED4",
    "HOOD_MOTOR_AQ_AFTERVENT_PM",
    "HOOD_MOTOR_AQ_AFTERVENT_TVOC",
    "HOOD_MOTOR_AQ_SETTINGS3",
    "HOOD_AUTO_MASTER_ENABLES",
    "HOOD_AUTO_SETTINGS1",
    "HOOD_AUTO_SETTINGS2",
    "HOOD_AFTER_VENTILATION_MIN",
    "HOOD_AFTER_VENTILATION_MAX",
    "HOOD_GENERAL_SETTING1",
    "HOOD_GENERAL_SETTING2",
    "HOOD_MOTOR_BOOST_TIME_LIMIT",
    "HOOD_LIGHT_UI_BUTTON_STEP_SIZE",
    "HOOD_MOTOR_UI_BUTTON_STEP_SIZE",
    "HOOD_MOTOR_AIGAIN_MODE",
    "HOOD_MOTOR_AIGAIN1",
    "HOOD_MOTOR_AIGAIN2",
    "HOOD_MOTOR_AIGAIN3",
    "HOOD_MOTOR_AIGAIN4",
    "HOOD_LOCK_PIN0",
    "HOOD_LOCK_PIN1",
    "HOOD_LOCK_PIN2",
    "HOOD_LOCK_SETTINGS",
    "HOOD_INSTALLATION_LOCKS",
]


class CharacteristicLengthError(Exception):
    pass


class ParseError(Exception):
    pass


def verify_length(data: bytes, expected_length: int):
    if len(data) < expected_length:
        raise CharacteristicLengthError(f"length {len(data)} < {expected_length}")


def decode_bitmap(value, mapping) -> list[str]:
    values = []
    for bit, name in mapping.items():
        if value & (1 << bit):
            values.append(name)
    return values


def parse_ascii(buf):
    try:
        return buf.split(b"\x00", 1)[0].decode(errors="ignore")
    except Exception:
        return ""


def parse_ip_v4(le_bytes):
    if len(le_bytes) != 4:
        return ""
    b0, b1, b2, b3 = le_bytes
    return f"{b0}.{b1}.{b2}.{b3}"


# Parsers and parser helpers


def interpret_config(name, value):
    res = {}

    if name == "RCL2_CHANNELS":
        res["primary"] = (value >> 4) + 0x0B
        res["secondary"] = (value & 0x0F) + 0x0B

    elif name == "BUTTON1_SHORTCUT":
        res["temperature_c"] = value
        res["activity"] = CONFIG_SUGGESTED_TEMPERATURE.get(value, None)

    elif name == "BUTTON2_SHORTCUT":
        res["temperature_c"] = value
        res["activity"] = CONFIG_SUGGESTED_TEMPERATURE.get(value, None)

    elif name == "CHILD_LOCK":
        res["features"] = decode_bitmap(value, CONFIG_CHILD_LOCK_BITS)

    elif name == "STOVE_TIMER_BITMAP":
        res["auto_reset"] = bool(value & 0x01)
        res["sound_mode"] = CONFIG_SOUND_MODE.get((value & 0x0E) >> 1, f"UNKNOWN_0x{(value & 0x0E) >> 1:02x}")
        res["timer_mins"] = CONFIG_STOVE_TIMER_MINUTES.get((value & 0x70) >> 4, f"UNKNOWN_0x{(value & 0x70) >> 4:02x}")
        res["ok_resets"] = bool(value & 0x80)

    elif name == "HW_FLAGS_1":
        # Inverted logic for bits 1, 2
        res["zmod_enabled"] = not bool(value & 0x02)
        res["mic_enabled"] = not bool(value & 0x04)

    elif name == "AUX_MODE":
        res["mode"] = CONFIG_AUX_MODE.get(value, f"UNKNOWN_0x{value:02x}")

    elif name == "MIU_LOCK_SETTINGS":
        res["locked_items"] = decode_bitmap(value, CONFIG_MIU_LOCK_BITS)

    elif name == "OVEN_TIMER_BITMAP":
        res["temp_safe_reset"] = bool(value & 0x01)
        res["timer_mins"] = CONFIG_OVEN_TIMER_MINUTES.get((value & 0xE0) >> 5, f"UNKNOWN_0x{(value & 0xE0) >> 5:02x}")

    elif name == "WATER_LIMIT":
        res["leak_detection_enabled"] = 1 <= value <= 0x7F
        res["leak_detection_level"] = value

    elif name in ["LOCKED_CLOCK_START", "LOCKED_CLOCK_END"]:
        res["enabled"] = bool(value & 0x80)
        res["hour"] = (value & 0x3E) >> 1

    elif name == "STOVE_TYPE":
        res["stove_type"] = CONFIG_STOVE_TYPES.get(value, f"UNKNOWN_0x{value:02x}")

    elif name == "GEN_INTEL_OPT":
        res["sleep_mode"] = value & 0x07
        res["timer_enabled"] = not bool(value & 0x10)
        res["oven_timer_enabled"] = not bool(value & 0x20)
        res["smoldering_gas"] = bool(value & 0x80)

    elif name == "BLE_SETTINGS":
        res["blinkless_pairing"] = bool(value & 0x80)

    elif name == "OVEN_CONNECTION_MODE":
        res["mode"] = CONFIG_CONNECTION_MODES.get(value, f"UNKNOWN_0x{value:02x}")

    elif name == "SENSOR_HEIGHT" or name == "STOVE_WIDTH":
        res["width_cm"] = value

    elif name == "INSTALLATION_GUIDE_DONE":
        res["done"] = value == 0xFF

    elif name == "LPC_MODE":
        res["particle_battery"] = bool(value & 0x01)
        res["particle_mains"] = bool(value & 0x02)
        res["tvoc_enable"] = bool(value & 0x04)

    elif name == "WIFI_HW_STATUS":
        res["present"] = value != 0

    elif name == "WIFI_SEND_IMMEDIATELY":
        res["immediate_events"] = decode_bitmap(value, CONFIG_WIFI_SEND_BITS)

    elif name == "WIFI_SETTINGS":
        res["wifi_enabled"] = bool(value & 0x01)

    elif name == "AQ_ALARMS_ENABLED":
        res["actions"] = decode_bitmap(value, CONFIG_AQ_ALARMS_BITS)

    elif name == "AQAL_TEMP_MIN" or name == "AQAL_TEMP_MAX":
        res["temp_c"] = value - 100 if value != 0 else None

    elif name == "AQAL_PM25_MAX":
        res["limit"] = (value * 5) if value != 0 else None

    elif name == "AQAL_ECO2_MAX":
        res["limit_ppm"] = ((value * 20) + 400) if value != 0 else None

    elif name == "AQAL_TVOC_MAX":
        res["limit_ppb"] = (value * 200) if value != 0 else None

    # General conversions for hood configs; these will match multiple configs
    elif "HOOD_MOTOR" in name and "SPEED" in name and "COUNT" not in name:
        res["percent"] = int((value * 100) / 255)

    elif "HOOD_STEP" in name and "BRIGHTNESS" in name:
        res["percent"] = int((value * 100) / 255)

    elif "HOOD_STEP" in name and "COLOR_TEMPERATURE" in name:
        res["kelvin"] = int(((value / 255.0) * 2300) + 2700)

    return res


def parse_data_read_settings(data: bytes):
    verify_length(data, len(CONFIG_INDEX))

    configs: dict[str, dict[str, int | str | bool]] = {}
    for i, value in enumerate(data):
        name = CONFIG_INDEX[i]
        entry = interpret_config(name, value)
        entry["value"] = value
        configs[name] = entry
    return configs


def parse_data_write_settings(data: bytes):
    verify_length(data, 2)

    index = data[0]
    value = data[1]
    name = CONFIG_INDEX[index] if index < len(CONFIG_INDEX) else f"UNKNOWN_0x{index:02x}"
    entry = interpret_config(name, value)
    entry["value"] = value
    return {
        "index": index,
        "name": name,
        "config": entry,
    }


def parse_data_sensor_report(data: bytes):
    verify_length(data, 53)

    fmt = "<HHHHBBHHBHHIBBBBBBhhBHIHBBBBHHBbB"
    unpacked = struct.unpack(fmt, data[:53])
    fields = {
        "ambient_temperature": (unpacked[0] * 0.01) - 50,
        "surface_temperature": (unpacked[1] * 0.01) - 50,
        "humidity": unpacked[2] / 100.0,
        "ambient_light": unpacked[3] / 32.0,
        "mounting_height": unpacked[4],
        "emf": unpacked[5],
        "air_quality_index": unpacked[6],
        "particle_index": unpacked[7] / 5.0,
        "voc_uba": unpacked[8] / 20.0,
        "co2_ppm": unpacked[9],
        "tvoc_ppb": unpacked[10],
        "miu_status": unpacked[11],
        "voc_status": unpacked[12],
        "heat_index": unpacked[13] * 2,
        "connected_accessories": unpacked[14],
        "battery_level": unpacked[15],
        "seconds_since_ok_press": unpacked[16],
        "alarm_status": unpacked[17],
        "tilt_angle": unpacked[18],
        "pitch_angle": unpacked[19],
        "device_state": DEVICE_STATES.get(unpacked[20], f"UNKNOWN_0x{unpacked[20]:02x}"),
        "sensor_errors": decode_bitmap(unpacked[21], SENSOR_ERRORS),
        "device_clock": unpacked[22],
        "pcu_errors": decode_bitmap(unpacked[23], PCU_ERRORS),
        "activity_type": unpacked[25],
        "alarm_level": unpacked[26],
        "activity_level": unpacked[27],
        "power_consumption": unpacked[28],
        "blec_command": unpacked[30],
        "pcu_lqi": unpacked[31],
        "pcu_ed": unpacked[32],
    }

    fields["device_clock_start"] = datetime.now() - timedelta(seconds=fields["device_clock"])

    return fields


def parse_data_event_log(data: bytes):
    verify_length(data, 2)

    count = struct.unpack("<H", data[:2])[0]
    offset = 2
    entry_size = 5
    expected_size = count * entry_size + offset
    verify_length(data, expected_size)

    events = []

    for i in range(count):
        # b = signed char (1), I = unsigned int (4)
        type, time = struct.unpack("<bI", data[offset : offset + entry_size])
        offset += entry_size

        event = {
            "type": EVENT_TYPES.get(type, f"UNKNOWN_0x{type:02x})"),
            "device_time": time,
        }

        events.append(event)

    return {
        "events": events,
    }


def parse_data_day_statistics(data: bytes):
    verify_length(data, 16)

    unpacked = struct.unpack("<HHHHHHHBB", data[:16])
    return {
        "day_count": unpacked[0],
        "temp_ambient_mean": (unpacked[1] * 0.01) - 50,
        "rh_mean": unpacked[2] / 100.0,
        "aqi_final_mean": unpacked[3],
        "eco2_mean": unpacked[4],
        "tvoc_mean": unpacked[5],
        "particle_index_mean": unpacked[6],
        "alarm_count": unpacked[7],
        "cooking_count": unpacked[8],
    }


def parse_data_cloud_wifi_status(data: bytes):
    verify_length(data, 75)

    ssid = parse_ascii(data[0:32]).rstrip("\n")
    rssi = struct.unpack("<b", data[32:33])[0]
    mgr_state, mgr_state_value, wifi_connection_status, cloud_connection_status, last_command_status = struct.unpack(
        "<BBBBB", data[33:38]
    )
    last_cloud_timestamp = struct.unpack("<I", data[39:43])[0]
    device_name = parse_ascii(data[43:59])
    version = parse_ascii(data[59:71])
    local_ip = parse_ip_v4(data[71:75])
    last_cloud_time = datetime.fromtimestamp(last_cloud_timestamp) if last_cloud_timestamp else None
    return {
        "ssid": ssid,
        "rssi": rssi,
        "mgr_state": mgr_state,
        "mgr_state_value": mgr_state_value,
        "wifi_connection_status": wifi_connection_status,
        "cloud_connection_status": cloud_connection_status,
        "last_command_status": last_command_status,
        "last_cloud_time": last_cloud_time,
        "device_name": device_name,
        "version": version,
        "local_ip": local_ip,
    }


def parse_data_dcv_sensor_report(data: bytes):
    verify_length(data, 4)

    data_version = data[0]
    count = data[1]
    flags = struct.unpack("<H", data[2:4])[0]
    entry_size = 15
    expected_size = 4 + count * entry_size
    verify_length(data, expected_size)

    entries = []
    offset = 4
    for idx in range(count):
        if offset + entry_size > len(data):
            break
        (
            hub_lqi,
            hub_ed,
            vent_final,
            vent_auto,
            motor1_speed,
            stove_alarm,
            aqi,
            activity,
            rht_comfort,
            status_flags,
            error_flags,
            sensor_lqi,
            sensor_ed,
        ) = struct.unpack("<bBBBBBBBBHHbB", data[offset : offset + entry_size])
        entries.append(
            {
                "index": idx + 1,
                "hub_lqi": hub_lqi,
                "hub_ed": hub_ed,
                "sensor_lqi": sensor_lqi,
                "sensor_ed": sensor_ed,
                "vent_final": vent_final,
                "vent_auto": vent_auto,
                "motor1_speed": motor1_speed,
                "stove_alarm": stove_alarm,
                "aqi": aqi,
                "activity": activity,
                "rht_comfort": rht_comfort,
                "status_flags": status_flags,
                "error_flags": error_flags,
            }
        )
        offset += entry_size
    return {
        "data_version": data_version,
        "count": count,
        "flags": flags,
        "entries": entries,
    }


def parse_data_device_command(data: bytes):
    verify_length(data, 8)

    cmd, param = struct.unpack("<II", data[:8])
    return {
        "command": cmd,
        "param": param,
        "name": DEVICE_COMMANDS.get(cmd, f"UNKNOWN_0x{cmd:08x}"),
    }


def parse_data_gdt_data(data: bytes):
    return {"data": data}


def parse_data_gdt_command(data: bytes):
    verify_length(data, 8)

    cmd, param = struct.unpack("<II", data[:8])
    return {
        "command": cmd,
        "param": param,
        "name": GDT_COMMANDS.get(cmd, f"UNKNOWN_0x{cmd:08x}"),
    }


CHARACTERISTIC_PARSERS = {
    "SENSOR_REPORT": parse_data_sensor_report,
    "EVENT_LOG": parse_data_event_log,
    "DAY_STATISTICS": parse_data_day_statistics,
    "CLOUD_WIFI_STATUS": parse_data_cloud_wifi_status,
    "GDT_DATA": parse_data_gdt_data,
    "GDT_COMMAND": parse_data_gdt_command,
    "DCV_SENSOR_REPORT": parse_data_dcv_sensor_report,
    "DEVICE_COMMAND": parse_data_device_command,
    "READ_SETTINGS": parse_data_read_settings,
    "WRITE_SETTINGS": parse_data_write_settings,
    "LOG": None,
    "VOC": None,
    "READ_CONFIG_BANK": None,
}


def parse_data(uuid: str, data: bytes) -> dict:
    name = get_characteristic_name(uuid)
    if not name:
        return {}
    parser = CHARACTERISTIC_PARSERS.get(name)
    if parser is None:
        return {}
    try:
        return parser(data)
    except CharacteristicLengthError as exc:
        raise ParseError(f"{name} {str(exc)}")


# Utility functions


def get_characteristic_uuid(name):
    if name not in CHARACTERISTICS:
        raise ValueError(f"Unknown characteristic name: {name}")
    return f"0000{CHARACTERISTICS[name]['short_uuid']}-1212-efde-1523-785fef13d123"


def get_characteristic_name(uuid: str) -> str | None:
    normalized = uuid.lower()
    for name in CHARACTERISTICS:
        if normalized == get_characteristic_uuid(name).lower():
            return name
    return None


def get_characteristic_label(uuid: str) -> str:
    name = get_characteristic_name(uuid)
    if name:
        return f"{name} ({CHARACTERISTICS[name]['short_uuid']})"
    return uuid


# Syncing device clock


DEVICE_CLOCK_START = None


def device_time_to_datetime(device_time: int) -> datetime | None:
    if DEVICE_CLOCK_START is None:
        return None
    return DEVICE_CLOCK_START + timedelta(seconds=device_time)


async def sync_device_clock(client):
    print("Reading sensor report for device clock synchronization...")
    data = await client.read_gatt_char(get_characteristic_uuid("SENSOR_REPORT"))
    sensor_report = parse_data_sensor_report(data)
    now = datetime.now()
    device_clock_start = now - timedelta(seconds=sensor_report["device_clock"])
    global DEVICE_CLOCK_START
    DEVICE_CLOCK_START = device_clock_start
    print(f"Device clock start: {device_clock_start.isoformat(timespec='seconds')}\n")


# Characteristic printers


def print_read_settings(result: dict):
    if not result:
        return
    detailed = [
        (name, data) for name, data in result.items() if len(data) > 1
    ]
    simple = [
        (name, data) for name, data in result.items() if len(data) == 1
    ]

    print("--- Parsed configuration ---")
    for name, data in detailed:
        extra = ", ".join(
            f"{k}={v}" for k, v in data.items() if k != "value"
        )
        print(f"{name} (0x{data['value']:02x}): {extra}")

    print("\n--- Unparsed configuration ---")
    for name, data in simple:
        print(f"{name}: 0x{data['value']:02x}")


def print_write_settings(result: dict):
    if not result:
        return
    config = result["config"]
    print(f"Index: {result['index']} ({result['name']})")
    print(f"Value: 0x{config['value']:02x}")
    extras = [f"{k}={v}" for k, v in config.items() if k != "value"]
    if extras:
        print(f"Parsed: {', '.join(extras)}")


def print_sensor_report(result: dict):
    print(f"Ambient Temperature: {result['ambient_temperature']:.2f} °C")
    print(f"Surface Temperature: {result['surface_temperature']:.2f} °C")
    print(f"Humidity:            {result['humidity']:.2f} %RH")
    print(f"Ambient Light:       {result['ambient_light']:.2f} lux")
    print(f"Mounting Height:     {result['mounting_height']} cm")
    print(f"EMF:                 {result['emf']}")
    print(f"Air Quality Index:   {result['air_quality_index']}")
    print(f"Particle Index:      {result['particle_index']:.1f}")
    print(f"VOC UBA:             {result['voc_uba']:.2f}")
    print(f"CO2:                 {result['co2_ppm']} ppm")
    print(f"tVOC:                {result['tvoc_ppb']} ppb")
    print(f"MIU Status:          0x{result['miu_status']:08x}")
    print(f"VOC Status:          0x{result['voc_status']:02x}")
    print(f"Heat Index:          {result['heat_index']}")
    print(f"Accessories:         0x{result['connected_accessories']:02x}")
    print(f"Battery:             {result['battery_level']} %")
    print(f"Last OK press:       {result['seconds_since_ok_press']} s ago")
    print(f"Alarm Status:        {result['alarm_status']}")
    print(f"Tilt Angle:          {result['tilt_angle']} deg")
    print(f"Pitch Angle:         {result['pitch_angle']} deg")
    print(f"Device State:        {result['device_state']}")
    print(f"Sensor Errors:       {', '.join(result['sensor_errors'])}")
    print(f"Device Clock:        {result['device_clock']} s")
    print(f"Device Clock Start:  {result['device_clock_start'].isoformat(timespec='seconds') if result.get('device_clock_start') else 'unknown'}")
    print(f"PCU Errors:          {', '.join(result['pcu_errors'])}")
    print(f"Activity Type:       {result['activity_type']}")
    print(f"Alarm Level:         {result['alarm_level']} %")
    print(f"Activity Level:      {result['activity_level']} %")
    print(f"Power Consumption:   {result['power_consumption']} W")
    print(f"BLEC Command:        0x{result['blec_command']:02x}")
    print(f"PCU LQI:             {result['pcu_lqi']}")
    print(f"PCU ED:              {result['pcu_ed']}")


def print_event_log(result: dict):
    print(f"Event Count: {len(result['events'])}")
    print("\n")

    for i, event in enumerate(result["events"]):
        event_dt = device_time_to_datetime(event["device_time"])
        time_str = event_dt.isoformat(timespec="seconds")

        print(f"  [{i}] Time: {time_str} ({event['device_time']} s), Type: {event['type']}")


def print_day_statistics(result: dict):
    print(f"Day count: {result.get('day_count')}")
    print(f"Alarm count: {result.get('alarm_count')}")
    print(f"Cooking count: {result.get('cooking_count')}")
    print(f"Ambient temperature (mean): {result.get('temp_ambient_mean')}")
    print(f"RH (mean): {result.get('rh_mean')}")
    print(f"AQI final (mean): {result.get('aqi_final_mean')}")
    print(f"eCO2 (mean): {result.get('eco2_mean')}")
    print(f"tVOC (mean): {result.get('tvoc_mean')}")
    print(f"Particle index (mean): {result.get('particle_index_mean')}")


def print_cloud_wifi_status(result: dict):
    print(f"Device Name: {result.get('device_name', '')}")
    print(f"Version: {result.get('version', '')}")
    print(f"Local IP: {result.get('local_ip', '')}")
    print(f"SSID: {result.get('ssid', '')}")
    print(f"RSSI: {result.get('rssi', 'n/a')} dBm")
    print(f"Manager State: {result.get('mgr_state', 'n/a')}")
    print(f"Manager State Value: {result.get('mgr_state_value', 'n/a')}")
    print(f"WiFi Connection Status: {result.get('wifi_connection_status', 'n/a')}")
    print(f"Cloud Connection Status: {result.get('cloud_connection_status', 'n/a')}")
    print(f"Last Command Status: {result.get('last_command_status', 'n/a')}")
    print(f"Last Cloud Connection Time: {result['last_cloud_time'].isoformat(timespec='seconds') if result.get('last_cloud_time') else 'n/a'}")


def print_dcv_sensor_report(result: dict):
    print(
        f"Data version: {result['data_version']}, DCV count: {result['count']}, DCV flags: 0x{result['flags']:04x}"
    )
    for entry in result["entries"]:
        print("-" * 60)
        print(f"Entry {entry['index']}:")
        print(f"  Hub LQI: {entry['hub_lqi']}")
        print(f"  Hub ED: {entry['hub_ed']}")
        print(f"  Sensor LQI: {entry['sensor_lqi']}")
        print(f"  Sensor ED: {entry['sensor_ed']}")
        print(f"  Ventilation control auto: {entry['vent_auto']}")
        print(f"  Ventilation control final: {entry['vent_final']}")
        print(f"  Motor 1 speed: {entry['motor1_speed']}")
        print(f"  Stove guard alarm: {entry['stove_alarm']}")
        print(f"  AQI: {entry['aqi']}")
        print(f"  Activity: {entry['activity']}")
        print(f"  RHT comfort: {entry['rht_comfort']}")
        print(f"  Status flags: 0x{entry['status_flags']:04x}")
        print(f"  Error flags: 0x{entry['error_flags']:04x}")


def print_device_command(result: dict):
    print(f"Last command code: 0x{result.get('command', -1):08x} ({result.get('name', 'UNKNOWN')})")
    print(f"Last command param: 0x{result.get('param', -1):08x}")


def print_gdt_data(result: dict):
    print(f"Data: {result.get('data', b'').hex()}")


def print_gdt_command(result: dict):
    print(f"GDT Command code: 0x{result.get('command', -1):08x} ({result.get('name', 'UNKNOWN')})")
    print(f"GDT Command param: 0x{result.get('param', -1):08x}")


def print_unimplemented(result: dict):
    print("Parser not implemented for this characteristic.")


CHARACTERISTIC_PRINTERS = {
    "SENSOR_REPORT": print_sensor_report,
    "EVENT_LOG": print_event_log,
    "DAY_STATISTICS": print_day_statistics,
    "CLOUD_WIFI_STATUS": print_cloud_wifi_status,
    "DCV_SENSOR_REPORT": print_dcv_sensor_report,
    "DEVICE_COMMAND": print_device_command,
    "GDT_DATA": print_gdt_data,
    "GDT_COMMAND": print_gdt_command,
    "READ_SETTINGS": print_read_settings,
    "WRITE_SETTINGS": print_write_settings,
    "LOG": print_unimplemented,
    "VOC": print_unimplemented,
    "READ_CONFIG_BANK": print_unimplemented,
}


def get_characteristic_printer(uuid: str):
    name = get_characteristic_name(uuid)
    return CHARACTERISTIC_PRINTERS.get(name, print_unimplemented)

# Handling characteristics


def print_parser_header(char_uuid: str, data: bytes):
    print("-" * 60)
    print(f"Timestamp: {datetime.now().isoformat()}")
    print(f"Raw Data ({len(data)} bytes): {data.hex()}")
    print("-" * 60)


def print_characteristic(uuid, data):
    try:
        result = parse_data(uuid, data)
    except ParseError as exc:
        print(f"Warning: {str(exc)}")
        print("\n")
        return

    printer = get_characteristic_printer(uuid)

    print_parser_header(uuid, data)
    printer(result)
    print("\n")


def notification_handler(sender, data):
    uuid = str(sender.uuid).lower()

    print(f"Notification from  {get_characteristic_label(uuid)}...")
    print_characteristic(uuid, data)
    print("\n")


# Command-line argument parsing


CHAR_PARSERS = {
    "READ_SETTINGS": parse_data_read_settings,
    "WRITE_SETTINGS": parse_data_write_settings,
    "SENSOR_REPORT": parse_data_sensor_report,
    "EVENT_LOG": parse_data_event_log,
    "DAY_STATISTICS": parse_data_day_statistics,
    "CLOUD_WIFI_STATUS": parse_data_cloud_wifi_status,
    "DCV_SENSOR_REPORT": parse_data_dcv_sensor_report,
    "DEVICE_COMMAND": parse_data_device_command,
    "GDT_DATA": parse_data_gdt_data,
    "GDT_COMMAND": parse_data_gdt_command,
}

DEVICE_CLOCK_START = None

ARG_INFO = {
    "sensor": {"chars": ["SENSOR_REPORT"], "default": True},
    "eventlog": {"chars": ["EVENT_LOG"], "default": True},
    "daystats": {"chars": ["DAY_STATISTICS"], "default": True},
    "cloud": {"chars": ["CLOUD_WIFI_STATUS"], "default": True},
    "dcv": {"chars": ["DCV_SENSOR_REPORT"], "default": True},
    "cmd": {"chars": ["DEVICE_COMMAND"], "default": True},
    "gdt": {"chars": ["GDT_DATA", "GDT_COMMAND"], "default": True},
    "settings": {"chars": ["READ_SETTINGS", "WRITE_SETTINGS"], "default": True},
    "voc": {"chars": ["VOC"], "default": False},
    "log": {"chars": ["LOG"], "default": False},
    "cfgbank": {"chars": ["READ_CONFIG_BANK"], "default": False},
}


def print_help():
    print("Usage: safera-ble-dump.py [characteristic ...]")
    print("The available characteristics are:")
    for arg, info in sorted(ARG_INFO.items()):
        label = " + ".join(info["chars"])
        print(f"  {arg:<9} -> {label}")
    default_args = sorted(arg for arg, info in ARG_INFO.items() if info["default"])
    print("If no characteristics are given, the default corresponds to: ")
    print(" '" + " ".join(default_args) + "'.")


def parse_arguments(argv):
    if "--help" in argv or "-h" in argv:
        print_help()
        return None

    filtered_args = [arg for arg in argv if arg not in ("--help", "-h")]
    invalid_args = [arg for arg in filtered_args if arg not in ARG_INFO]
    if invalid_args:
        print(f"Error: unknown characteristic(s): {' '.join(invalid_args)}")
        print_help()
        return None

    ordered_unique_args = []
    for arg in filtered_args:
        if arg not in ordered_unique_args:
            ordered_unique_args.append(arg)

    if ordered_unique_args:
        active_args = ordered_unique_args
    else:
        active_args = sorted(arg for arg, info in ARG_INFO.items() if info["default"])

    active_characteristics = []
    for arg in active_args:
        active_characteristics.extend(ARG_INFO[arg]["chars"])

    print(f'Reading characteristics "{" ".join(active_args)}".')

    return active_characteristics


# Main function


async def main():
    active_characteristics = parse_arguments(sys.argv[1:])
    if not active_characteristics:
        return

    print("Scanning for Safera devices...")
    devices = await BleakScanner.discover(
        timeout=20.0, service_uuids=[SAFERA_SERVICE_UUID]
    )
    if not devices:
        print("No Safera device found.")
        return

    for idx, device in enumerate(devices, start=1):
        print(f"{idx}. {device.address} ({device.name})")

    target_device = devices[0]
    print(f"Connecting to {target_device.address} ({target_device.name})...")

    client = BleakClient(target_device, timeout=20.0)
    try:
        await client.connect()
    except Exception as e:
        print(f"Connection failed: {e}")
        return

    async with client:
        print(f"Connected: {client.is_connected}")

        # Always read sensor once to sync clock
        await sync_device_clock(client)
        for name in active_characteristics:
            char_info = CHARACTERISTICS[name]
            uuid = get_characteristic_uuid(name)
            display_name = f"{name} ({char_info['short_uuid']})"

            try:
                data = await client.read_gatt_char(uuid)

                print(f"Reading {get_characteristic_label(uuid)}...")
                print_characteristic(uuid, data)

                if char_info["supports_notify"]:
                    print(f"Subscribing to {display_name}...")
                    print("\n")
                    await client.start_notify(uuid, notification_handler)

            except Exception as e:
                print(f"Error when printing characteristic {display_name}: {e}")
                print()

        # Keep running
        try:
            while True:
                await asyncio.sleep(1)
        except asyncio.CancelledError:
            pass
        finally:
            for name in active_characteristics:
                char_info = CHARACTERISTICS[name]
                if char_info["supports_notify"]:
                    uuid = get_characteristic_uuid(name)
                    try:
                        await client.stop_notify(uuid)
                    except Exception:
                        pass


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nExiting...")
