import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.ticker import FormatStrFormatter, MaxNLocator


#%% sample data 

data_dicts = {}
data_dicts['Deepak Singh'] = pd.DataFrame({
    "GCT_Raw": ["Right Foot GCT","Right Foot GCT","Right Foot GCT","Right Foot GCT","Left Foot GCT","Left Foot GCT","Left Foot GCT","Left Foot GCT"],
    "Duration": [0.161, 0.154, 0.151, 0.156, 0.143, 0.157, 0.151, 0.147],
    "Position": [1,2,3,4,1,2,3,4]
})

step_length_df = pd.DataFrame({
    "Athlete": ['Deepak Singh','Deepak Singh','Deepak Singh','Deepak Singh','Deepak Singh'],
    "Step_Length": [2.01,2.07,2.05,2.05,2.03]
})

male_ref_values = {
    "Speed": 8.50,
    "RGCT": 0.09,
    "LGCT":0.09, 
    "SL": 2.18,
    "SF": 5.50
}

female_ref_values = {
    "Speed": 8.50,
    "RGCT": 0.09,
    "LGCT":0.09, 
    "SL": 2.18,
    "SF": 5.50
}

report_df = pd.read_excel("athlete_data.xlsx")

#%% 

# Assumes these exist in your environment:
# - report_df with columns: name, gender, ten_m_speed_best, step_freq_best
# - step_length_df with columns: Athlete, Step_Length
# - data_dicts[name] dataframe with columns: GCT_Raw, Position, Duration_pro
# - male_ref_values / female_ref_values dicts with keys: Speed, RGCT, LGCT, SL, SF

def format_ticks(ax, fontsize=14):
    ax.yaxis.set_major_formatter(FormatStrFormatter('%.2f'))
    ax.tick_params(axis='both', labelsize=fontsize, width=2)

def format_lineplot_ticks(ax, y_fontsize=14, x_fontsize=14):
    # Y-axis → 2 decimal places
    ax.yaxis.set_major_formatter(FormatStrFormatter('%.3f'))

    # X-axis → integers only (no decimals)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))

    ax.tick_params(axis='y', labelsize=y_fontsize, width=2)
    ax.tick_params(axis='x', labelsize=x_fontsize, width=2)



for name, gender in zip(report_df["name"], report_df["gender"]):

    # ---------------------------
    # 1) Athlete-specific data
    # ---------------------------

    # Step length for this athlete only
    step_df = (
        step_length_df.loc[step_length_df["Athlete"] == name]
        .dropna(subset=["Step_Length"])
        .reset_index(drop=True)
    )

    # Raw biomechanics df for athlete
    temp_df = data_dicts[name].copy()

    # Right/Left GCT sorted by Position
    rgct = (
        temp_df.loc[temp_df["GCT_Raw"] == "Right Foot GCT"]
        .sort_values("Position")
        .reset_index(drop=True)
    )
    lgct = (
        temp_df.loc[temp_df["GCT_Raw"] == "Left Foot GCT"]
        .sort_values("Position")
        .reset_index(drop=True)
    )

    # Data for plots (confirmed column name)
    rgct_data = rgct["Duration"].dropna().to_numpy()
    lgct_data = lgct["Duration"].dropna().to_numpy()
    step_data = step_df["Step_Length"].dropna().to_numpy()

    # Actual (best) values
    # (If duplicates exist for name, iloc[0] takes the first)
    speed_data = report_df.loc[report_df["name"] == name, "ten_m_speed_best"].iloc[0]
    sf_data    = report_df.loc[report_df["name"] == name, "step_freq_best"].iloc[0]

    # ---------------------------
    # 2) Reference values by gender
    # ---------------------------
    if str(gender).strip().lower() == "male":
        refs = male_ref_values
    else:
        refs = female_ref_values

    speed_ref = refs["Speed"]
    rgct_ref  = refs["RGCT"]
    lgct_ref  = refs["LGCT"]
    sl_ref    = refs["SL"]
    sf_ref    = refs["SF"]

    # ---------------------------
    # 3) 4x6 subplot layout using GridSpec
    #    - GCT: top-left 2x2 (rows 0-1, cols 0-1)
    #    - Step Length: bottom-left 2x2 (rows 2-3, cols 0-1)
    #    - Speed bars: top-right (rows 0-1, cols 2-5)
    #    - Step Freq bars: bottom-right (rows 2-3, cols 2-5)
    # ---------------------------
    fig = plt.figure(figsize=(14, 9))
    gs = gridspec.GridSpec(
        nrows=4, ncols=6,
        figure=fig,
        wspace=0.8, hspace=0.9
    )

    ax_gct   = fig.add_subplot(gs[0:2, 0:4])  # 4 cols wide
    ax_sl    = fig.add_subplot(gs[2:4, 0:4])  # 4 cols wide
    ax_speed = fig.add_subplot(gs[0:2, 4:6])  # 2 cols wide
    ax_sf    = fig.add_subplot(gs[2:4, 4:6])  # 2 cols wide
    
    format_lineplot_ticks(ax_gct)
    format_lineplot_ticks(ax_sl)
    format_ticks(ax_speed, fontsize=14)
    format_ticks(ax_sf, fontsize=14)

     
    # ---------------------------
    # 4) GCT plot (bigger)
    # ---------------------------
    if rgct_data.size > 0:
        x_r = np.arange(1, rgct_data.size + 1)
        ax_gct.plot(
            x_r, rgct_data,
            marker="o", linewidth=2,
            color="tab:red",
            label="Right Foot"
        )
        ax_gct.axhline(
            rgct_ref,
            linestyle="--", linewidth=2,
            color="darkred",
            label="Right Ref Value"
        )

    if lgct_data.size > 0:
        x_l = np.arange(1, lgct_data.size + 1)
        ax_gct.plot(
        x_l, lgct_data,
        marker="o", linewidth=2,
        color="tab:blue",
        label="Left Foot"
        )
        ax_gct.axhline(
        lgct_ref,
        linestyle="--", linewidth=2,
        color="navy",
        label="Left Ref Value"
        )

    ax_gct.set_title("Ground Contact Time", fontsize=16, fontweight="bold")
    ax_gct.set_xlabel("Contact Number", fontsize=14, fontweight="bold")
    ax_gct.set_ylabel("GCT (s)", fontsize=14, fontweight="bold")
    ax_gct.grid(True, linestyle="--", alpha=0.5)
    ax_gct.legend(fontsize=12)


    # ---------------------------
    # 5) Step Length plot (bigger)
    # ---------------------------
    if step_data.size > 0:
        x_s = np.arange(1, step_data.size + 1)
        ax_sl.plot(x_s, step_data, marker="o", linewidth=2, label="Step Length", color = "#3BB20A")
        ax_sl.axhline(sl_ref, linestyle="--", linewidth=2, label="Ref Value",color = "#3BB20A")

    ax_sl.set_title("Step Length", fontsize=16, fontweight="bold")
    ax_sl.set_xlabel("Step Number", fontsize=14, fontweight="bold")
    ax_sl.set_ylabel("Step Length (m)", fontsize=14, fontweight="bold")
    ax_sl.grid(True, linestyle="--", alpha=0.5)
    ax_sl.legend(fontsize=12)

    # ---------------------------
    # 6) Speed bar plot (Actual vs Ref)
    #    Actual = orange, Ref = green
    # ---------------------------
    speed_vals = [speed_data, speed_ref]
    ax_speed.bar(["Value", "Ref Value"], speed_vals, color=["#f77237", "#4889CE"])
    ax_speed.set_title("10m Speed (m/s)", fontsize=16, fontweight="bold")
    ax_speed.grid(True, axis="y", linestyle="--", alpha=0.5)

    for i, v in enumerate(speed_vals):
        if pd.isna(v):
            continue

        ax_speed.text(
            i,
            float(v) * 0.98,        # slightly below top of bar
            f"{float(v):.2f}",
            ha="center",
            va="top",
            fontsize=14,
            fontweight="bold",
            color="white"           # good contrast inside bar
        )

    # ---------------------------
    # 7) Step Frequency bar plot (Actual vs Ref)
    #    Actual = orange, Ref = green
    # ---------------------------
    sf_vals = [sf_data, sf_ref]
    ax_sf.bar(["Value", "Ref Value"], sf_vals, color=["#f77237", "#4889CE"])
    ax_sf.set_title("Step Frequency (steps/s)", fontsize=16, fontweight="bold")
    ax_sf.grid(True, axis="y", linestyle="--", alpha=0.5)

    for i, v in enumerate(sf_vals):
        if pd.isna(v):
            continue

        ax_sf.text(
            i,
            float(v) * 0.98,
            f"{float(v):.2f}",
            ha="center",
            va="top",
            fontsize=14,
            fontweight="bold",
            color="white"
        )

    plt.tight_layout()

    fig_path = os.path.join(r"E:\Self_Projects\py_Report_Generator\plots",f"{name}.jpg")

    fig.savefig(fig_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
