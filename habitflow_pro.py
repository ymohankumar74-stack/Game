import tkinter as tk
import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import json
import os
from collections import defaultdict

# Set the appearance and theme
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class HabitTracker(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("HabitFlow Pro - Productivity Dashboard")
        self.geometry("1200x700")

        # Data file path
        self.data_file = "habit_data.json"
        
        # Initialize habits data structure
        self.habits = {
            "Coding": 85,
            "Exercise": 60,
            "Reading": 45,
            "Meditation": 30
        }
        
        self.habit_history = defaultdict(list)  # {habit: [(date, completed), ...]}
        self.daily_streaks = {habit: 0 for habit in self.habits}
        self.checkboxes = {}  # Store checkbox references
        
        self.load_data()
        self.calculate_streaks()

        # Grid Layout (1 column for sidebar, 2 for main content)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.setup_sidebar()
        self.setup_dashboard()

    def setup_sidebar(self):
        """Creates the checklist area on the left."""
        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        # Header
        self.logo_label = ctk.CTkLabel(self.sidebar, text="📋 DAILY HABITS", font=ctk.CTkFont(size=18, weight="bold"))
        self.logo_label.pack(pady=20, padx=20)

        # Scrollable checkbox frame
        self.checkbox_frame = ctk.CTkScrollableFrame(self.sidebar)
        self.checkbox_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Generating Checkboxes for habits with streak display
        for habit in self.habits.keys():
            habit_container = ctk.CTkFrame(self.checkbox_frame, fg_color="transparent")
            habit_container.pack(pady=8, padx=10, fill="x")
            
            cb = ctk.CTkCheckBox(habit_container, text=habit, font=("Roboto", 13))
            cb.pack(side="left", anchor="w")
            self.checkboxes[habit] = cb
            
            # Streak display
            streak_label = ctk.CTkLabel(
                habit_container, 
                text=f"🔥 {self.daily_streaks[habit]}", 
                font=("Roboto", 11),
                text_color="orange"
            )
            streak_label.pack(side="right", padx=5)
            self.streak_labels = getattr(self, 'streak_labels', {})
            self.streak_labels[habit] = streak_label

        # Status label
        self.status_label = ctk.CTkLabel(
            self.sidebar, 
            text="✓ Ready", 
            text_color="green", 
            font=("Roboto", 10)
        )
        self.status_label.pack(side="bottom", pady=5)

        # Buttons
        self.update_btn = ctk.CTkButton(
            self.sidebar, 
            text="💾 Sync Data", 
            command=self.refresh_charts,
            font=("Roboto", 12, "bold")
        )
        self.update_btn.pack(side="bottom", pady=10, padx=20, fill="x")

        self.clear_btn = ctk.CTkButton(
            self.sidebar, 
            text="🔄 Reset Today", 
            command=self.reset_daily_habits,
            font=("Roboto", 11)
        )
        self.clear_btn.pack(side="bottom", pady=5, padx=20, fill="x")

    def setup_dashboard(self):
        """Creates the visualization area on the right."""
        # Main container
        self.main_container = ctk.CTkFrame(self)
        self.main_container.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(1, weight=1)

        # Header
        self.title_label = ctk.CTkLabel(
            self.main_container, 
            text="📊 Performance Analytics", 
            font=ctk.CTkFont(size=22, weight="bold")
        )
        self.title_label.grid(row=0, column=0, pady=10, sticky="w")

        # Chart container
        self.chart_container = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.chart_container.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        # Statistics panel (below charts)
        self.stats_frame = ctk.CTkFrame(self.main_container, corner_radius=10)
        self.stats_frame.grid(row=2, column=0, sticky="ew", pady=10)
        
        self.stats_label = ctk.CTkLabel(
            self.stats_frame,
            text="",
            font=("Roboto", 11),
            justify="left"
        )
        self.stats_label.pack(padx=20, pady=15)

        self.create_visuals()
        self.update_statistics()

    def create_visuals(self):
        """Generates the Pie Chart and Bar Graph with improved styling."""
        # Clear previous canvas
        for widget in self.chart_container.winfo_children():
            widget.destroy()

        # Create a Matplotlib figure
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5), facecolor="#2b2b2b")
        
        # Colors for the charts
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']

        # 1. Pie Chart (Habit Weight Distribution)
        ax1.pie(
            self.habits.values(), 
            labels=self.habits.keys(), 
            autopct='%1.1f%%',
            colors=colors, 
            textprops={'color': "white", 'fontsize': 10},
            startangle=140
        )
        ax1.set_title("Habit Weight Distribution", color="white", fontsize=13, weight="bold", pad=20)

        # 2. Bar Chart (Success Rate)
        bars = ax2.bar(self.habits.keys(), self.habits.values(), color="#3a7ebf", edgecolor="white", linewidth=1.5)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax2.text(
                bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}%',
                ha='center', va='bottom', color='white', fontsize=10, weight='bold'
            )
        
        ax2.set_title("Completion Rate (%)", color="white", fontsize=13, weight="bold", pad=20)
        ax2.set_xlabel("Habits", color="white", fontsize=11, weight="bold")
        ax2.set_ylabel("Completion Rate (%)", color="white", fontsize=11, weight="bold")
        ax2.set_ylim(0, 100)
        ax2.tick_params(axis='x', colors='white', labelsize=10)
        ax2.tick_params(axis='y', colors='white', labelsize=10)
        ax2.set_facecolor("#2b2b2b")
        ax2.grid(axis='y', alpha=0.3, color='white')
        
        # Rotate x-axis labels for better readability
        plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')

        # Tight layout for better spacing
        fig.tight_layout()

        # Embedding the figure into Tkinter
        self.canvas = FigureCanvasTkAgg(fig, master=self.chart_container)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def update_statistics(self):
        """Update statistics display with habit insights."""
        total_completed = sum(1 for cb in self.checkboxes.values() if cb.get())
        best_habit = max(self.habits, key=self.habits.get)
        avg_completion = sum(self.habits.values()) / len(self.habits)
        
        stats_text = (
            f"📈 Total Completed Today: {total_completed}/{len(self.habits)} | "
            f"⭐ Best Habit: {best_habit} ({self.habits[best_habit]}%) | "
            f"📊 Average: {avg_completion:.1f}%"
        )
        
        self.stats_label.configure(text=stats_text)

    def refresh_charts(self):
        """Update habits based on checkbox states and refresh visualization."""
        self.status_label.configure(text="🔄 Syncing...", text_color="orange")
        self.update()
        
        # Update habit completion rates based on checkbox states
        for habit, cb in self.checkboxes.items():
            if cb.get():
                # Increase completion if checked
                self.habits[habit] = min(100, self.habits[habit] + 5)
                # Log to history
                today = datetime.now().strftime("%Y-%m-%d")
                if today not in [entry[0] for entry in self.habit_history[habit]]:
                    self.habit_history[habit].append((today, True))
            else:
                # Decrease if unchecked
                self.habits[habit] = max(0, self.habits[habit] - 3)
        
        self.calculate_streaks()
        self.save_data()
        self.redraw_charts()
        
        self.status_label.configure(text="✓ Synced!", text_color="green")
        print("✓ Data synchronized with database...")

    def redraw_charts(self):
        """Redraw charts with updated data."""
        self.create_visuals()
        self.update_statistics()
        
        # Update streak displays
        if hasattr(self, 'streak_labels'):
            for habit, label in self.streak_labels.items():
                label.configure(text=f"🔥 {self.daily_streaks[habit]}")

    def calculate_streaks(self):
        """Calculate daily streaks for each habit."""
        today = datetime.now()
        
        for habit, history in self.habit_history.items():
            streak = 0
            current_date = today
            
            # Look backwards from today to count consecutive days
            while True:
                date_str = current_date.strftime("%Y-%m-%d")
                # Check if habit was completed on this date
                completed = any(entry[0] == date_str and entry[1] for entry in history)
                
                if completed:
                    streak += 1
                    current_date -= timedelta(days=1)
                else:
                    break
            
            self.daily_streaks[habit] = streak

    def reset_daily_habits(self):
        """Reset all checkboxes for a new day."""
        for cb in self.checkboxes.values():
            cb.deselect()
        
        self.status_label.configure(text="✓ Reset!", text_color="green")
        self.save_data()
        print("✓ Daily habits reset for a new day!")

    def save_data(self):
        """Save habit data and history to JSON file."""
        data = {
            "habits": self.habits,
            "history": {k: v for k, v in self.habit_history.items()},
            "streaks": self.daily_streaks,
            "last_updated": datetime.now().isoformat()
        }
        
        try:
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2)
            print(f"✓ Data saved to {self.data_file}")
        except Exception as e:
            print(f"❌ Error saving data: {e}")

    def load_data(self):
        """Load habit data and history from JSON file."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.habits = data.get("habits", self.habits)
                    self.habit_history = defaultdict(list, data.get("history", {}))
                    self.daily_streaks = data.get("streaks", self.daily_streaks)
                print("✓ Data loaded from file")
            except Exception as e:
                print(f"❌ Error loading data: {e}")
        else:
            # Initialize history for new habits
            today = datetime.now().strftime("%Y-%m-%d")
            for habit in self.habits:
                self.habit_history[habit] = [(today, False)]
            self.save_data()

if __name__ == "__main__":
    app = HabitTracker()
    app.mainloop()
