print("APP STARTED")

from flask import Flask, render_template, request
import pandas as pd
import os
import time

from main import run_simulation

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def home():

    # Default values when website first opens
    surface_area = 2200
    window_area = 250
    heating_setpoint = 68
    cooling_setpoint = 72

    if request.method == "POST":

        print("\nFORM DATA RECEIVED:")
        print(request.form)

        # Get values entered by user
        surface_area = float(request.form["surface_area"])
        window_area = float(request.form["window_area"])
        heating_setpoint = float(request.form["heating_setpoint"])
        cooling_setpoint = float(request.form["cooling_setpoint"])

        print("Surface Area =", surface_area)
        print("Window Area =", window_area)
        print("Heating Setpoint =", heating_setpoint)
        print("Cooling Setpoint =", cooling_setpoint)

        # Run simulation
        run_simulation(
            surface_area,
            window_area,
            heating_setpoint,
            cooling_setpoint
        )

        print("SIMULATION FINISHED")

    # Load newest simulation results
    csv_path = os.path.join(
        os.path.dirname(__file__),
        "weather_scenario_comparison.csv"
    )

    summary = pd.read_csv(csv_path)
    summary = summary.round(2)

    # Force browser to load newly generated graphs
    cache_buster = int(time.time())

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

        cache_buster=cache_buster
    )


if __name__ == "__main__":
    app.run(debug=True)