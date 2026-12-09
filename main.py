import sys
import json
import os
import urllib.request
import tkinter as tk

# Get event details
data = json.loads(sys.argv[1])

city = data["city"]
event_date = data["eventDate"]
event_time = data["eventTime"]
event_type = data["eventType"]
equipment = data.get("equipment", "").lower()

# Get weather forecast
def get_weather():
    key = os.getenv("4c200a152142bcc1b2604a7256afa3be")
    url = "https://api.openweathermap.org/data/2.5/forecast?q=" + city + "&appid=" + key + "&units=metric"
    response = urllib.request.urlopen(url)
    forecast = json.loads(response.read())
    for item in forecast["list"]:
        if item["dt_txt"] >= event_date + " " + event_time + ":00":
            return item
    return forecast["list"][0]

# Calculate weather risk
def calculate_risk(weather):
    temp = weather["main"]["temp"]
    wind = weather["wind"]["speed"]
    condition = weather["weather"][0]["main"]
    if condition == "Thunderstorm":
        return "HIGH"
    elif condition == "Snow":
        return "HIGH"
    elif wind >= 10:
        return "HIGH"
    elif temp <= 0:
        return "HIGH"
    elif temp >= 35:
        return "HIGH"
    elif condition == "Rain":
        return "MEDIUM"
    elif condition == "Drizzle":
        return "MEDIUM"
    elif wind >= 7:
        return "MEDIUM"
    elif temp >= 30:
        return "MEDIUM"
    else:
        return "LOW"

# Create preparation checklist
def create_checklist(weather, risk):
    checklist = []
    condition = weather["weather"][0]["main"]
    if condition == "Rain":
        checklist.append("Bring waterproof covers.")
    if "gazebo" in equipment:
        checklist.append("Make sure the gazebo is safely secured.")
    if "speaker" in equipment or "electrical" in equipment:
        checklist.append("Protect electrical equipment.")
    if "chair" in equipment or "seating" in equipment:
        checklist.append("Secure outdoor seating.")
    if "stall" in equipment:
        checklist.append("Secure the stalls.")
    if risk == "HIGH":
        checklist.append("Consider cancelling the event.")
    elif risk == "MEDIUM":
        checklist.append("Keep checking the weather.")
    if len(checklist) == 0:
        checklist.append("No special preparation needed.")
    return checklist

# Display all the results
def display_results():
    weather = get_weather()
    risk = calculate_risk(weather)
    checklist = create_checklist(weather, risk)
    output.insert(tk.END, "OUTDOOR WEATHER ASSISTANT\n\n")
    output.insert(tk.END, "EVENT DETAILS\n")
    output.insert(tk.END, "Location: " + city + "\n")
    output.insert(tk.END, "Event type: " + event_type + "\n")
    output.insert(tk.END, "Event date: " + event_date + "\n")
    output.insert(tk.END, "Event time: " + event_time + "\n\n")
    output.insert(tk.END, "WEATHER FORECAST\n")
    output.insert(tk.END, "Forecast time: " + weather["dt_txt"] + "\n")
    output.insert(tk.END, "Conditions: " + weather["weather"][0]["description"] + "\n")
    output.insert(tk.END, "Temperature: " + str(weather["main"]["temp"]) + "°C\n")
    output.insert(tk.END, "Wind speed: " + str(weather["wind"]["speed"]) + " m/s\n\n")
    output.insert(tk.END, "WEATHER RISK LEVEL: " + risk + "\n\n")
    output.insert(tk.END, "PREPARATION CHECKLIST\n")
    for item in checklist:
        output.insert(tk.END, "- " + item + "\n")

# Change text size
font_size = 12

def increase_text():
    global font_size
    font_size = font_size + 2
    output.config(font=("Arial", font_size))

def decrease_text():
    global font_size
    if font_size > 8:
        font_size = font_size - 2
    output.config(font=("Arial", font_size))

# Create the window
root = tk.Tk()
root.title("Outdoor Weather Assistant")
root.geometry("750x650")

output = tk.Text(root, font=("Arial", 12))
output.pack(side="left", fill="both", expand=True)

scrollbar = tk.Scrollbar(root, command=output.yview)
scrollbar.pack(side="right", fill="y")
output.config(yscrollcommand=scrollbar.set)

tk.Button(root, text="Increase Text", command=increase_text).pack()
tk.Button(root, text="Decrease Text", command=decrease_text).pack()

# Show results automatically
display_results()
root.mainloop()

