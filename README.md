<img src='docs/assets/logo_nwb_benchmarks.png' width='300'>

# NWB Benchmarks

NWB Benchmarks measures how long it takes to open NWB files and read slices of their data, and how much network
traffic that causes. It covers files streamed from the cloud (the DANDI Archive on AWS S3), copies on a local disk, and
the download itself. The suite compares the common ways to read remote files (`fsspec` over HTTPS and S3, `remfile`,
the HDF5 ROS3 driver, LINDI and Zarr), with and without a local cache, on extracellular electrophysiology, optical
physiology and intracellular electrophysiology test files. It is a customization of
[airspeed velocity](https://asv.readthedocs.io/en/stable/) (ASV) that keeps every raw sample and records the machine
and the software environment of each run. It is for people who develop or tune NWB reading tools and storage layouts,
and for anyone who has to decide how to read NWB data from the cloud.

Documentation: https://nwb-benchmarks.readthedocs.io/en/latest/



## Quick Start

Clone the repository and create the conda environment, which installs the package in editable mode:

```
git clone https://github.com/NeurodataWithoutBorders/nwb-benchmarks.git
cd nwb-benchmarks
conda env create --file environments/nwb_benchmarks.yaml --no-default-packages
conda activate nwb_benchmarks
```

Run the benchmarks from the root of the clone, with all changes committed. Start with a single benchmark to check that
the installation works:

```
nwb_benchmarks run --bench time_remote_file_reading.HDF5H5pyFileReadBenchmark.time_read_hdf5_h5py_remfile_no_cache
```

Then run the full suite, which is best left running overnight:

```
nwb_benchmarks run
```

The commands and their main flags:

| Command | What it does |
| --- | --- |
| `nwb_benchmarks run` | Runs the whole suite, which takes a long time. |
| `nwb_benchmarks run --bench <pattern>` | Runs the benchmarks whose name matches the regular expression, for example `--bench time_remote_slicing`. |
| `nwb_benchmarks run --random` | Runs one benchmark chosen at random, with all of its parameter sets. |
| `nwb_benchmarks run --debug` | Shows the verbose ASV output with full tracebacks and saves it to a log file. |
| `nwb_benchmarks generate_figures` | Generates figures from the collected results into `./figures`. |
| `nwb_benchmarks clean` | Deletes the local result, machine, environment and log files and the cache. Downloaded test files are kept. |
| `nwb_benchmarks config_set_cache <directory>` | Sets the directory for cached and downloaded files. Give the absolute path of an existing directory that holds nothing else: `run` and `clean` delete everything in it except its `downloads` folder. |

Some benchmark families need more setup or are off by default:

- Network tracking benchmarks need [`tshark`](https://tshark.dev/setup/install), the
  `NWB_BENCHMARKS_NETWORK_INTERFACE` variable and, on macOS and Linux, `sudo -E nwb_benchmarks run`. They are skipped
  if `tshark` is not found.
- Benchmarks that download the whole HDF5 and Zarr test files run only if `RUN_DOWNLOAD_BENCHMARKS` is set to a
  non-empty value. The benchmarks that read local copies use those downloaded files and are skipped until they exist.
- Incremental slicing benchmarks run only if `RUN_INCREMENTAL_SLICING_BENCHMARKS` turns them on, for example with
  `true`.

`generate_figures` needs extra packages. Install them from the root of the clone with
`pip install --group database --group figures scipy` (pip 25.1 or newer).

See [Setup](https://nwb-benchmarks.readthedocs.io/en/latest/setup.html) and
[Running the Benchmarks](https://nwb-benchmarks.readthedocs.io/en/latest/running_benchmarks.html) for the details.



## Results

Each successful `nwb_benchmarks run` writes JSON files under `~/.nwb_benchmarks`: the measurements in `results/`, and
the descriptions of the hardware and of the installed packages in `machines/` and `environments/`.

Results from all contributors are collected in the
[nwb-benchmarks-results](https://github.com/NeurodataWithoutBorders/nwb-benchmarks-results) repository.
`nwb_benchmarks generate_figures` clones that repository, or updates its cached clone, and generates the figures from
it. At present the figures use only the results recorded under a fixed list of machine IDs, so results from any other
machine, your own included, do not appear in them.

There are two ways to contribute results:

- **A machine that runs the suite regularly.** Register it as a self-hosted GitHub Actions runner of the
  [nwb-benchmarks-runners](https://github.com/brain-bbqs-runners/nwb-benchmarks-runners) repository. Its scheduled
  workflows run the benchmarks and upload the new files.
- **A one-off run.** Copy the files from the three folders into a fork of the results repository and open a pull
  request.

[Contributing Results](https://nwb-benchmarks.readthedocs.io/en/latest/running_benchmarks.html#contributing-results)
has the steps for a one-off run, and points to the README of the runners repository for registering a runner.



## Test Data

The test files are in three dandisets, one per format.

HDF5: https://dandiarchive.org/dandiset/000717

Zarr: https://dandiarchive.org/dandiset/000719

LINDI: https://sandbox.dandiarchive.org/dandiset/213889



## Contributing

[Writing Benchmarks](https://nwb-benchmarks.readthedocs.io/en/latest/writing_benchmarks.html) explains how to add a
benchmark. [Development](https://nwb-benchmarks.readthedocs.io/en/latest/development.html) covers the development
environment, the coding style and the unit tests. In short:

```
pip install -e . --group all
pre-commit install
pytest tests
```



## Building the Documentation

The documentation is built with Python 3.11, as on Read the Docs. Use an environment separate from the benchmark one,
because the pinned Sphinx version does not run on Python 3.13.

To build the documentation locally, first install the additional packages required by executing the command...

```
pip install -r docs/requirements-rtd.txt
```

then build the docs by executing the command...

```
sphinx-build -M html docs docs/build
```
