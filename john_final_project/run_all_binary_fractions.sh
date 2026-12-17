#!/bin/bash
set -e

# warning before overwriting existing results
echo "WARNING: This will overwrite existing simulation results."
read -r -p "Do you want to continue? (yes/no): " answer

if [[ "$answer" != "yes" ]]; then
    echo "Simulation cancelled."
    exit 0
fi

# running all five initial binary fractions
for fraction in 0 25 50 75 100
do
    echo "Running $fraction% initial binary fraction"

    value=$(awk "BEGIN {print $fraction/100}")

    # updating the binary fraction and output directory
    sed "s|^initial_binary_fraction =.*|initial_binary_fraction = $value|; s|^output_dir =.*|output_dir = ./runs_fraction_$fraction|" binary_test.ini > temp.ini

    # running the simulation
    mcfacts run -s temp.ini --overwrite_files=True
done

# removing the temporary settings file
rm temp.ini

echo "All simulations completed."