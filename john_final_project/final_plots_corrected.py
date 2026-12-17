
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

plt.rcParams.update({"font.size": 14, "savefig.dpi": 400})

fractions = [0, 25, 50, 75, 100]
labels = [f"{fraction}%" for fraction in fractions]

binary_populations = {}
merger_populations = {}

# saving new figures separately to keep the old ones
figures = Path("figures_corrected")
figures.mkdir(exist_ok=True)

galaxy_num = 10
simulation_time = 0.7e6  # years
agn_density = 1e6  # Gpc^-3


# loading data and removing data types from column names
def load_table(file):
    data = pd.read_csv(file, sep=r"\s+")
    data.columns = data.columns.str.split("::").str[0]
    return data


# counting available binaries in each galaxy
source_counts = []

for file in sorted(Path("runs_source_10").glob("gal*/first_gen_blackholes_binary.txt")):
    source_counts.append(len(load_table(file)))

total_available = sum(source_counts)

print("Available binaries:", total_available)


# loading the initial binaries and mergers for each fraction
for fraction in fractions:
    folder = Path(f"runs_fraction_{fraction}")
    binaries = []

    for file in folder.glob("gal*/*_s01_blackholes_binary.txt"):
        binaries.append(load_table(file))

    # combining binaries from all galaxies
    binary_populations[fraction] = pd.concat(binaries) if binaries else pd.DataFrame()

    mergers = load_table(folder / "population_blackholes_merged.txt")

    # using galaxy ID and unique ID to avoid counting a merger twice
    merger_populations[fraction] = mergers.drop_duplicates(
        subset=["galaxy_id", "unique_id"]
    )


# calculating binary counts, merger counts and merger rates
initial_counts = []
expected_counts = []
merger_counts = []
selected_fractions = []
rates = []

for fraction in fractions:
    n_binaries = len(binary_populations[fraction])
    n_mergers = len(merger_populations[fraction])

    initial_counts.append(n_binaries)
    merger_counts.append(n_mergers)

    # rounding down the number of binaries in each galaxy
    expected = sum(int(n * fraction / 100) for n in source_counts)
    expected_counts.append(expected)

    # percentage of available binaries actually selected
    selected_fractions.append(100 * n_binaries / total_available)

    # converting to mergers per Gpc^3 per year
    rate = n_mergers * agn_density / (galaxy_num * simulation_time)
    rates.append(rate)

    print(f"{fraction}%: {n_binaries} initial binaries, {n_mergers} mergers")


# figure 1: cumulative number of mergers
plt.figure()

for i, fraction in enumerate(fractions):
    mergers = merger_populations[fraction]

    # sorting merger times and converting years to Myr
    times = np.sort(mergers["time_merged"] / 1e6)
    counts = np.arange(1, len(times) + 1)

    # extending the curves to the start and end of the simulation
    times = np.r_[0, times, simulation_time / 1e6]
    counts = np.r_[0, counts, len(mergers)]

    plt.step(times, counts, where="post", label=labels[i], color=f"C{i}")

plt.xlabel("Time [Myr]")
plt.ylabel("Cumulative number of mergers")
plt.title("Cumulative Number of Mergers")
plt.xlim(0, simulation_time / 1e6)
plt.ylim(bottom=0)
plt.legend()
plt.tight_layout()
plt.savefig(figures / "cumulative_mergers.png")


# figure 2: total number of mergers
plt.figure()

for i, fraction in enumerate(fractions):
    plt.bar(labels[i], merger_counts[i], color=f"C{i}")

plt.xlabel("Requested initial binary fraction")
plt.ylabel("Number of mergers")
plt.title("Total Number of Mergers")
plt.tight_layout()
plt.savefig(figures / "total_mergers.png")


# figure 3: initial binary semi-major axis
plt.figure(figsize=(8, 6))

# using a fixed seed to keep the scatter positions the same
rng = np.random.default_rng(42)

for i, fraction in enumerate(fractions):
    binaries = binary_populations[fraction]

    if not binaries.empty:
        separations = binaries["bin_sep"]

        # moving points slightly to avoid overlap
        x = rng.normal(i, 0.04, len(separations))

        plt.scatter(x, separations, color=f"C{i}", alpha=0.8, s=35)

        # black line shows the median separation
        plt.hlines(np.median(separations), i-0.2, i+0.2, color="black")

plt.xlabel("Requested initial binary fraction")
plt.ylabel(r"Initial binary semi-major axis [$R_g$]")
plt.title("Initial Binary Semi-major Axis")
plt.yscale("log")
plt.xticks(range(5), labels)
plt.xlim(-0.5, 4.5)
plt.tight_layout()
plt.savefig(figures / "initial_binary_separation.png")


# figure 4: merger rate with baseline
plt.figure()

plt.plot(labels, rates, "o-", color="black", linewidth=2,
         label="Module prediction")

# using the 0% run as the baseline
plt.axhline(rates[0], linestyle="--", color="gray", label="0% baseline")

for i, rate in enumerate(rates):
    plt.scatter(labels[i], rate, s=90, color=f"C{i}", zorder=3)
    plt.text(i, rate + 0.3, f"{rate:.1f}", ha="center", fontsize=12)

plt.xlabel("Requested initial binary fraction")
plt.ylabel(r"Merger rate [Gpc$^{-3}$ yr$^{-1}$]")
plt.title("Merger Rate vs Initial Binary Fraction")
plt.ylim(min(rates) - 1, max(rates) + 2)
plt.legend()
plt.tight_layout()
plt.savefig(figures / "merger_rate_line.png")


# figure 5: Fermi vs McFACTS merger rates
fermi = pd.read_csv("Fermi_merger_rates.csv")

plt.figure(figsize=(8, 6))

plt.plot(labels, rates, "o-", color="C0",
         linewidth=2, label="McFACTS")

plt.plot(fermi["Binary fraction"], fermi["Predicted merger rate"],
         "s--", color="C1", linewidth=2, label="Fermi prediction")

plt.xlabel("Requested initial binary fraction")
plt.ylabel(r"Merger rate [Gpc$^{-3}$ yr$^{-1}$]")
plt.title("Fermi vs. McFACTS Merger Rates")
plt.ylim(bottom=0)
plt.legend()
plt.tight_layout()
plt.savefig(figures / "merger_rate_comparison.png")


# saving the results for the final report
summary = pd.DataFrame({
    "Requested fraction (%)": fractions,
    "Available binaries": total_available,
    "Expected binaries": expected_counts,
    "Selected binaries": initial_counts,
    "Selected fraction (%)": selected_fractions,
    "Total mergers": merger_counts,
    "Merger rate (Gpc^-3 yr^-1)": rates
})

summary.to_csv("simulation_summary.csv", index=False)

print("\nSimulation summary:")
print(summary.to_string(index=False))

# checking if the selected binary counts match our expectations
if initial_counts == expected_counts:
    print("\nPASS: All binary counts match expectations.")
else:
    print("\nWARNING: Binary counts do not match expectations.")

plt.show()
