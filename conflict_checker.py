from datetime import timedelta

import pandas as pd


def load_schedules(file_path="Schedules-Data.xlsx"):
    """Load Chloe's shifts, swim events, and coworker schedules from Excel."""
    shifts_df = pd.read_excel(file_path, sheet_name="Chloe_Shifts")
    swim_df = pd.read_excel(file_path, sheet_name="Chloe_Swim")
    coworkers_df = pd.read_excel(file_path, sheet_name="Coworkers")

    # Tidy up: ignore stray spaces in headers, leftover "Unnamed" columns and blank rows
    for df in (shifts_df, swim_df, coworkers_df):
        df.columns = df.columns.astype(str).str.strip()
    swim_df = swim_df.rename(columns={"Events": "Event"})  # accept "Event" or "Events"
    coworkers_df = coworkers_df.loc[:, ~coworkers_df.columns.str.startswith("Unnamed")]
    shifts_df, swim_df, coworkers_df = (df.dropna(how="all") for df in (shifts_df, swim_df, coworkers_df))

    # Convert date/time columns to proper datetime objects
    shifts_df["Start"] = pd.to_datetime(shifts_df["Start"])
    shifts_df["End"] = pd.to_datetime(shifts_df["End"])

    swim_df["Travel Departure"] = pd.to_datetime(swim_df["Travel Departure"])
    swim_df["Event Start"] = pd.to_datetime(swim_df["Event Start"])
    swim_df["Event End"] = pd.to_datetime(swim_df["Event End"])

    coworkers_df["Start"] = pd.to_datetime(coworkers_df["Start"], errors="coerce")
    coworkers_df["End"] = pd.to_datetime(coworkers_df["End"], errors="coerce")

    return shifts_df, swim_df, coworkers_df


def find_available_coworkers(coworkers_df, shift_start, shift_end):
    """Return a list of coworkers who have no overlapping shifts during [shift_start, shift_end]."""
    all_coworkers = coworkers_df["Coworker"].dropna().unique().tolist()
    busy_coworkers = set()

    for _, row in coworkers_df.iterrows():
        if pd.isna(row["Start"]) or pd.isna(row["End"]):
            continue
        # Two time intervals overlap if: start_a < end_b AND start_b < end_a
        if row["Start"] < shift_end and shift_start < row["End"]:
            busy_coworkers.add(row["Coworker"])

    return [person for person in all_coworkers if person not in busy_coworkers]


def detect_conflicts(file_path="Schedules-Data.xlsx", buffer_minutes=0):
    """Compare Chloe's work shifts against swim travel/events and identify available coworkers."""
    shifts_df, swim_df, coworkers_df = load_schedules(file_path)
    buffer = timedelta(minutes=buffer_minutes)
    conflicts = []

    for _, shift in shifts_df.iterrows():
        shift_start = shift["Start"]
        shift_end = shift["End"]

        for _, swim in swim_df.iterrows():
            busy_start = swim["Travel Departure"] - buffer
            busy_end = swim["Event End"] + buffer

            # Check if the swim travel/event window overlaps with the work shift
            if busy_start < shift_end and shift_start < busy_end:
                available = find_available_coworkers(coworkers_df, shift_start, shift_end)
                conflicts.append({
                    "shift_id": int(shift["Shift"]),
                    "shift_title": shift["Title"],
                    "shift_start": shift_start,
                    "shift_end": shift_end,
                    "swim_id": int(swim["Event"]),
                    "swim_title": swim["Title"],
                    "travel_departure": swim["Travel Departure"],
                    "swim_end": swim["Event End"],
                    "available_coworkers": available
                })

    return conflicts


# Terminal test
if __name__ == "__main__":
    found_conflicts = detect_conflicts()
    print(f"Total conflicts found: {len(found_conflicts)}\n")
    for c in found_conflicts:
        print(f"- {c['shift_title']} ({c['shift_start']} to {c['shift_end']})")
        print(f"  Clashes with: {c['swim_title']} (Leaves at {c['travel_departure']})")
        print(f"  Available coworkers: {', '.join(c['available_coworkers'])}\n")
