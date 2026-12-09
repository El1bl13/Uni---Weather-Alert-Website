import tkinter as tk
import requests
import os
import sys
import json

from datetime import datetime, timedelta, timezone

# Get the information sent from the website
event_data = json.loads(sys.argv[1])
city = event_data["city"]
event_date = event_data["eventDate"]
event_time = event_data["eventTime"]
event_type = event_data["eventType"]
equipment = [
    item.strip().lower()
    for item in event_data.get("equipment", "").split(",")
    if item.strip()
]

# Create the main application window
window = tk.Tk()
window.title("Outdoor Weather Assistant")
window.geometry("750x650")

# Create the results area
results = tk.Text(window, wrap=tk.WORD, font=("Arial", 12), padx=15, pady=15)
results.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

# Status message
status_label = tk.Label(window, text="Preparing weather assessment...", font=("Arial", 10))
status_label.pack(pady=5)

# Get weather information
def get_weather():
    api_key = os.environ.get("OPENWEATHER_API_KEY")
    if not api_key:
        raise ValueError("Weather API key not found. Please set OPENWEATHER_API_KEY.")
    # Check the date and time entered
    event_datetime = datetime.strptime(event_date + " " + event_time, "%Y-%m-%d %H:%M")
    # Request the weather forecast
    url = "https://api.openweathermap.org/data/2.5/forecast"
    parameters = {"q": city, "appid": api_key, "units": "metric"}
    response = requests.get(url, params=parameters, timeout=15)
    response.raise_for_status()
    data = response.json()
    # Get the city's time difference from UTC
    city_timezone = timezone(timedelta(seconds=data["city"]["timezone"]))
    # Convert the event time into UTC
    event_datetime = event_datetime.replace(tzinfo=city_timezone)
    event_utc = event_datetime.astimezone(timezone.utc)
    # Find the forecast closest to the event time
    closest_forecast = None
    smallest_difference = None
    for forecast in data["list"]:
        forecast_time = datetime.fromtimestamp(forecast["dt"], tz=timezone.utc)
        difference = abs((forecast_time - event_utc).total_seconds()) 
        if smallest_difference is None or difference < smallest_difference:
            smallest_difference = difference
            closest_forecast = forecast
    # Check whether the event is within the forecast period
    if closest_forecast is None or smallest_difference > 5 * 60 * 60:
        raise ValueError("A suitable forecast could not be found for this event time.")
    return closest_forecast, city_timezone

# Calculate the weather risk
def calculate_risk(weather):
    condition = weather["weather"][0]["main"]
    temperature = weather["main"]["temp"]
    wind_speed = weather["wind"]["speed"]
    if (condition in ["Thunderstorm", "Snow"] or wind_speed >= 10 or temperature <= 0 or temperature >= 35):
        return "HIGH"
    elif (condition in ["Rain", "Drizzle"] or wind_speed >= 7 or temperature >= 30):
        return "MEDIUM"
    else:
        return "LOW"

# Create a checklist based on the forecast and equipment
def create_checklist(weather, risk):
    checklist = []
    condition = weather["weather"][0]["main"]
    wind_speed = weather["wind"]["speed"]
    temperature = weather["main"]["temp"]
    if condition in ["Rain", "Drizzle", "Thunderstorm"]:
        checklist.append("Prepare waterproof clothing and shelter.")
    if condition == "Snow":
        checklist.append("Check for snow and icy conditions.")
    if wind_speed >= 7:
        checklist.append("Check that outdoor equipment is secure.")
    if temperature >= 30:
        checklist.append("Provide water and shaded areas.")
    if temperature <= 0:
        checklist.append("Prepare for cold conditions.")
    # Check the equipment entered on the website
    if "gazebo" in equipment:
        checklist.append("Make sure the gazebo is safely secured.")
    if "speaker" in equipment:
        checklist.append("Protect speakers from rain and moisture.")
    if "electrical" in equipment:
        checklist.append("Keep electrical equipment away from water.")
    if "seating" in equipment or "chair" in equipment:
        checklist.append("Make sure seating is stable and secure.")
    if "stall" in equipment:
        checklist.append("Secure stalls and any loose materials.")
    if not checklist:
        checklist.append("Check the forecast again before the event.")
    if risk == "HIGH":
        checklist.append("Consider changing or postponing the event.")
    return checklist

# Display the weather results
def display_results():
    try:
        weather, city_timezone = get_weather()
        risk = calculate_risk(weather)
        checklist = create_checklist(weather, risk)
        # Get the forecast time
        forecast_time = datetime.fromtimestamp(weather["dt"], tz=timezone.utc)
        forecast_time = forecast_time.astimezone(city_timezone)
        # Get weather details
        condition = weather["weather"][0]["description"]
        temperature = weather["main"]["temp"]
        wind_speed = weather["wind"]["speed"]
        # Display the information
        results.insert(tk.END, "OUTDOOR WEATHER ASSISTANT\n")
        results.insert(tk.END, "\nEVENT DETAILS\n")
        results.insert(tk.END, "Location: " + city + "\n")
        results.insert(tk.END, "Event type: " + event_type + "\n")
        results.insert(tk.END, "Event date: " + event_date + "\n")
        results.insert(tk.END, "Event time: " + event_time + "\n\n")
        results.insert(tk.END, "WEATHER FORECAST\n")
        results.insert(tk.END, "Forecast time: " + forecast_time.strftime("%Y-%m-%d %H:%M") + "\n")
        results.insert(tk.END, "Conditions: " + condition + "\n")
        results.insert(tk.END, "Temperature: " + str(temperature) + "°C\n")
        results.insert(tk.END, "Wind speed: " + str(wind_speed) + " m/s\n\n")
        results.insert(tk.END, "WEATHER RISK LEVEL: " + risk + "\n\n")
        results.insert(tk.END, "PREPARATION CHECKLIST\n")
        for item in checklist:
            results.insert(tk.END, "• " + item + "\n")
        status_label.config(text="Success! Weather assessment completed.")
    except ValueError as error:
        status_label.config(text="Please check the date and time format.")
        results.insert(tk.END, str(error))
    except Exception as error:
        status_label.config(text="There was a problem getting the weather forecast.")
        results.insert(tk.END, str(error))

# Increase the text size
def increase_text():
    current_size = int(results.cget("font").split()[1])
    new_size = current_size + 2
    results.config(font=("Arial", new_size))

# Decrease the text size
def decrease_text():
    current_size = int(results.cget("font").split()[1])
    new_size = max(8, current_size - 2)
    results.config(font=("Arial", new_size))

# Create accessibility buttons
button_frame = tk.Frame(window)
button_frame.pack(pady=10)
tk.Button(button_frame, text="Increase Text", command=increase_text).pack(side=tk.LEFT, padx=5)
tk.Button(button_frame, text="Decrease Text", command=decrease_text).pack(side=tk.LEFT, padx=5)

# Run the weather assessment
display_results()
window.mainloop()
