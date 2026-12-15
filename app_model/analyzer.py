"""
app_model/analyzer.py
Object oriented helper that cleans and summarizes earthquake records.
"""

import ast
import pandas as pd


class EarthquakeAnalyzer:
    """Stores an earthquake DataFrame and provides filtering, KPI, and summary methods."""

    def __init__(self, df):
        # Store a copy so the original DataFrame outside the object is never altered
        self.df = df.copy()
        self._prepare_data()

    def _prepare_data(self):
        """Convert raw millisecond timestamps and coordinate strings into usable columns."""
        if "time" in self.df.columns:
            self.df["datetime"] = pd.to_datetime(self.df["time"], unit="ms")

        if "geometry_coordinates" in self.df.columns:
            coords = self.df["geometry_coordinates"].apply(self._parse_coords)
            self.df[["lon", "lat", "depth"]] = coords
            self.df = self.df.dropna(subset=["lat", "lon", "mag"]).copy()

    @staticmethod
    def _parse_coords(coord_str):
        """Turn a '[lon, lat, depth]' string into three numeric values."""
        try:
            coords = ast.literal_eval(str(coord_str))
            return pd.Series([coords[0], coords[1], coords[2]])
        except Exception:
            return pd.Series([None, None, None])

    def filter_data(self, min_mag=None, date_range=None):
        """Return rows matching the minimum magnitude and selected date range."""
        filtered = self.df
        if min_mag is not None:
            filtered = filtered[filtered["mag"] >= min_mag]

        if isinstance(date_range, tuple) and len(date_range) == 2 and "datetime" in filtered.columns:
            start_d, end_d = date_range
            filtered = filtered[
                (filtered["datetime"].dt.date >= start_d)
                & (filtered["datetime"].dt.date <= end_d)
            ]
        return filtered

    def get_kpis(self, data=None):
        """Calculate headline KPI metrics for the dashboard cards."""
        target = self.df if data is None else data
        if target.empty:
            return {"total": 0, "max_mag": 0.0, "tsunami_count": 0, "avg_depth": 0.0}

        return {
            "total": len(target),
            "max_mag": round(float(target["mag"].max()), 1),
            "tsunami_count": int((target["tsunami"] == 1).sum()) if "tsunami" in target.columns else 0,
            "avg_depth": round(float(target["depth"].mean()), 1) if "depth" in target.columns else 0.0,
        }

    def build_ai_summary(self):
        """Build a concise text snapshot of the dataset for the Gemini system prompt."""
        if self.df.empty:
            return "No earthquake records are currently available."

        kpis = self.get_kpis()
        min_date = self.df["datetime"].min().strftime("%Y-%m-%d")
        max_date = self.df["datetime"].max().strftime("%Y-%m-%d")
        avg_mag = round(float(self.df["mag"].mean()), 2)

        top_quakes = (
            self.df.sort_values(by="mag", ascending=False)[["mag", "location", "datetime"]]
            .head(5)
            .to_string(index=False)
        )

        return (
            f"Current Earthquake Dataset Summary:\n"
            f"Total Earthquakes Recorded: {kpis['total']}\n"
            f"Date Range: {min_date} to {max_date}\n"
            f"Highest Magnitude: {kpis['max_mag']}\n"
            f"Average Magnitude: {avg_mag}\n"
            f"Total Tsunami Alerts: {kpis['tsunami_count']}\n\n"
            f"Top 5 Strongest Earthquakes in the database:\n{top_quakes}\n"
        )