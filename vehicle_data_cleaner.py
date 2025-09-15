import pandas as pd
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import os
import subprocess
from collections import Counter

# ---------- Functions ----------

def clean_data(df):
    # Strip strings and normalize text
    df = df.applymap(lambda x: x.strip() if isinstance(x, str) else x)
    df['State'] = df['State'].str.upper()
    df['Make'] = df['Make'].str.title()
    df['Model'] = df['Model'].str.title()
    return df

def validate_data(df):
    # Remove rows with missing critical info
    df = df.dropna(subset=['VIN', 'Year', 'State'])
    # Filter valid VINs (17 characters)
    df = df[df['VIN'].apply(lambda x: isinstance(x, str) and len(x) == 17)]
    return df

def filter_vehicles(df, year_min, year_max, state):
    filtered = df[(df['Year'].between(year_min, year_max)) & (df['State'] == state.upper())]
    return filtered

def summarize_vehicles(df):
    summary = {
        'Total Vehicles': len(df),
        'Makes Distribution': dict(Counter(df['Make'])),
        'Years Distribution': dict(Counter(df['Year']))
    }
    return summary

def open_csv(file_path):
    # Open the CSV in default Windows app (usually Excel)
    try:
        os.startfile(file_path)
    except Exception:
        subprocess.run(['start', file_path], shell=True)

# ---------- GUI ----------

def browse_file():
    file_path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
    entry_file.delete(0, tk.END)
    entry_file.insert(0, file_path)

def process_file():
    try:
        file_path = entry_file.get()
        if not file_path or not os.path.exists(file_path):
            messagebox.showerror("Error", "Please select a valid CSV file.")
            return

        year_min = int(entry_year_min.get())
        year_max = int(entry_year_max.get())
        state = entry_state.get().upper()

        df = pd.read_csv(file_path)
        df = clean_data(df)
        df = validate_data(df)
        filtered = filter_vehicles(df, year_min, year_max, state)

        if filtered.empty:
            messagebox.showinfo("No Results", f"No vehicles found in {state} between {year_min}-{year_max}.")
            output_text.config(state=tk.NORMAL)
            output_text.delete("1.0", tk.END)
            output_text.insert(tk.END, "No vehicles found.\n")
            output_text.config(state=tk.DISABLED)
            return

        # Select only the columns we want for output
        output_columns = ['Year', 'Make', 'Model', 'Email', 'Phone', 'City', 'State']
        filtered_output = filtered[output_columns]

        # Save to CSV
        output_file = os.path.join(os.path.dirname(file_path), "filtered_vehicles.csv")
        filtered_output.to_csv(output_file, index=False)

        # Display filtered vehicles in GUI
        output_text.config(state=tk.NORMAL)
        output_text.delete("1.0", tk.END)
        output_text.insert(tk.END, filtered_output.to_string(index=False))
        output_text.config(state=tk.DISABLED)

        # Show summary popup
        summary = summarize_vehicles(filtered_output)
        summary_text = f"Total Vehicles: {summary['Total Vehicles']}\nMakes: {summary['Makes Distribution']}\nYears: {summary['Years Distribution']}"
        messagebox.showinfo("Filtered Vehicles Summary", summary_text)

        # Open CSV automatically
        open_csv(output_file)

    except Exception as e:
        messagebox.showerror("Error", f"An error occurred:\n{e}")

# ---------- Tkinter Window ----------

window = tk.Tk()
window.title("Vehicle Data Cleaner")
window.geometry("700x500")
window.resizable(False, False)

# File Selection
tk.Label(window, text="Select CSV File:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
entry_file = tk.Entry(window, width=50)
entry_file.grid(row=0, column=1, padx=10, pady=10)
btn_browse = tk.Button(window, text="Browse", command=browse_file)
btn_browse.grid(row=0, column=2, padx=10, pady=10)

# Year Range
tk.Label(window, text="Year Range:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
entry_year_min = tk.Entry(window, width=10)
entry_year_min.grid(row=1, column=1, sticky="w")
entry_year_min.insert(0, "1997")
entry_year_max = tk.Entry(window, width=10)
entry_year_max.grid(row=1, column=1, padx=100, sticky="w")
entry_year_max.insert(0, "2006")

# State Filter
tk.Label(window, text="State:").grid(row=2, column=0, padx=10, pady=10, sticky="w")
entry_state = tk.Entry(window, width=10)
entry_state.grid(row=2, column=1, sticky="w")
entry_state.insert(0, "NY")

# Process Button
btn_process = tk.Button(window, text="Filter & Open CSV", command=process_file, bg="#4a90e2", fg="white", font=("Arial", 12))
btn_process.grid(row=3, column=0, columnspan=3, pady=10)

# Output Text Box for filtered vehicles
output_text = scrolledtext.ScrolledText(window, width=85, height=15, wrap=tk.WORD)
output_text.grid(row=4, column=0, columnspan=3, padx=10, pady=10)
output_text.config(state=tk.DISABLED)

window.mainloop()