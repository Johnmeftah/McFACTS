from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

plt.rcParams.update({"font.size": 14, "savefig.dpi": 400})

fractions = [0, 25, 50, 75, 100]
binary_populations = {}
merger_populations = {}

Path("figures").mkdir(exist_ok=True)

# loading the data and removing data types from column names
def load_table(file):
    data = pd.read_csv(file, sep=r"\s+")
    data.columns = data.columns.str.split("::").str[0]
    return data

# getting the initial binaries and mergers for each fraction
for fraction in fractions:
    folder = Path(f"runs_fraction_{fraction}")
    binaries = []

    for file in folder.glob("gal*/*_s01_blackholes_binary.txt"):
        binaries.append(load_table(file))

    binary_populations[fraction] = pd.concat(binaries) if binaries else pd.DataFrame()

    mergers = load_table(folder / "population_blackholes_merged.txt")
    merger_populations[fraction] = mergers.drop_duplicates(subset=["galaxy_id", "unique_id"]) # avoid double counting

    print(f"{fraction}% initial binaries:", len(binary_populations[fraction]),
          "mergers:", len(merger_populations[fraction]))

labels = [f"{fraction}%" for fraction in fractions]

# figure 1: initial binary population
plt.figure()
for i, fraction in enumerate(fractions):
    plt.bar(labels[i], len(binary_populations[fraction]), color=f"C{i}")

plt.xlabel("Requested initial binary fraction")
plt.ylabel("Number of initial binaries")
plt.title("Initial Binary Population")
plt.tight_layout()
plt.savefig("figures/initial_binary_population.png")

# figure 2: cumulative number of mergers
plt.figure()
for i, fraction in enumerate(fractions):
    mergers = merger_populations[fraction]
    times = np.sort(mergers["time_merged"] / 1e6) # converting years to myr
    counts = np.arange(1, len(times) + 1)

    # extending the curves to the beginning and end of the simulation
    times = np.r_[0, times, 0.7]
    counts = np.r_[0, counts, len(mergers)]

    plt.step(times, counts, where="post", label=labels[i], color=f"C{i}")

plt.xlabel("Time [Myr]")
plt.ylabel("Cumulative number of mergers")
plt.title("Cumulative Number of Mergers")
plt.xlim(0, 0.7)
plt.ylim(bottom=0)
plt.legend()
plt.tight_layout()
plt.savefig("figures/cumulative_mergers.png")

# figure 3: total number of mergers
plt.figure()
for i, fraction in enumerate(fractions):
    plt.bar(labels[i], len(merger_populations[fraction]), color=f"C{i}")

plt.xlabel("Requested initial binary fraction")
plt.ylabel("Number of mergers")
plt.title("Total Number of Mergers")
plt.tight_layout()
plt.savefig("figures/total_mergers.png")

# figure 4: initial binary semi-major axis
plt.figure(figsize=(8, 6))
rng = np.random.default_rng(42)

for i, fraction in enumerate(fractions):
    binaries = binary_populations[fraction]

    if not binaries.empty:
        separations = binaries["bin_sep"]
        x = rng.normal(i, 0.04, len(separations)) # avoiding overlapping points
        plt.scatter(x, separations, color=f"C{i}", alpha=0.8, s=35)
        plt.hlines(np.median(separations), i-0.2, i+0.2, color="black") # median

# figure 5: merger rate with baseline
plt.figure()

simulation_time_myr = 0.7
number_of_galaxies = 10

rates = []

for fraction in fractions:
    n_mergers = len(merger_populations[fraction])
    rate = n_mergers / (number_of_galaxies * simulation_time_myr)
    rates.append(rate)

baseline = rates[0]

# main line
plt.plot(labels, rates, marker="o", linewidth=2, color="black", label="Module prediction")

# baseline
plt.axhline(baseline, linestyle="--", linewidth=1.8, color="gray", label="0% baseline")

# colored markers
for i, rate in enumerate(rates):
    plt.scatter(labels[i], rate, s=90, color=f"C{i}", zorder=3)
    plt.text(i, rate + 0.3, f"{rate:.1f}", ha="center", fontsize=12)

plt.xlabel("Requested initial binary fraction")
plt.ylabel(r"Merger rate [$\mathrm{Gpc^{-3}\ yr^{-1}}$]")
plt.title("Merger Rate vs Initial Binary Fraction")
plt.ylim(min(rates) - 1, max(rates) + 2)
plt.legend()
plt.tight_layout()
plt.savefig("figures/merger_rate_line.png")


# figure 6: Fermi vs McFACTS merger rates
galaxy_num = 10
simulation_time = 0.7e6 # years
agn_density = 1e6 # Gpc^-3

# calculating McFACTS merger rates
mcfacts_rates = [
    len(merger_populations[fraction]) * agn_density
    / (galaxy_num * simulation_time)
    for fraction in fractions
]

# loading Fermi predictions
fermi = pd.read_csv("Fermi_merger_rates.csv")
fermi_rates = fermi["Predicted merger rate"]

plt.figure(figsize=(8, 6))

plt.plot(labels, mcfacts_rates, "o-",
         color="C0", linewidth=2, label="McFACTS")

plt.plot(fermi["Binary fraction"], fermi_rates, "s--",
         color="C1", linewidth=2, label="Fermi prediction")

plt.xlabel("Requested initial binary fraction")
plt.ylabel(r"Merger rate [Gpc$^{-3}$ yr$^{-1}$]")
plt.title("Fermi vs. McFACTS Merger Rates")
plt.ylim(bottom=0)
plt.legend()
plt.tight_layout()
plt.savefig("figures/merger_rate_comparison.png")








plt.xlabel("Requested initial binary fraction")
plt.ylabel(r"Initial binary semi-major axis [$R_g$]")
plt.title("Initial Binary Semi-major Axis")
plt.yscale("log")
plt.xticks(range(5), labels)
plt.xlim(-0.5, 4.5)
plt.tight_layout()
plt.savefig("figures/initial_binary_separation.png")


