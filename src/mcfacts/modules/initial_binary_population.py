import os
from mcfacts.objects.timeline import TimelineActor
from mcfacts.objects.snapshot import TxtSnapshotHandler
from mcfacts.objects.agn_object_array import AGNBlackHoleArray, AGNBinaryBlackHoleArray


# selecting a fraction of existing binaries without replacement
# keeping their original physical properties unchanged
def select_initial_binaries(binaries, fraction, random_generator):

    if not 0 <= fraction <= 1:
        raise ValueError("binary fraction must be between 0 and 1")

    # making a copy so we don't change the original population
    selected_binaries = binaries.copy()

    selected_ids = random_generator.choice(
        binaries.unique_id,
        size=int(len(binaries) * fraction), # round down to a whole number of binaries
        replace=False # don't select the same binary twice
    )

    selected_binaries.keep_only(selected_ids)
    return selected_binaries


# adding an initial binary population before the main simulation starts
class InitialBinaryPopulation(TimelineActor):

    # initializing the timeline actor
    # storing the id of the galaxy we're working with
    def __init__(self, galaxy_id, settings=None):
        super().__init__("Initial Binary Population", settings)
        self.galaxy_id = int(galaxy_id)

    # loading and selecting existing binaries for the current galaxy
    # moving their components from the single bh population to the binary population
    def perform(self, timestep, timestep_length, time_passed,
                filing_cabinet, agn_disk, random_generator):

        fraction = self.settings.initial_binary_fraction

        if not 0 <= fraction <= 1:
            raise ValueError("binary fraction must be between 0 and 1")

        if fraction == 0:
            return

        # loading a different binary population for each galaxy
        binary_file = self.settings.initial_binary_file.format(galaxy_id=self.galaxy_id)

        if not os.path.isfile(binary_file):
            raise FileNotFoundError(binary_file)

        directory, filename = os.path.split(binary_file)
        prefix = filename.removesuffix("_blackholes_binary.txt") # the loader needs the snapshot name
        cabinet = TxtSnapshotHandler().load_cabinet(directory or ".", prefix)

        # some galaxies may not have any existing binaries
        if self.settings.bbh_array_name not in cabinet:
            return

        binaries = cabinet.get_array(self.settings.bbh_array_name, AGNBinaryBlackHoleArray)
        selected_binaries = select_initial_binaries(binaries, fraction, random_generator)

        if len(selected_binaries) == 0:
            return

        # getting the ids of both bhs in each selected binary
        component_ids = list(selected_binaries.parent_unique_id) + list(selected_binaries.parent_unique_id_2)

        # making sure a bh doesn't belong to more than one selected binary
        if len(component_ids) != len(set(component_ids)):
            raise ValueError("duplicate binary components")

        # single bhs can exist in any of these arrays
        array_names = [
            self.settings.bh_prograde_array_name,
            self.settings.bh_retrograde_array_name,
            self.settings.bh_inner_disk_array_name
        ]

        # getting the single bh arrays and their ids
        single_bh_arrays = []
        single_bh_ids = set()

        for array_name in array_names:
            if array_name in filing_cabinet:
                single_bhs = filing_cabinet.get_array(array_name, AGNBlackHoleArray)
                single_bh_arrays.append(single_bhs)
                single_bh_ids.update(single_bhs.unique_id)

        # make sure we're not introducing extra bhs
        if not set(component_ids).issubset(single_bh_ids):
            raise ValueError("binary components not found in single bh population")

        # removing the binary components to avoid double counting
        for single_bhs in single_bh_arrays:
            single_bhs.remove_all(selected_binaries.parent_unique_id)
            single_bhs.remove_all(selected_binaries.parent_unique_id_2)

        # resetting the time and galaxy id for the new simulation
        selected_binaries.time[:] = time_passed
        selected_binaries.galaxy_id[:] = self.galaxy_id

        filing_cabinet.create_or_append_array(self.settings.bbh_array_name, selected_binaries)
        filing_cabinet.consistency_check() # check for duplicate object ids