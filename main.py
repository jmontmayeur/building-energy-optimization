
# Weather-Based Building Energy Model
# Julien Montmayeur
import os
from datetime import datetime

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
    Run a simplified hourly building-energy simulation for:
        Atlanta
        Boston
        San Francisco

    User-controlled variables:
        surface_area
        window_area
        heating_setpoint
        cooling_setpoint

    Outputs:
        weather_scenario_comparison.csv
        hvac_simulation_results.csv
        website graphs in /static
    """

    # ============================================================
    # INPUT VALIDATION
    # ============================================================

    if surface_area <= 0:
        raise ValueError(
            "Building area must be greater than 0."
        )

    if window_area < 0:
        raise ValueError(
            "Window area cannot be negative."
        )

    if window_area > surface_area:
        raise ValueError(
            "Window area cannot be greater than building area."
        )

    if heating_setpoint >= cooling_setpoint:
        raise ValueError(
            "Heating setpoint must be lower than cooling setpoint."
        )

    # ============================================================
    # FILE LOCATIONS
    # ============================================================

    base_dir = os.path.dirname(
        os.path.abspath(__file__)
    )

    static_folder = os.path.join(
        base_dir,
        "static"
    )

    os.makedirs(
        static_folder,
        exist_ok=True
    )

    # ============================================================
    # WEATHER LOCATIONS
    # ============================================================

    cities = {
        "Atlanta": (33.7490, -84.3880),
        "Boston": (42.3601, -71.0589),
        "San Francisco": (37.7749, -122.4194),
    }

    # ============================================================
    # BUILDING / HVAC ASSUMPTIONS
    # ============================================================

    # Overall envelope heat-transfer coefficient
    U_Value = 0.35

    Surface_Area = surface_area

    # HVAC efficiency
    Heating_COP = 3.0
    Cooling_COP = 3.2

    # Thermostat
    Heating_Setpoint = heating_setpoint
    Cooling_Setpoint = cooling_setpoint

    # Building thermal mass
    Thermal_mass = 30000

    # HVAC capacity
    Max_Heating_Power = 30000
    Max_Cooling_Power = 36000

    # Windows / solar gain
    Window_Area = window_area
    SHGC = 0.6

    # Maximum fraction of the hour HVAC can operate
    hvac_runtime_fraction = 0.6

    # Infiltration
    Air_Changes_Per_Hour = 0.5
    Building_Volume = 18000

    # ============================================================
    # STORAGE
    # ============================================================

    scenario_results = []
    all_hourly_data = []

    print()
    print("=" * 70)
    print("ADVANCED HVAC SIMULATION")
    print("=" * 70)

    print(
        f"Building area: {surface_area:.0f} ft²"
    )

    print(
        f"Window area: {window_area:.0f} ft²"
    )

    print(
        f"Heating setpoint: {heating_setpoint:.0f} °F"
    )

    print(
        f"Cooling setpoint: {cooling_setpoint:.0f} °F"
    )

    print("=" * 70)

    # ============================================================
    # RUN EACH CITY
    # ============================================================

    for city_name, (latitude, longitude) in cities.items():

        print()
        print(f"Running {city_name}...")

        # --------------------------------------------------------
        # Retrieve weather
        # --------------------------------------------------------

        url = (
            "https://api.open-meteo.com/v1/forecast"
            f"?latitude={latitude}"
            f"&longitude={longitude}"
            "&hourly="
            "temperature_2m,"
            "wind_speed_10m,"
            "shortwave_radiation"
            "&temperature_unit=fahrenheit"
            "&wind_speed_unit=mph"
            "&forecast_days=1"
        )

        response = requests.get(
            url,
            timeout=20
        )

        if response.status_code != 200:
            raise Exception(
                f"Weather API failed for "
                f"{city_name}: {response.status_code}"
            )

        weather = response.json()

        outside_temps = (
            weather["hourly"]["temperature_2m"][:24]
        )

        wind_speeds = (
            weather["hourly"]["wind_speed_10m"][:24]
        )

        solar_radiation = (
            weather["hourly"]["shortwave_radiation"][:24]
        )

        hours = list(
            range(len(outside_temps))
        )

        # --------------------------------------------------------
        # Initial indoor conditions
        # --------------------------------------------------------

        indoor_temp = 70.0

        total_heating_energy = 0.0
        total_cooling_energy = 0.0

        comfort_hours = 0

        # Hourly tracking
        indoor_history = []
        outdoor_history = []

        heating_history = []
        cooling_history = []

        solar_history = []
        internal_history = []

        infiltration_history = []
        ach_history = []

        load_history = []

        # ========================================================
        # HOURLY SIMULATION
        # ========================================================

        for hour, outside_temp in enumerate(
            outside_temps
        ):

            # ----------------------------------------------------
            # Solar gain
            # ----------------------------------------------------

            solar_gain = (
                solar_radiation[hour]
                * Window_Area
                * SHGC
                * 0.317
            )

            # ----------------------------------------------------
            # Internal heat gain
            # ----------------------------------------------------

            if 7 <= hour <= 22:
                internal_gain = 1500
            else:
                internal_gain = 400

            # ----------------------------------------------------
            # Temperature difference
            # ----------------------------------------------------

            delta_T = (
                indoor_temp
                - outside_temp
            )

            # ----------------------------------------------------
            # Wind-dependent infiltration
            # ----------------------------------------------------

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

            # ----------------------------------------------------
            # Conductive heat transfer
            # ----------------------------------------------------

            heat_transfer = (
                U_Value
                * Surface_Area
                * delta_T
            )

            # ----------------------------------------------------
            # Net building heat balance
            # ----------------------------------------------------

            net_heat = (
                heat_transfer
                + infiltration_loss
                - solar_gain
                - internal_gain
            )

            load_history.append(
                net_heat
            )

            # ----------------------------------------------------
            # Thermal response
            # ----------------------------------------------------

            temp_change = (
                net_heat
                / Thermal_mass
            )

            indoor_temp -= temp_change

            # ----------------------------------------------------
            # HVAC response
            # ----------------------------------------------------

            heating_energy = 0.0
            cooling_energy = 0.0

            # -------------------------
            # Heating
            # -------------------------

            if indoor_temp < Heating_Setpoint:

                needed_heat = (
                    Heating_Setpoint
                    - indoor_temp
                ) * Thermal_mass

                provided_heat = min(
                    needed_heat,
                    Max_Heating_Power
                    * hvac_runtime_fraction
                )

                heating_energy = (
                    provided_heat
                    / Heating_COP
                )

                indoor_temp += (
                    provided_heat
                    / Thermal_mass
                )

                total_heating_energy += (
                    heating_energy
                )

            # -------------------------
            # Cooling
            # -------------------------

            elif indoor_temp > Cooling_Setpoint:

                needed_cooling = (
                    indoor_temp
                    - Cooling_Setpoint
                ) * Thermal_mass

                provided_cooling = min(
                    needed_cooling,
                    Max_Cooling_Power
                    * hvac_runtime_fraction
                )

                cooling_energy = (
                    provided_cooling
                    / Cooling_COP
                )

                indoor_temp -= (
                    provided_cooling
                    / Thermal_mass
                )

                total_cooling_energy += (
                    cooling_energy
                )

            # ----------------------------------------------------
            # Comfort is measured AFTER HVAC response
            # ----------------------------------------------------

            if (
                Heating_Setpoint
                <= indoor_temp
                <= Cooling_Setpoint
            ):
                comfort_hours += 1

            # ----------------------------------------------------
            # Store hourly data
            # ----------------------------------------------------

            indoor_history.append(
                indoor_temp
            )

            outdoor_history.append(
                outside_temp
            )

            heating_history.append(
                heating_energy
            )

            cooling_history.append(
                cooling_energy
            )

            solar_history.append(
                solar_gain
            )

            internal_history.append(
                internal_gain
            )

            infiltration_history.append(
                infiltration_loss
            )

            ach_history.append(
                current_ach
            )

        # ========================================================
        # CITY PERFORMANCE METRICS
        # ========================================================

        heating_kwh = (
            total_heating_energy
            / 3412
        )

        cooling_kwh = (
            total_cooling_energy
            / 3412
        )

        total_kwh = (
            heating_kwh
            + cooling_kwh
        )

        estimated_cost = (
            total_kwh
            * 0.15
        )

        # --------------------------------------------------------
        # Store city summary
        # --------------------------------------------------------

        scenario_results.append({

            "City": city_name,

            "Heating Energy":
                total_heating_energy,

            "Cooling Energy":
                total_cooling_energy,

            "Comfort Hours":
                comfort_hours,

            "Peak Heating":
                max(heating_history),

            "Peak Cooling":
                max(cooling_history),

            "Peak Indoor Temp":
                max(indoor_history),

            "Min Indoor Temp":
                min(indoor_history),

            "Peak Load":
                max(
                    abs(x)
                    for x in load_history
                ),

            "Heating kWh":
                heating_kwh,

            "Cooling kWh":
                cooling_kwh,

            "Total kWh":
                total_kwh,

            "Estimated Cost":
                estimated_cost,

            "kWh / ft²":
                total_kwh
                / surface_area,

            "Cost / ft²":
                estimated_cost
                / surface_area,
        })

        # --------------------------------------------------------
        # Store hourly city data
        # --------------------------------------------------------

        city_df = pd.DataFrame({

            "City":
                city_name,

            "Hour":
                hours,

            "Outdoor Temp":
                outdoor_history,

            "Indoor Temp":
                indoor_history,

            "Heating Energy":
                heating_history,

            "Cooling Energy":
                cooling_history,

            "Solar Gain":
                solar_history,
        })

        all_hourly_data.append(
            city_df
        )

        print(
            f"{city_name} complete | "
            f"Heating: {total_heating_energy:.2f} BTU | "
            f"Cooling: {total_cooling_energy:.2f} BTU | "
            f"Comfort: {comfort_hours}/24 hr"
        )

    # ============================================================
    # FINAL SUMMARY DATAFRAME
    # ============================================================

    summary_df = pd.DataFrame(
        scenario_results
    )

    # Round only values that are displayed/exported.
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

    # ============================================================
    # SAVE DATA
    # ============================================================

    hourly_data = pd.concat(
        all_hourly_data,
        ignore_index=True
    )

    hourly_data.to_csv(
        os.path.join(
            base_dir,
            "hvac_simulation_results.csv"
        ),
        index=False
    )

    summary_path = os.path.join(
        base_dir,
        "weather_scenario_comparison.csv"
    )

    summary_df.to_csv(
        summary_path,
        index=False
    )

    # ============================================================
    # GRAPH VERSION
    # ============================================================

    # This creates a unique version number for every simulation.
    # It can be used by Flask to prevent an old graph from being
    # loaded from browser/server cache.

    graph_version = (
        datetime.now()
        .strftime("%Y%m%d%H%M%S%f")
    )

    with open(
        os.path.join(
            static_folder,
            "graph_version.txt"
        ),
        "w"
    ) as version_file:

        version_file.write(
            graph_version
        )

    # ============================================================
    # GRAPH GENERATION
    # ============================================================

    def save_bar_chart(
        column,
        title,
        ylabel,
        filename
    ):
        """
        Create a website graph directly from summary_df.

        Every simulation recieves a unique graph filename so the browser 
        cannot accidentally display an older cached graph.

        """

        plt.close("all")

        figure = plt.figure(
            figsize=(8, 5)
        )

        axis = figure.add_subplot(111)

        axis.bar(
            summary_df["City"],
            summary_df[column]
        )

        axis.set_title(title)

        axis.set_ylabel(ylabel)

        axis.grid(
            axis="y",
            alpha=0.25
        )

        figure.tight_layout()

        unique_filename = f"{graph_version}_{filename}"

        figure.savefig(
            os.path.join(
                static_folder,
                unique_filename
            ),
            dpi=150,
            bbox_inches="tight"
        )

        plt.close(figure)
        return unique_filename

    # ------------------------------------------------------------
    # Cooling
    # ------------------------------------------------------------

    cooling_graph = save_bar_chart(
        "Cooling Energy",
        "Cooling Energy by City",
        "BTU",
        "cooling_energy.png"
    )

    # ------------------------------------------------------------
    # Heating
    # ------------------------------------------------------------

    heating_graph = save_bar_chart(
        "Heating Energy",
        "Heating Energy by City",
        "BTU",
        "heating_energy.png"
    )

    # ------------------------------------------------------------
    # Cost
    # ------------------------------------------------------------

    cost_graph = save_bar_chart(
        "Estimated Cost",
        "Estimated HVAC Cost by City",
        "Cost ($)",
        "cost.png"
    )

    # ------------------------------------------------------------
    # Comfort
    # ------------------------------------------------------------

    comfort_graph = save_bar_chart(
        "Comfort Hours",
        "Comfort Hours by City",
        "Hours",
        "comfort.png"
    )

    # ------------------------------------------------------------
    # Energy intensity
    # ------------------------------------------------------------

    energy_intensity_graph = save_bar_chart(
        "kWh / ft²",
        "Energy Intensity by City",
        "kWh / ft²",
        "energy_intensity.png"
    )

    # ------------------------------------------------------------
    # Cost intensity
    # ------------------------------------------------------------

    cost_intensity_graph = save_bar_chart(
        "Cost / ft²",
        "HVAC Cost Intensity by City",
        "Cost ($) / ft²",
        "cost_intensity.png"
    )

    # ============================================================
    # CONSOLE OUTPUT
    # ============================================================

    print()
    print("=" * 70)
    print("SIMULATION COMPLETE")
    print("=" * 70)

    print()
    print(summary_df.to_string(index=False))

    print()
    print("Results saved to:")
    print(summary_path)

    print()
    print("Graphs saved to:")
    print(static_folder)

    print()
    print("Graph version:")
    print(graph_version)

    print("=" * 70)

    return {
    "summary": summary_df,
    "cooling_graph": cooling_graph,
    "heating_graph": heating_graph,
    "cost_graph": cost_graph,
    "comfort_graph": comfort_graph,
    "energy_intensity_graph": energy_intensity_graph,
    "cost_intensity_graph": cost_intensity_graph
    }


# ================================================================
# RUN DIRECTLY
# ================================================================

if __name__ == "__main__":
    run_simulation()

