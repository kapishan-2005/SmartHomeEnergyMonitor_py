import os
import energy_math  # Our separate math module

devices = []
next_id = 1  # We'll use this to auto-assign device IDs

def get_positive_float(prompt, allow_zero=False):
 
    while True:
        try:
            value = float(input(prompt))
            if value < 0:
                print("  Error: Please enter a positive number (no negatives).")
            elif not allow_zero and value == 0:
                print("  Error: Value cannot be zero. Please enter a number greater than 0.")
            else:
                return value
        except ValueError:
            print("  Error: That's not a valid number. Please try again.")


def get_non_empty_string(prompt):
    while True:
        value = input(prompt).strip()
        if value == "":
            print(" Error: This field cannot be empty. Please type something.")
        else:
            return value


#  FEATURE 1 & 2: LOAD FROM FILE

def load_appliances_from_file(filename="appliances.txt"):
  
    global next_id

    # Check if the file actually exists
    if not os.path.exists(filename):
        print(f" Warning: '{filename}' not found. Starting with no pre-loaded appliances.")
        return 0

    loaded_count = 0

    try:
        with open(filename, "r") as file:
            for line_number, line in enumerate(file, start=1):
                line = line.strip()

                # Skip blank lines and comment lines
                if line == "" or line.startswith("#"):
                    continue

                # Split the line by commas
                parts = line.split(",")

                # We expect exactly 4 parts
                if len(parts) != 4:
                    print(f"Skipping line {line_number}: wrong number of fields → '{line}'")
                    continue

                name = parts[0].strip()
                room = parts[3].strip()

                # Validate wattage and hours
                try:
                    wattage = float(parts[1].strip())
                    hours = float(parts[2].strip())

                    if wattage <= 0:
                        print(f"  Skipping '{name}': wattage must be greater than 0.")
                        continue
                    if hours < 0 or hours > 24:
                        print(f" Skipping '{name}': hours must be between 0 and 24.")
                        continue

                except ValueError:
                    print(f"  Skipping line {line_number}: wattage/hours are not valid numbers.")
                    continue

                # Build the device dictionary and add it
                device = {
                    "device_id": next_id,
                    "name": name,
                    "wattage": wattage,
                    "avg_hours_per_day": hours,
                    "room_location": room
                }
                devices.append(device)
                next_id += 1
                loaded_count += 1

    except IOError as e:
        print(f" Error reading file: {e}")
        return 0

    return loaded_count



#  FEATURE 1: ADD A DEVICE MANUALLY

def add_device():
    global next_id

    print("\n--- Add New Appliance ---")
    name = get_non_empty_string("  Appliance name (e.g., TV): ")
    wattage = get_positive_float("  Wattage (e.g., 100): ")
    hours = get_positive_float("  Average hours used per day (e.g., 5): ", allow_zero=False)

    # Extra check: hours can't exceed 24 (there are only 24 hours in a day!)
    while hours > 24:
        print("  Error: A day only has 24 hours. Please enter a value between 0 and 24.")
        hours = get_positive_float("  Average hours used per day: ", allow_zero=False)

    room = get_non_empty_string("  Room location (e.g., Living Room): ")

    device = {
        "device_id": next_id,
        "name": name,
        "wattage": wattage,
        "avg_hours_per_day": hours,
        "room_location": room
    }
    devices.append(device)
    next_id += 1

    print(f"  '{name}' added successfully with ID #{device['device_id']}!")
    save_appliances_to_file()


#  VIEW ALL DEVICES

def view_all_devices():
    if len(devices) == 0:
        print("\n  No appliances in the system yet. Add some first!")
        return

    print("\n--- All Appliances ---")
    print(f"{'ID':<5} {'Name':<22} {'Watts':>7} {'Hrs/Day':>8} {'Room':<20}")
    print("-" * 65)

    for d in devices:
        print(f"{d['device_id']:<5} {d['name']:<22} {d['wattage']:>7.0f} {d['avg_hours_per_day']:>8.1f} {d['room_location']:<20}")

    input("\nPress Enter to return to menu...")


#  FEATURE 3: IDENTIFY HIGH-USAGE DEVICES

def find_high_usage_devices():
    
    if len(devices) == 0:
        print("\n  No appliances to check. Please add some first.")
        return

    print("\n--- High Usage Finder ---")
    threshold = get_positive_float("  Enter kWh threshold per day (e.g., 1.0): ", allow_zero=False)

    print(f"\n  Appliances using MORE than {threshold} kWh/day:")
    print(f"  {'Name':<22} {'Daily kWh':>10} {'Room':<20}")
    print("  " + "-" * 55)

    found_any = False
    for d in devices:
        daily_kwh = energy_math.calculate_daily_kwh(d["wattage"], d["avg_hours_per_day"])
        if energy_math.is_high_usage(daily_kwh, threshold):
            print(f"  {d['name']:<22} {daily_kwh:>10.3f} {d['room_location']:<20}")
            found_any = True

    if not found_any:
        print(f"  No appliances exceed {threshold} kWh/day. Great job!")

    input("\nPress Enter to return to menu...")


#  FEATURE 4 & 5: CALCULATE COSTS

def calculate_and_save_costs():

    if len(devices) == 0:
        print("\n  No appliances to calculate. Please add some first.")
        return

    print("\n--- Cost Calculator ---")
    price = get_positive_float("  Enter current price per kWh in dollars (e.g., 0.12): ", allow_zero=False)

    print(f"\n  Calculating costs at ${price:.4f} per kWh...\n")

    # Table header
    header = f"{'ID':<5} {'Name':<22} {'Daily kWh':>10} {'Daily $':>9} {'Weekly $':>10} {'Monthly $':>11}"
    separator = "-" * 70

    print(header)
    print(separator)

    # We'll also collect results to save to a file
    results_lines = []
    results_lines.append("SMART HOME ENERGY COST REPORT")
    results_lines.append(f"Price per kWh: ${price:.4f}")
    results_lines.append("")
    results_lines.append(header)
    results_lines.append(separator)

    total_daily = 0
    total_weekly = 0
    total_monthly = 0

    for d in devices:
        daily_kwh = energy_math.calculate_daily_kwh(d["wattage"], d["avg_hours_per_day"])
        daily_cost = energy_math.calculate_daily_cost(daily_kwh, price)
        weekly_cost = energy_math.calculate_weekly_cost(daily_kwh, price)
        monthly_cost = energy_math.calculate_monthly_cost(daily_kwh, price)

        total_daily += daily_cost
        total_weekly += weekly_cost
        total_monthly += monthly_cost

        line = (f"{d['device_id']:<5} {d['name']:<22} {daily_kwh:>10.3f} "
                f"${daily_cost:>8.2f} ${weekly_cost:>9.2f} ${monthly_cost:>10.2f}")
        print(line)
        results_lines.append(line)

    # Print totals
    print(separator)
    total_line = (f"{'TOTAL':<28} "
                  f"${total_daily:>8.2f} ${total_weekly:>9.2f} ${total_monthly:>10.2f}")
    print(total_line)

    results_lines.append(separator)
    results_lines.append(total_line)

    # Save to file
    try:
        with open("energy_costs.txt", "w") as f:
            for line in results_lines:
                f.write(line + "\n")
        print("\n  Results saved to 'energy_costs.txt'")
    except IOError as e:
        print(f"\n Could not save file: {e}")

    input("\nPress Enter to return to menu...")

    return price  # Return price so we can reuse it in the forecast


#  FEATURE 6: EFFICIENCY SUGGESTIONS

def give_efficiency_suggestions():
    if len(devices) == 0:
        print("\n  No appliances to analyze. Please add some first.")
        return

    print("\n--- Efficiency Suggestions ---")

    suggestions_found = False

    for d in devices:
        device_suggestions = []

        # Rule 1: Device left on more than 12 hours a day
        if d["avg_hours_per_day"] > 12:
            device_suggestions.append("Enable 'Power Saving Mode' — running over 12 hrs/day!")

        # Rule 2: Very high wattage devices
        if d["wattage"] > 2000:
            device_suggestions.append("High-wattage device! Consider an energy-efficient model.")

        # Rule 3: Estimate monthly cost and flag if expensive (over $15/month at $0.12/kWh)
        daily_kwh = energy_math.calculate_daily_kwh(d["wattage"], d["avg_hours_per_day"])
        monthly_cost_estimate = energy_math.calculate_monthly_cost(daily_kwh, 0.12)
        if monthly_cost_estimate > 15:
            device_suggestions.append(f"Costs ~${monthly_cost_estimate:.2f}/month at avg rates. Big energy consumer!")

        # Rule 4: Low-wattage devices left plugged in for many hours (vampire power)
        if d["wattage"] < 20 and d["avg_hours_per_day"] >= 8:
            device_suggestions.append("Unplug when not in use to avoid vampire/standby power drain.")

        # Print suggestions for this device
        if device_suggestions:
            suggestions_found = True
            print(f"\n  [{d['room_location']}] {d['name']} ({d['wattage']}W, {d['avg_hours_per_day']} hrs/day):")
            for s in device_suggestions:
                print(f"     → {s}")

    if not suggestions_found:
        print("\n  All your appliances look efficient. Great job!")

    input("\nPress Enter to return to menu...")


#  FEATURE 7: MONTHLY FORECAST BY ROOM

def generate_monthly_forecast():
    
    if len(devices) == 0:
        print("\n  No appliances to forecast. Please add some first.")
        return

    print("\n--- Monthly Forecast by Room ---")
    price = get_positive_float("  Enter price per kWh in dollars (e.g., 0.12): ", allow_zero=False)

    # Step 1: Group devices by room and tally costs
    room_data = {}  # key = room name, value = {"total_cost": x, "devices": [...]}

    for d in devices:
        room = d["room_location"]
        daily_kwh = energy_math.calculate_daily_kwh(d["wattage"], d["avg_hours_per_day"])
        monthly_cost = energy_math.calculate_monthly_cost(daily_kwh, price)

        if room not in room_data:
            room_data[room] = {"total_cost": 0.0, "device_count": 0}

        room_data[room]["total_cost"] += monthly_cost
        room_data[room]["device_count"] += 1

    # Step 2: Build the report lines
    report_lines = []
    report_lines.append("=" * 55)
    report_lines.append("       SMART HOME MONTHLY ELECTRICITY FORECAST")
    report_lines.append("=" * 55)
    report_lines.append(f"  Price per kWh: ${price:.4f}")
    report_lines.append(f"  Forecast period: 30 days")
    report_lines.append("=" * 55)
    report_lines.append(f"  {'Room':<25} {'Devices':>7} {'Monthly Cost':>12}")
    report_lines.append("  " + "-" * 47)

    grand_total = 0.0

    for room in sorted(room_data.keys()):
        data = room_data[room]
        line = f"  {room:<25} {data['device_count']:>7} ${data['total_cost']:>11.2f}"
        report_lines.append(line)
        grand_total += data["total_cost"]

    report_lines.append("  " + "-" * 47)
    report_lines.append(f"  {'GRAND TOTAL':<25} {len(devices):>7} ${grand_total:>11.2f}")
    report_lines.append("=" * 55)

    # Step 3: Print to screen
    for line in report_lines:
        print(line)

    # Step 4: Save to monthly_forecast.txt
    try:
        with open("monthly_forecast.txt", "w") as f:
            for line in report_lines:
                f.write(line + "\n")
        print("\n   Forecast saved to 'monthly_forecast.txt'")
    except IOError as e:
        print(f"\n   Could not save forecast file: {e}")

    input("\nPress Enter to return to menu...")


#  SAVE APPLIANCES TO FILE

def save_appliances_to_file(filename="appliances.txt"):
    
    try:
        with open(filename, "w") as file:
            file.write("# Format: name,wattage,avg_hours_per_day,room_location\n")
            for d in devices:
                line = f"{d['name']},{d['wattage']},{d['avg_hours_per_day']},{d['room_location']}\n"
                file.write(line)
        print(f"  Appliances saved to '{filename}'")
    except IOError as e:
        print(f"  Error saving to file: {e}")

def delete_device():
    """Lets the user remove an appliance by its ID."""
    if len(devices) == 0:
        print("\n  No appliances to delete.")
        return

    view_all_devices()

    try:
        id_to_delete = int(input("\n  Enter the Device ID to delete (or 0 to cancel): "))
    except ValueError:
        print("Error: Please enter a valid number.")
        return

    if id_to_delete == 0:
        print("Cancelled.")
        return

    # Find the device with that ID
    for i, d in enumerate(devices):
        if d["device_id"] == id_to_delete:
            removed = devices.pop(i)
            print(f"  '{removed['name']}' (ID #{id_to_delete}) removed successfully.")
            save_appliances_to_file()
            return

    print(f"Error: No device found with ID #{id_to_delete}.")



#  MAIN MENU

def show_menu():
    print("\n" + "=" * 45)
    print("   SMART HOME ENERGY MONITOR  ⚡")
    print("=" * 45)
    print("  1. View all appliances")
    print("  2. Add a new appliance")
    print("  3. Delete an appliance")
    print("  4. Find high-usage appliances")
    print("  5. Calculate & save energy costs")
    print("  6. Get efficiency suggestions")
    print("  7. Generate monthly forecast by room")
    print("  8. Exit")
    print("=" * 45)


def main():
 
    print("\n Welcome to the Smart Home Energy Monitor!")
    print("   Loading appliances from 'appliances.txt'...")

    count = load_appliances_from_file("appliances.txt")
    if count > 0:
        print(f"   Loaded {count} appliances successfully.")
    else:
        print("   No appliances loaded. You can add them manually.")

    # Main loop — keep showing the menu until the user chooses to exit
    while True:
        show_menu()

        choice = input("  Enter your choice (1-8): ").strip()

        if choice == "1":
            view_all_devices()

        elif choice == "2":
            add_device()

        elif choice == "3":
            delete_device()

        elif choice == "4":
            find_high_usage_devices()

        elif choice == "5":
            calculate_and_save_costs()

        elif choice == "6":
            give_efficiency_suggestions()

        elif choice == "7":
            generate_monthly_forecast()

        elif choice == "8":
            print("\n  Goodbye! Stay energy efficient!\n")
            break  # Exit the loop and end the program

        else:
            print("  Invalid choice. Please enter a number between 1 and 8.")


# This is the standard Python way to run a script directly
if __name__ == "__main__":
    main()