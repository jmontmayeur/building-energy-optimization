print("APP STARTED")

from flask import Flask, render_template, request
import pandas as pd
import os

from main import run_simulation

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def home():

    # ---------------------------------------------------------
    # DEFAULT SIMULATION INPUTS
    # ---------------------------------------------------------

    surface_area = 2200
    window_area = 250
    heating_setpoint = 68
    cooling_setpoint = 72

    # ---------------------------------------------------------
    # PROJECT DIRECTORY
    # ---------------------------------------------------------

    base_dir = os.path.dirname(
        os.path.abspath(__file__)
    )

    csv_path = os.path.join(
        base_dir,
        "weather_scenario_comparison.csv"
    )

    # ---------------------------------------------------------
    # RUN SIMULATION
    # ---------------------------------------------------------

    if request.method == "POST":

        print("\nFORM DATA RECEIVED:")
        print(request.form)

        surface_area = float(
            request.form["surface_area"]
        )

        window_area = float(
            request.form["window_area"]
        )

        heating_setpoint = float(
            request.form["heating_setpoint"]
        )

        cooling_setpoint = float(
            request.form["cooling_setpoint"]
        )

        print(
            "Surface Area =",
            surface_area
        )

        print(
            "Window Area =",
            window_area
        )

        print(
            "Heating Setpoint =",
            heating_setpoint
        )

        print(
            "Cooling Setpoint =",
            cooling_setpoint
        )

        # main.py now returns the unique graph filenames
        simulation = run_simulation(
            surface_area,
            window_area,
            heating_setpoint,
            cooling_setpoint
        )

        print("SIMULATION FINISHED")

    else:

        # -----------------------------------------------------
        # FIRST PAGE LOAD
        # -----------------------------------------------------

        if not os.path.exists(csv_path):

            print(
                "\nNo simulation results found."
            )

            print(
                "Running default simulation..."
            )

            simulation = run_simulation(
                surface_area,
                window_area,
                heating_setpoint,
                cooling_setpoint
            )

            print(
                "DEFAULT SIMULATION FINISHED"
            )

        else:

            # Existing results are available.
            # We still need the graph filenames for the page.
            simulation = run_simulation(
                surface_area,
                window_area,
                heating_setpoint,
                cooling_setpoint
            )

            print(
                "DEFAULT SIMULATION LOADED"
            )

    # ---------------------------------------------------------
    # LOAD RESULTS
    # ---------------------------------------------------------

    summary = pd.read_csv(
        csv_path
    )

    summary = summary.round(2)

    # ---------------------------------------------------------
    # GET GRAPH FILENAMES FROM main.py
    # ---------------------------------------------------------

    cooling_graph = simulation[
        "cooling_graph"
    ]

    heating_graph = simulation[
        "heating_graph"
    ]

    cost_graph = simulation[
        "cost_graph"
    ]

    comfort_graph = simulation[
        "comfort_graph"
    ]

    energy_intensity_graph = simulation[
        "energy_intensity_graph"
    ]

    cost_intensity_graph = simulation[
        "cost_intensity_graph"
    ]

    # ---------------------------------------------------------
    # RENDER WEBSITE
    # ---------------------------------------------------------

    return render_template(

        "index.html",

        tables=[
            summary.to_html(
                classes="table",
                index=False
            )
        ],

        surface_area=surface_area,

        window_area=window_area,

        heating_setpoint=heating_setpoint,

        cooling_setpoint=cooling_setpoint,

        cooling_graph=cooling_graph,

        heating_graph=heating_graph,

        cost_graph=cost_graph,

        comfort_graph=comfort_graph,

        energy_intensity_graph=energy_intensity_graph,

        cost_intensity_graph=cost_intensity_graph
    )


if __name__ == "__main__":
    app.run(debug=True)