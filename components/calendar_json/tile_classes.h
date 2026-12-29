#pragma once

// device_class lookup for the home page sensor tiles (device/weather_sensors.yaml):
// the tile icon, and for binary sensors the wording of on / off. Wording follows
// Home Assistant's own. Every glyph here must be in icon_font (assets/icons.yaml).

#include <cstring>

namespace esp32_dash {

struct TileClass {
  const char *device_class;
  const char *icon;      ///< sensors, and binary sensors that are off
  const char *icon_on;   ///< binary sensors that are on (nullptr = same as icon)
  const char *text_on;   ///< nullptr for sensors
  const char *text_off;
};

static constexpr const char *TILE_ICON_FALLBACK = "\U000F0208";  // eye

/// Returns nullptr for an unknown (or empty) class.
inline const TileClass *find_tile_class(bool binary, const char *device_class) {
  static constexpr TileClass SENSOR[] = {
      {"temperature", "\U000F050F", nullptr, nullptr, nullptr},
      {"humidity", "\U000F058E", nullptr, nullptr, nullptr},
      {"moisture", "\U000F058E", nullptr, nullptr, nullptr},
      {"pressure", "\U000F029A", nullptr, nullptr, nullptr},
      {"atmospheric_pressure", "\U000F029A", nullptr, nullptr, nullptr},
      {"power", "\U000F140B", nullptr, nullptr, nullptr},
      {"energy", "\U000F140B", nullptr, nullptr, nullptr},
      {"apparent_power", "\U000F140B", nullptr, nullptr, nullptr},
      {"voltage", "\U000F0241", nullptr, nullptr, nullptr},
      {"current", "\U000F1480", nullptr, nullptr, nullptr},
      {"frequency", "\U000F095B", nullptr, nullptr, nullptr},
      {"power_factor", "\U000F095B", nullptr, nullptr, nullptr},
      {"carbon_dioxide", "\U000F07E4", nullptr, nullptr, nullptr},
      {"illuminance", "\U000F05A8", nullptr, nullptr, nullptr},
      {"battery", "\U000F0079", nullptr, nullptr, nullptr},
      {"wind_speed", "\U000F059D", nullptr, nullptr, nullptr},
      {"precipitation", "\U000F058C", nullptr, nullptr, nullptr},
      {"precipitation_intensity", "\U000F058C", nullptr, nullptr, nullptr},
      {"water", "\U000F058C", nullptr, nullptr, nullptr},
      {"duration", "\U000F0150", nullptr, nullptr, nullptr},
      {"timestamp", "\U000F0150", nullptr, nullptr, nullptr},
      {"distance", "\U000F046D", nullptr, nullptr, nullptr},
  };
  static constexpr TileClass BINARY[] = {
      {"battery", "\U000F0079", "\U000F12A1", "Low", "Normal"},
      {"battery_charging", "\U000F0079", nullptr, "Charging", "Not charging"},
      {"carbon_monoxide", "\U000F0392", nullptr, "Detected", "Clear"},
      {"cold", "\U000F050F", "\U000F0717", "Cold", "Normal"},
      {"connectivity", "\U000F05A9", nullptr, "Connected", "Disconnected"},
      {"door", "\U000F081A", "\U000F081C", "Open", "Closed"},
      {"garage_door", "\U000F06D9", "\U000F06DA", "Open", "Closed"},
      {"gas", "\U000F0392", nullptr, "Detected", "Clear"},
      {"heat", "\U000F050F", "\U000F0238", "Hot", "Normal"},
      {"light", "\U000F00DE", "\U000F05A8", "Detected", "No light"},
      {"lock", "\U000F033E", "\U000F033F", "Unlocked", "Locked"},
      {"moisture", "\U000F058C", nullptr, "Wet", "Dry"},
      {"motion", "\U000F0D91", nullptr, "Detected", "Clear"},
      {"moving", "\U000F070E", nullptr, "Moving", "Not moving"},
      {"occupancy", "\U000F0D91", nullptr, "Detected", "Clear"},
      {"opening", "\U000F081A", "\U000F081C", "Open", "Closed"},
      {"plug", "\U000F06A5", nullptr, "Plugged in", "Unplugged"},
      {"power", "\U000F140B", nullptr, "On", "Off"},
      {"presence", "\U000F02DC", nullptr, "Home", "Away"},
      {"problem", "\U000F05E0", "\U000F0028", "Problem", "OK"},
      {"running", "\U000F0425", nullptr, "Running", "Not running"},
      {"safety", "\U000F05E0", "\U000F0028", "Unsafe", "Safe"},
      {"smoke", "\U000F0392", nullptr, "Detected", "Clear"},
      {"sound", "\U000F009A", nullptr, "Detected", "Clear"},
      {"tamper", "\U000F05E0", "\U000F0028", "Detected", "Clear"},
      {"vibration", "\U000F009A", nullptr, "Detected", "Clear"},
      {"window", "\U000F05AE", "\U000F05B1", "Open", "Closed"},
  };
  if (binary) {
    for (const auto &c : BINARY)
      if (strcmp(c.device_class, device_class) == 0)
        return &c;
  } else {
    for (const auto &c : SENSOR)
      if (strcmp(c.device_class, device_class) == 0)
        return &c;
  }
  return nullptr;
}

}  // namespace esp32_dash
