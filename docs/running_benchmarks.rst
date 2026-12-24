Running the Benchmarks
======================

Before running the benchmark suite, please ensure you are not running any additional heavy processes in the background to avoid interference or bottlenecks.

Also, please ensure prior to running the benchmark that all code changes have been committed to your local branch.

For the most stable results, only run the benchmarks on the ``main`` branch.

To run the full benchmark suite, including network tracking tests (which require ``sudo`` on Mac and Linux platforms due to the
use of `psutil net_connections <https://psutil.readthedocs.io/en/latest/#psutil.net_connections>`_), first determine which network
interface you want to monitor (e.g., ``en0``, ``eth0``, etc.). You can typically find this information via your system settings,
or by running commands like ``ifconfig`` or ``ip addr`` in your terminal. On Linux/MacOS, this command will return the default
network interface name for internet connectivity:

.. code-block::

    route get default | awk '/interface:/{print $NF}'

On Windows, in Powershell, you can use:

.. code-block::

    Get-NetAdapter | Where-Object {$_.Status -eq "Up"}

and select the appropriate interface name from the output.

Then, set the environment variable ``NWB_BENCHMARKS_NETWORK_INTERFACE`` to the desired network interface.
For example, in a Unix-like terminal (Linux or macOS), you can do:

.. code-block::

    export NWB_BENCHMARKS_NETWORK_INTERFACE=en0

On Windows, you can use:

.. code-block::

    $env:NWB_BENCHMARKS_NETWORK_INTERFACE="Ethernet"

On Windows, or if ``tshark`` is not installed on the path, you may also need to set the ``TSHARK_PATH`` environment
variable to the absolute path to the ``tshark`` executable (e.g., ``tshark.exe``) on your system.

Then, simply call...

.. code-block::

    sudo -E nwb_benchmarks run

Or drop the ``sudo`` if on Windows.

Many of the current tests can take several minutes to complete; the entire suite will take many times that. Grab some coffee, read a book, or better yet (when the suite becomes larger) just leave it to run overnight.


Environment Variables
---------------------

The benchmark suite uses a few optional environment variables to configure network tracking and to opt in to
long-running benchmark families that are disabled by default.

``NWB_BENCHMARKS_NETWORK_INTERFACE``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Network tracking benchmarks monitor traffic on a specific network interface. Set ``NWB_BENCHMARKS_NETWORK_INTERFACE``
to the interface that should be monitored, for example ``en0`` on macOS or ``eth0`` on many Linux systems:

.. tabs::

    .. group-tab:: macOS / Linux

        .. code-block:: bash

            export NWB_BENCHMARKS_NETWORK_INTERFACE=en0

    .. group-tab:: Windows (PowerShell)

        .. code-block:: powershell

            $env:NWB_BENCHMARKS_NETWORK_INTERFACE="Ethernet"

If this variable is not set, the package will warn when ``tshark`` is available. Network tracking results may be
missing or invalid until a suitable interface is configured.

``TSHARK_PATH``
~~~~~~~~~~~~~~~

Network tracking benchmarks require the ``tshark`` executable. If ``tshark`` is installed on your ``PATH``, no extra
configuration is needed. Otherwise, set ``TSHARK_PATH`` to the absolute path to the executable:

.. tabs::

    .. group-tab:: macOS / Linux

        .. code-block:: bash

            export TSHARK_PATH=/path/to/tshark

    .. group-tab:: Windows (PowerShell)

        .. code-block:: powershell

            $env:TSHARK_PATH="C:\Program Files\Wireshark\tshark.exe"

If ``tshark`` cannot be found, network tracking benchmarks are skipped.

``RUN_DOWNLOAD_BENCHMARKS``
~~~~~~~~~~~~~~~~~~~~~~~~~~~

Benchmarks that download entire remote test files are disabled by default because they can take a long time and consume
substantial bandwidth and disk space. Set ``RUN_DOWNLOAD_BENCHMARKS`` to any non-empty value to include them:

.. tabs::

    .. group-tab:: macOS / Linux

        .. code-block:: bash

            export RUN_DOWNLOAD_BENCHMARKS=true

    .. group-tab:: Windows (PowerShell)

        .. code-block:: powershell

            $env:RUN_DOWNLOAD_BENCHMARKS="true"

``RUN_INCREMENTAL_SLICING_BENCHMARKS``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Incremental slicing benchmarks are disabled by default because they can be long-running. Set
``RUN_INCREMENTAL_SLICING_BENCHMARKS`` to opt in. The value can either enable all incremental slicing benchmarks or
select specific data modalities.

Accepted disabled values are unset, empty, ``false``, ``0``, ``no``, or ``off``.

Accepted values to run all incremental slicing modalities are ``true``, ``1``, ``yes``, ``on``, or ``all``:

.. tabs::

    .. group-tab:: macOS / Linux

        .. code-block:: bash

            export RUN_INCREMENTAL_SLICING_BENCHMARKS=true

    .. group-tab:: Windows (PowerShell)

        .. code-block:: powershell

            $env:RUN_INCREMENTAL_SLICING_BENCHMARKS="true"

Accepted modality names are ``ecephys``, ``ophys``, and ``icephys``. To run only one modality:

.. tabs::

    .. group-tab:: macOS / Linux

        .. code-block:: bash

            export RUN_INCREMENTAL_SLICING_BENCHMARKS=icephys

    .. group-tab:: Windows (PowerShell)

        .. code-block:: powershell

            $env:RUN_INCREMENTAL_SLICING_BENCHMARKS="icephys"

To run multiple modalities, provide a comma-separated list:

.. tabs::

    .. group-tab:: macOS / Linux

        .. code-block:: bash

            export RUN_INCREMENTAL_SLICING_BENCHMARKS=icephys,ophys

    .. group-tab:: Windows (PowerShell)

        .. code-block:: powershell

            $env:RUN_INCREMENTAL_SLICING_BENCHMARKS="icephys,ophys"

Invalid values raise an error when the benchmark suite is imported so that misspellings do not accidentally run the
wrong set of benchmarks.

Example: running only icephys incremental slicing benchmarks
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. tabs::

    .. group-tab:: macOS / Linux

        .. code-block:: bash

            export RUN_INCREMENTAL_SLICING_BENCHMARKS=icephys
            nwb_benchmarks run --bench track_incremental_slicing --debug

    .. group-tab:: Windows (PowerShell)

        .. code-block:: powershell

            $env:RUN_INCREMENTAL_SLICING_BENCHMARKS="icephys"
            nwb_benchmarks run --bench track_incremental_slicing --debug


Additional Flags
----------------

Subset of the Suite
~~~~~~~~~~~~~~~~~~~

To run only a single benchmark suite or a single case within a benchmark, use the command...

.. code-block::

    nwb_benchmarks run --bench <benchmark file stem or module.class.test function names>

For example,

.. code-block::

    nwb_benchmarks run --bench time_remote_file_reading.HDF5H5pyFileReadBenchmark.time_read_hdf5_h5py_remfile_no_cache

The value is a regular expression that ASV matches against ``module.Class.method({parameters})``, so it can also
select a single parameter set of a benchmark. For example, to run only the ophys case of a benchmark...

.. code-block::

    nwb_benchmarks run --bench "time_remote_file_reading.HDF5H5pyFileReadBenchmark.time_read_hdf5_h5py_remfile_no_cache\(\{'name': 'OphysTestCase'"

One benchmark at random
~~~~~~~~~~~~~~~~~~~~~~~

To run a single benchmark chosen at random from the suite, with all of its parameter sets...

.. code-block::

    nwb_benchmarks run --random

The benchmark is chosen among those that would run, so a benchmark disabled through the environment variables above
is never chosen. Its name is printed before the run starts. Scheduled runners use this to spread the suite over many
short runs instead of one long one. ``--random`` cannot be combined with ``--bench``.

Debug mode
~~~~~~~~~~

If you want to get a full traceback to examine why a new test might be failing, simply add the flag...

.. code-block::

    nwb_benchmarks run --debug

Setting this flag will also override the ``repeat`` parameter of benchmarks and set it to 1, so that you can quickly
iterate on the code and see the results of your changes without having to wait for the full suite to run.

Setting this flag will also skip the reminder about contributing results, since debug runs are not meant to be shared.

Contributing Results
--------------------

Each successful ``nwb_benchmarks run`` writes three kinds of JSON files under ``~/.nwb_benchmarks``:

* ``results/`` holds the measurements of each run,
* ``machines/`` and ``environments/`` hold the hardware and package descriptions the results refer to (written
  once per unique configuration).

The environment file describes the interpreter that ran the benchmarks, whether or not its conda environment was
activated in the shell. ``nwb_benchmarks run`` first records every installed Python distribution (from
``importlib.metadata``), the conda packages of the prefix of that interpreter (``conda list --prefix <prefix> --json``,
if a ``conda``, ``mamba`` or ``micromamba`` executable is found), and the versions that the loaded libraries report for
``h5py``, HDF5, ``zarr``, ``numcodecs``, OpenSSL and the other I/O libraries. The run stops before the benchmarks start if
``pynwb`` is not installed in that interpreter. The raw capture, including diagnostics such as paths and capture
warnings, is kept in ``.asv/.raw_environment_info.json``. The ``environments/`` file only keeps the sorted package and
version content, in the original structure: one key holding the Python version string, mapped to the list of
``name``/``version``/``build``/``channel`` records (the conda packages, or the installed distributions with channel
``pypi`` if conda was unavailable). The remaining capture is added under an additional ``runtime`` key, with
``conda_available``, ``python_distributions`` and ``runtime_versions``, so files written before this field existed are
still read. The environment ID is the checksum of that content, so it does not depend on paths or on the order of the
packages.

Results from all contributors are collected in the central
`nwb-benchmarks-results <https://github.com/NeurodataWithoutBorders/nwb-benchmarks-results>`_ repository, which
mirrors these three folders. There are two ways to get your files there.

Automated runs
~~~~~~~~~~~~~~

Machines that run the suite regularly should be registered as self-hosted GitHub Actions runners of the
`nwb-benchmarks-runners <https://github.com/brain-bbqs-runners/nwb-benchmarks-runners>`_ repository. Its scheduled
workflows run the suite, then commit the new files to the central repository with one upload token that all runners
share. The token is stored as a secret of the runners repository and is only used by a job on a GitHub-hosted runner,
so it never reaches a contributor's machine and results can be contributed by many people without sharing
credentials. See the runners repository's README for the setup steps.

Manual contribution
~~~~~~~~~~~~~~~~~~~

For one-off runs, open a pull request against the central repository:

.. code-block::

    <Fork https://github.com/NeurodataWithoutBorders/nwb-benchmarks-results on GitHub>
    git clone https://github.com/<your GitHub username>/nwb-benchmarks-results
    cd nwb-benchmarks-results
    git checkout -b new_results_from_<...>
    cp ~/.nwb_benchmarks/results/*.json results/
    cp ~/.nwb_benchmarks/machines/*.json machines/
    cp ~/.nwb_benchmarks/environments/*.json environments/
    git add results machines environments
    git commit -m "New results from ...."
    git push

Then, open a PR to merge the results to the ``main`` branch of the central repo.

.. note::

    When running tests with ``sudo`` the new results may be owned by ``root``. To avoid having to run pre-commit hooks
    in sudo you may need to change the owner of the results first, e.g., via ``sudo chown -R <new_owner> ~/.nwb_benchmarks``.

.. note::

    Each result file should be single to double-digit KB in size; if we ever reach the point where this is prohibitive to store on GitHub itself, then we will investigate other upload strategies and purge the folder from the repository history.


Generating Figures from Results
--------------------------------

Once benchmark results have been collected (either from your own runs or from the central results repository), you can generate
figures to visualize the performance data.

To generate all figures with default settings:

.. code-block::

    nwb_benchmarks generate_figures

This will:

1. Automatically clone the `nwb-benchmarks-results <https://github.com/NeurodataWithoutBorders/nwb-benchmarks-results>`_ repository to the default path ``~/.cache/nwb-benchmarks/nwb-benchmarks-results``, or update the cached clone there to the latest results (pass ``--no-update`` to use it as it is)
2. Process the benchmark results into a parquet file
3. Generate all visualization figures in a ``./figures/`` directory in your current working directory


You can specify additional options such as a custom benchmarks results directory or output directory as follows:


.. code-block::

    nwb_benchmarks generate_figures --output-dir /path/to/output --results-dir /path/to/results

Note that older results are excluded by default to focus on performance data after some updates to the benchmarks test suite.
You can override this behavior using the following flag with a custom date: ``--exclude-older YYYY-MM-DD``.

Summary Tables
~~~~~~~~~~~~~~

To also write the numbers behind the figures as CSV tables, pass a directory for them:

.. code-block::

    nwb_benchmarks generate_figures --summary-tables-dir /path/to/tables

The tables for all configured environments together are written to its ``environments_all`` subdirectory. Three of
them summarize the effect of a cache and of preloading: ``cache_effect_summary.csv``,
``cache_effect_method_summary.csv`` and ``preload_effect_summary.csv``. Read their columns as follows:

* Each row pools several *paired conditions*. A paired condition is one pair of medians, for example the median
  runtime with a cache and the median runtime without one, for one software environment, one modality and one slice
  number. ``cache_effect_paired_conditions.csv`` and ``preload_effect_paired_conditions.csv`` list them, one per row.
* A slice number ranks the slices of one modality by size, 1 being the smallest, so the same number is a different
  size in another modality. The ``scaling_value`` column of the paired-conditions tables holds the size, as the
  number of entries read along the first axis.
* ``paired_conditions_n`` is the number of paired conditions pooled in the row: one for each software environment
  and slice number, and also for each modality in ``cache_effect_method_summary.csv``. It is not a number of
  independent samples. The columns ``environment_dates`` and ``slice_numbers``, and ``modalities`` in
  ``cache_effect_method_summary.csv``, list what was pooled. ``slice_numbers`` is empty for file reads, which have
  no slices.
* Columns ending in ``_median`` are medians over the pooled paired conditions. For each ratio, the columns ending in
  ``_min`` and ``_max`` give the smallest and the largest ratio among them. The effect of a cache or of preloading on
  slicing depends on the slice size, so look at that range before quoting the median, and use the paired-conditions
  tables for the value of each slice.
* A paired condition whose ratio is undefined, because its denominator is zero or one of its two values is missing,
  is left out of that ratio's median, minimum and maximum. For a network metric they can therefore cover fewer
  pairs and slices than ``paired_conditions_n`` and ``slice_numbers`` list.
