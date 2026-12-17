
from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent
fractions = [50, 75]

binary_results = []
bh_results = []


def load_table(path):
    df = pd.read_csv(path, sep=r"\s+")

    # remove data types from column names
    df.columns = df.columns.str.split("::").str[0]

    return df


for fraction in fractions:

    run = base / f"runs_fraction_{fraction}"

    mergers = load_table(run / "population_blackholes_merged.txt")

    # remove duplicate mergers
    mergers = mergers.drop_duplicates(["galaxy_id", "unique_id"])

    for galaxy in range(10):

        path = run / f"gal{galaxy:02d}/gal{galaxy:02d}_s01_blackholes_binary.txt"

        initial = load_table(path) if path.exists() else pd.DataFrame()
        merged = mergers[mergers["galaxy_id"] == galaxy]

        initial_pairs = set()
        initial_bhs = set()

        # get the initial binaries and their components
        for _, bh in initial.iterrows():

            binary_id = bh["unique_id"]
            pair = frozenset([bh["parent_unique_id"], bh["parent_unique_id_2"]])

            initial_pairs.add(pair)
            initial_bhs.update(pair)

            # check if the initial binary ID appears in the merger file
            match = merged[merged["unique_id"] == binary_id]

            matched = not match.empty
            merger_time = None

            # convert merger time from years to Myr
            if matched:
                merger_time = match["time_merged"].iloc[0] / 1e6

            binary_results.append([
                fraction,
                galaxy,
                binary_id,
                bh["mass"],
                bh["mass_2"],
                bh["bin_sep"],
                bh["bin_ecc"],
                matched,
                merger_time
            ])

        original = 0
        new = 0
        other = 0

        for _, bh in merged.iterrows():

            pair = frozenset([bh["parent_unique_id"], bh["parent_unique_id_2"]])

            # both BHs were originally in the same binary
            if pair in initial_pairs:
                original += 1

            # at least one initial BH merged with a different partner
            elif pair & initial_bhs:
                new += 1

            # neither BH ID belongs to the initial binary population
            else:
                other += 1

        bh_results.append([
            fraction, galaxy, original, new, other, len(merged)
        ])


# save the initial binary results
binary_df = pd.DataFrame(binary_results, columns=[
    "Fraction", "Galaxy", "Binary ID", "Mass 1", "Mass 2",
    "Separation", "Eccentricity", "Merged", "Merger time (Myr)"
])

binary_df.to_csv(base / "initial_binary_outcomes.csv", index=False)


# save the individual BH results
bh_df = pd.DataFrame(bh_results, columns=[
    "Fraction", "Galaxy", "Original partners",
    "New partners", "Other mergers", "Total"
])

bh_df.to_csv(base / "initial_bh_merger_outcomes.csv", index=False)


# print the results
print("\nInitial binary ID matches:")
print(binary_df.groupby("Fraction")["Merged"].agg(["count", "sum"]))

print("\nResults for each galaxy:")
print(bh_df.to_string(index=False))

print("\nTotal mergers:")
print(bh_df.groupby("Fraction")[
    ["Original partners", "New partners", "Other mergers", "Total"]
].sum())
