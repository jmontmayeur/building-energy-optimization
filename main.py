# # Weather-Based Building Energy Model
# # Julien Montmayeur

# import os
# import matplotlib.pyplot as plt
# import pandas as pd
# import requests

# print("MAIN.PY LOADED FROM:")
# print(os.path.abspath(__file__))


# def run_simulation(
#     surface_area=2200,
#     window_area=250,
#     heating_setpoint=68,
#     cooling_setpoint=72,
# ):

# #Weather Data

#     cities = {
#         "Atlanta": (33.7490, -84.3880),
#         "Boston": (42.3601, -71.0589),
#         "San Francisco": (37.7749, -122.4194)
#     }


# #Approximate building properties
#     U_Value = 0.35    # Overall heat transfer coefficient
#     Surface_Area = surface_area  #ft^2 of exposed surface area

# # HVAC efficiencies (Coefficient of Performance)
#     Heating_COP = 3.0
#     Cooling_COP = 3.2

# # Thermostat Settings
#     Heating_Setpoint = heating_setpoint
#     Cooling_Setpoint = cooling_setpoint

# # Thermal mass factor
# # Higher value = building changes temp more slowly
#     Thermal_mass = 30000

# # HVAC power limits
#     Max_Heating_Power = 30000 #BTU/hr
#     Max_Cooling_Power = 36000 #BTU/hr

# #Solar Pannel
#     Window_Area = window_area # ft^2
#     SHGC = 0.6 # solar heat gain coefficient


#     scenario_results = []

# #limiting runtime fraction
#     hvac_runtime_fraction = 0.6

# #Air Infiltration
#     Air_Changes_Per_Hour = 0.5
#     Building_Volume = 18000 # ft^3


# # Energy tracking
#     total_heating_energy = 0
#     total_cooling_energy = 0
#     comfort_hours = 0

# #data tracking
#     indoor_history = []
#     outdoor_history = []
#     heating_history = []
#     cooling_history = []
#     solar_history = []
#     internal_history = []
#     infiltration_history = []
#     load_history = []
#     ach_history = []

#     print("Advanced HVAC Simulation")
#     print("-" * 70)

#     all_hourly_data = []

#     for city_name, (Latitude, Longitude) in cities.items():
    
#         print(f"\nRunning {city_name}")

#         url = (
#             f"https://api.open-meteo.com/v1/forecast"
#             f"?latitude={Latitude}"
#             f"&longitude={Longitude}"
#             f"&hourly=temperature_2m,wind_speed_10m,shortwave_radiation"
#             f"&temperature_unit=fahrenheit"
#             f"&wind_speed_unit=mph"
#             f"&forecast_days=1"
#         )
    
#         print(url)
    
#         response = requests.get(url)

#         if response.status_code != 200:
#             raise Exception(
#                 f"Weather API failed: {response.status_code}"
#             )
    
#         weather = response.json()

#         outside_temps = weather["hourly"]["temperature_2m"]
#         wind_speeds = weather["hourly"]["wind_speed_10m"]
#         solar_radiation = weather["hourly"]["shortwave_radiation"]
#         hours = list(range(24))

#         indoor_temp = 70
#         total_heating_energy = 0
#         total_cooling_energy = 0
#         comfort_hours = 0

#         indoor_history = []
#         outdoor_history = []
#         heating_history = []
#         cooling_history = []
#         solar_history = []
#         internal_history = []
#         infiltration_history = []
#         load_history = []
#         ach_history = []

#         # Main Simulation Loop
#         for hour, outside_temp in enumerate(outside_temps):

#             solar_gain = (
#             solar_radiation[hour]
#             * Window_Area
#             * SHGC
#             * 0.317
#         )
    
#         #Internal Gain
#             if 7<= hour <= 22:
#                 internal_gain = 1500
#             else:
#                 internal_gain = 400

#         # Temperature difference
#             delta_T = indoor_temp - outside_temp

#             wind_speed = wind_speeds[hour]

#             current_ach = (
#                 Air_Changes_Per_Hour
#                 * (1 + wind_speed /20)
#             )

#             infiltration_loss = (
#                 0.018
#                 * current_ach
#                 * Building_Volume
#                 * delta_T
#             )

#             time_step = 1 #hour
    
#             heat_transfer = U_Value * Surface_Area * delta_T * time_step
#             net_heat = (
#                 heat_transfer
#                 + infiltration_loss
#                 - solar_gain
#                 - internal_gain
#             )
#             load_history.append(net_heat)
#             temp_change = net_heat / Thermal_mass

#             indoor_temp -= temp_change

#             if (
#                 Heating_Setpoint
#                 <= indoor_temp
#                 <= Cooling_Setpoint
#             ):
#                 comfort_hours += 1


#             heating_energy = 0
#             cooling_energy = 0
#             hvac_mode = "OFF"

    
#             # Heating
#             if indoor_temp < Heating_Setpoint:
        
#                 hvac_mode = "Heating"
#                 needed_heat = (Heating_Setpoint - indoor_temp) * Thermal_mass
#                 provided_heat = min(needed_heat, Max_Heating_Power * hvac_runtime_fraction)
#                 heating_energy = provided_heat / Heating_COP
#                 indoor_temp += provided_heat / Thermal_mass 
#                 total_heating_energy += heating_energy

#             # Cooling
#             elif indoor_temp > Cooling_Setpoint:
#                 hvac_mode = "Cooling"
#                 needed_cooling = (indoor_temp - Cooling_Setpoint) * Thermal_mass
#                 provided_cooling = min(needed_cooling, Max_Cooling_Power * hvac_runtime_fraction)
#                 cooling_energy = provided_cooling / Cooling_COP
#                 indoor_temp -= provided_cooling / Thermal_mass
#                 total_cooling_energy += cooling_energy

#             #store data
#             indoor_history.append(indoor_temp)
#             outdoor_history.append(outside_temp)
#             heating_history.append(heating_energy)
#             cooling_history.append(cooling_energy)
#             solar_history.append(solar_gain)
#             internal_history.append(internal_gain)
#             infiltration_history.append(infiltration_loss)
#             ach_history.append(current_ach)

#         scenario_results.append({
#             "City": city_name,
#             "Heating Energy": total_heating_energy,
#             "Cooling Energy": total_cooling_energy,
#             "Comfort Hours": comfort_hours,
#             "Peak Heating": max(heating_history),
#             "Peak Cooling": max(cooling_history),
#             "Peak Indoor Temp": max(indoor_history),
#             "Min Indoor Temp": min(indoor_history), 
#             "Peak Load": max(abs(x) for x in load_history)
#         })

#         city_df = pd.DataFrame({
#             "City": city_name,
#             "Hour": hours,
#             "Outdoor Temp": outdoor_history,
#             "Indoor Temp": indoor_history,
#             "Heating Energy": heating_history,
#             "Cooling History": cooling_history,
#             "Solar Gain": solar_history
#         })

#         all_hourly_data.append(city_df)

#     print(len(hours))
#     print(len(indoor_history))
#     print(len(outdoor_history))
#     # temperature graph

#     plt.figure()
#     plt.plot(hours, indoor_history, label="Indoor Temp")
#     plt.plot(hours, outdoor_history, label="Outdoor Temp")

#     plt.axhline(Heating_Setpoint, linestyle='--')
#     plt.axhline(Cooling_Setpoint, linestyle='--')

#     plt.fill_between(
#         hours,
#         Heating_Setpoint,
#         Cooling_Setpoint,
#         alpha=0.2,
#     label="Comfort Zone"
#     )

#     plt.title("Indoor vs Outdoor Temperature")
#     plt.xlabel("Hour")
#     plt.ylabel("Temperature (F)")
#     plt.legend()
#     plt.grid()

#     #plt.show()

#     plt.figure()

#     plt.bar(
#         ["Heating", "Cooling"],
#         [total_heating_energy, total_cooling_energy]
#     )

#     plt.title("Daily HVAC Energy Consumption")
#     plt.ylabel("Energy (BTU)")
#     plt.grid(axis="y")

#     #plt.show()

#     comfort_percent = (
#         comfort_hours / len(outside_temps)
#     ) * 100

#     plt.figure()

#     plt.bar(
#         ["Comfort Hours", "Outside Comfort"], 
#         [comfort_hours, len(outside_temps)-comfort_hours]
#     )

#     plt.title(
#         f"Comfort Performance ({comfort_percent:.1f}% Comfortable)"
#     )

#     plt.ylabel("Hours")

#     #plt.show()

#     # Final Results

#     summary_df = pd.DataFrame(scenario_results)

#     print("\nScenario Results")
#     print("-" * 70)
#     print(summary_df.round(1))
 

#     data = pd.concat(all_hourly_data)

#     print(type(data))
#     print(data.head())

#     import os
#     filename = "hvac_simulation_results.csv"
#     data.to_csv(filename, index=False)

#     print("CSV export completed")
#     print("Exists:", os.path.exists(filename))

#     if os.path.exists(filename):
#         print("Size:", os.path.getsize(filename), "bytes")
#         print("Absolute path:", os.path.abspath(filename))

#     summary_df = pd.DataFrame(scenario_results)

#     summary_df["Heating kWh"] = (
#         summary_df["Heating Energy"] / 3412
#     )

#     summary_df["Cooling kWh"] = (
#         summary_df["Cooling Energy"] / 3412
#     )

#     summary_df["Total kWh"] = (
#         summary_df["Heating kWh"]
#         + summary_df["Cooling kWh"]
#     )

#     summary_df["Estimated Cost"] = (
#         summary_df["Total kWh"] * 0.15
#     )
#     summary_df.to_csv(
#         "weather_scenario_comparison.csv",
#         index=False
#     )

#     plt.figure()

#     plt.bar(
#         summary_df["City"],
#         summary_df["Cooling Energy"]
#     )

#     plt.title(
#         "Cooling Energy by City"
#     )

#     plt.ylabel("BTU")

#     import os

#     STATIC_FOLDER = os.path.join(
#         os.path.dirname(__file__),
#         "static"
#     )

#     plt.savefig(os.path.join(STATIC_FOLDER, "cooling_energy.png"))
    
#     plt.close()

#     plt.figure()

#     plt.bar(
#         summary_df["City"],
#         summary_df["Heating Energy"]
#     )

#     plt.title("Heating Energy by City")
#     plt.ylabel("BTU")

#     import os

#     STATIC_FOLDER = os.path.join(
#         os.path.dirname(__file__),
#         "static"
#     )

#     plt.savefig(os.path.join(STATIC_FOLDER, "heating_energy.png"))
    
#     plt.close()

#     plt.figure()

#     plt.bar(
#         summary_df["City"],
#         summary_df["Estimated Cost"]
#     )

#     plt.title("Estimated HVAC Cost by City")
#     plt.ylabel("Cost ($)")

#     import os

#     STATIC_FOLDER = os.path.join(
#         os.path.dirname(__file__),
#         "static"
#     )

#     plt.savefig(os.path.join(STATIC_FOLDER, "cost.png"))
    
#     plt.close()

#     plt.figure()

#     plt.bar(
#         summary_df["City"],
#         summary_df["Comfort Hours"]
#     )

#     plt.title("Comfort Hours by City")
#     plt.ylabel("Hours")

#     import os

#     STATIC_FOLDER = os.path.join(
#         os.path.dirname(__file__),
#         "static"
#     )

#     plt.savefig(os.path.join(STATIC_FOLDER, "comfort.png"))
    
#     plt.close()

# if __name__ == "__main__":
#     run_simulation()




# Weather-Based Building Energy Model
# Julien Montmayeur

import os
import matplotlib.pyplot as plt
import pandas as pd
import requests


print("MAIN.PY LOADED FROM:")
print(os.path.abspath(__file__))


def run_simulation(
    surface_area=2200,
    window_area=250,
    heating_setpoint=68,
    cooling_setpoint=72,
):
    """
    Run a simplified hourly building-energy simulation for three cities.

    User-controlled design variables:
        surface_area      = exposed building surface area (ft²)
        window_area       = glazing area (ft²)
        heating_setpoint  = heating thermostat setpoint (°F)
        cooling_setpoint  = cooling thermostat setpoint (°F)

    Results are written to CSV files and PNG graphs used by the Flask website.
    """

    # -----------------------------
    # Basic input validation
    # -----------------------------
    if surface_area <= 0:
        raise ValueError("Building area must be greater than 0.")

    if window_area < 0:
        raise ValueError("Window area cannot be negative.")

    if window_area > surface_area:
        raise ValueError("Window area cannot be greater than building area.")

    if heating_setpoint >= cooling_setpoint:
        raise ValueError("Heating setpoint must be lower than cooling setpoint.")

    # -----------------------------
    # Weather locations
    # -----------------------------
    cities = {
        "Atlanta": (33.7490, -84.3880),
        "Boston": (42.3601, -71.0589),
        "San Francisco": (37.7749, -122.4194),
    }

    # -----------------------------
    # Approximate building properties
    # -----------------------------
    U_Value = 0.35
    Surface_Area = surface_area

    Heating_COP = 3.0
    Cooling_COP = 3.2

    Heating_Setpoint = heating_setpoint
    Cooling_Setpoint = cooling_setpoint

    Thermal_mass = 30000

    Max_Heating_Power = 30000
    Max_Cooling_Power = 36000

    Window_Area = window_area
    SHGC = 0.6

    hvac_runtime_fraction = 0.6

    Air_Changes_Per_Hour = 0.5
    Building_Volume = 18000

    scenario_results = []
    all_hourly_data = []

    print("Advanced HVAC Simulation")
    print("-" * 70)
    print(
        f"Building area: {surface_area:.0f} ft² | "
        f"Window area: {window_area:.0f} ft² | "
        f"Heating: {heating_setpoint:.0f}°F | "
        f"Cooling: {cooling_setpoint:.0f}°F"
    )

    # -----------------------------
    # Run each climate scenario
    # -----------------------------
    for city_name, (latitude, longitude) in cities.items():

        print(f"\nRunning {city_name}")

        url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={latitude}"
            f"&longitude={longitude}"
            f"&hourly=temperature_2m,wind_speed_10m,shortwave_radiation"
            f"&temperature_unit=fahrenheit"
            f"&wind_speed_unit=mph"
            f"&forecast_days=1"
        )

        response = requests.get(url, timeout=20)

        if response.status_code != 200:
            raise Exception(
                f"Weather API failed for {city_name}: {response.status_code}"
            )

        weather = response.json()

        outside_temps = weather["hourly"]["temperature_2m"][:24]
        wind_speeds = weather["hourly"]["wind_speed_10m"][:24]
        solar_radiation = weather["hourly"]["shortwave_radiation"][:24]
        hours = list(range(len(outside_temps)))

        indoor_temp = 70.0
        total_heating_energy = 0.0
        total_cooling_energy = 0.0
        comfort_hours = 0

        indoor_history = []
        outdoor_history = []
        heating_history = []
        cooling_history = []
        solar_history = []
        internal_history = []
        infiltration_history = []
        load_history = []
        ach_history = []

        # -----------------------------
        # Main hourly simulation
        # -----------------------------
        for hour, outside_temp in enumerate(outside_temps):

            solar_gain = (
                solar_radiation[hour]
                * Window_Area
                * SHGC
                * 0.317
            )

            if 7 <= hour <= 22:
                internal_gain = 1500
            else:
                internal_gain = 400

            delta_T = indoor_temp - outside_temp
            wind_speed = wind_speeds[hour]

            current_ach = (
                Air_Changes_Per_Hour
                * (1 + wind_speed / 20)
            )

            infiltration_loss = (
                0.018
                * current_ach
                * Building_Volume
                * delta_T
            )

            heat_transfer = (
                U_Value
                * Surface_Area
                * delta_T
            )

            net_heat = (
                heat_transfer
                + infiltration_loss
                - solar_gain
                - internal_gain
            )

            load_history.append(net_heat)

            temp_change = net_heat / Thermal_mass
            indoor_temp -= temp_change

            heating_energy = 0.0
            cooling_energy = 0.0

            # Heating
            if indoor_temp < Heating_Setpoint:

                needed_heat = (
                    Heating_Setpoint - indoor_temp
                ) * Thermal_mass

                provided_heat = min(
                    needed_heat,
                    Max_Heating_Power * hvac_runtime_fraction
                )

                heating_energy = provided_heat / Heating_COP
                indoor_temp += provided_heat / Thermal_mass
                total_heating_energy += heating_energy

            # Cooling
            elif indoor_temp > Cooling_Setpoint:

                needed_cooling = (
                    indoor_temp - Cooling_Setpoint
                ) * Thermal_mass

                provided_cooling = min(
                    needed_cooling,
                    Max_Cooling_Power * hvac_runtime_fraction
                )

                cooling_energy = provided_cooling / Cooling_COP
                indoor_temp -= provided_cooling / Thermal_mass
                total_cooling_energy += cooling_energy

            # Comfort is evaluated after HVAC response
            if Heating_Setpoint <= indoor_temp <= Cooling_Setpoint:
                comfort_hours += 1

            indoor_history.append(indoor_temp)
            outdoor_history.append(outside_temp)
            heating_history.append(heating_energy)
            cooling_history.append(cooling_energy)
            solar_history.append(solar_gain)
            internal_history.append(internal_gain)
            infiltration_history.append(infiltration_loss)
            ach_history.append(current_ach)

        # -----------------------------
        # City summary
        # -----------------------------
        heating_kwh = total_heating_energy / 3412
        cooling_kwh = total_cooling_energy / 3412
        total_kwh = heating_kwh + cooling_kwh
        estimated_cost = total_kwh * 0.15

        scenario_results.append({
            "City": city_name,
            "Heating Energy": total_heating_energy,
            "Cooling Energy": total_cooling_energy,
            "Comfort Hours": comfort_hours,
            "Peak Heating": max(heating_history),
            "Peak Cooling": max(cooling_history),
            "Peak Indoor Temp": max(indoor_history),
            "Min Indoor Temp": min(indoor_history),
            "Peak Load": max(abs(x) for x in load_history),
            "Heating kWh": heating_kwh,
            "Cooling kWh": cooling_kwh,
            "Total kWh": total_kwh,
            "Estimated Cost": estimated_cost,
            "kWh / ft²": total_kwh / surface_area,
            "Cost / ft²": estimated_cost / surface_area,
        })

        city_df = pd.DataFrame({
            "City": city_name,
            "Hour": hours,
            "Outdoor Temp": outdoor_history,
            "Indoor Temp": indoor_history,
            "Heating Energy": heating_history,
            "Cooling Energy": cooling_history,
            "Solar Gain": solar_history,
        })

        all_hourly_data.append(city_df)

    # -----------------------------
    # Build final results
    # -----------------------------
    summary_df = pd.DataFrame(scenario_results)

    # Round only the displayed/exported values
    summary_df = summary_df.round({
        "Heating Energy": 2,
        "Cooling Energy": 2,
        "Peak Heating": 2,
        "Peak Cooling": 2,
        "Peak Indoor Temp": 2,
        "Min Indoor Temp": 2,
        "Peak Load": 2,
        "Heating kWh": 2,
        "Cooling kWh": 2,
        "Total kWh": 2,
        "Estimated Cost": 2,
        "kWh / ft²": 3,
        "Cost / ft²": 3,
    })

    # -----------------------------
    # Save files beside main.py
    # -----------------------------
    base_dir = os.path.dirname(os.path.abspath(__file__))
    static_folder = os.path.join(base_dir, "static")
    os.makedirs(static_folder, exist_ok=True)

    data = pd.concat(all_hourly_data, ignore_index=True)

    data.to_csv(
        os.path.join(base_dir, "hvac_simulation_results.csv"),
        index=False
    )

    summary_df.to_csv(
        os.path.join(base_dir, "weather_scenario_comparison.csv"),
        index=False
    )

    # -----------------------------
    # Generate website graphs
    # -----------------------------
    def save_bar_chart(column, title, ylabel, filename):
        plt.figure(figsize=(8, 5))
        plt.bar(summary_df["City"], summary_df[column])
        plt.title(title)
        plt.ylabel(ylabel)
        plt.grid(axis="y", alpha=0.25)
        plt.tight_layout()
        plt.savefig(
            os.path.join(static_folder, filename),
            dpi=150,
            bbox_inches="tight"
        )
        plt.close()

    save_bar_chart(
        "Cooling Energy",
        "Cooling Energy by City",
        "BTU",
        "cooling_energy.png"
    )

    save_bar_chart(
        "Heating Energy",
        "Heating Energy by City",
        "BTU",
        "heating_energy.png"
    )

    save_bar_chart(
        "Estimated Cost",
        "Estimated HVAC Cost by City",
        "Cost ($)",
        "cost.png"
    )

    save_bar_chart(
        "Comfort Hours",
        "Comfort Hours by City",
        "Hours",
        "comfort.png"
    )

    save_bar_chart(
        "kWh / ft²",
        "Energy Intensity by City",
        "kWh / ft²",
        "energy_intensity.png"
    )

    save_bar_chart(
        "Cost / ft²",
        "HVAC Cost Intensity by City",
        "Cost ($) / ft²",
        "cost_intensity.png"
    )

    print("\nScenario Results")
    print("-" * 70)
    print(summary_df)

    print("\nSimulation files updated:")
    print(os.path.join(base_dir, "weather_scenario_comparison.csv"))
    print(static_folder)

    return summary_df


if __name__ == "__main__":
    run_simulation()