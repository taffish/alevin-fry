# alevin-fry

alevin-fry turns RAD mappings into count matrices for single-cell and single-nucleus RNA sequencing.

alevin-fry is developed by the [alevin-fry project](https://github.com/COMBINE-lab/alevin-fry). [TAFFISH](https://taffish.com) maintains this package and its container images.

> If you find TAFFISH useful in your research, please [cite our paper](https://doi.org/10.1093/bioinformatics/btag825).

**TAFFISH Tool** · `alevin-fry` · `0.21.1-r1`

📖 **Usage guide** — See how to install and use this version on [TAFFISH Hub](https://taffish.github.io/en/apps/alevin-fry/0.21.1-r1/).\
📦 **Container images** — Available on [Docker Hub](https://hub.docker.com/r/taffish/alevin-fry) and [GHCR](https://github.com/taffish/alevin-fry/pkgs/container/alevin-fry).

**[Installation](#installation) · [Data and Databases](#data-and-databases) · [Quick Start](#quick-start) · [Usage](#usage) · [Inputs and Outputs](#inputs-and-outputs) · [Technical Details](#technical-details) · [Citation](#license-and-citation)**

## What's Included

Place the program name after `taf-alevin-fry-v0.21.1-r1`. Keep `alevin-fry` before its subcommands.

- **RAD processing.** `alevin-fry` 0.21.1 produces single-cell and single-nucleus RNA count matrices, calls cells from unfiltered counts and writes sorted, deduplicated BED fragments for scATAC-seq.
- **Quality control.** `qcatch` (QCatch 0.2.14) reads a complete alevin-fry quantification directory or a compatible H5AD file and requires a local gene ID-to-name TSV. The HTML report loads online assets. `qcatch-offline` embeds bundled browser assets in a new standalone copy.
- **Local resources.** `alevin-fry-allowlist` imports and verifies barcode lists. `qcatch-gene-map` does the same for gene maps. Both require authorized local files. The image includes no FASTQ mapper, reference index, vendor barcode lists or reference gene maps.

The amd64 image requires x86-64-v3 with AVX2. Use native arm64 on Arm.

Keep originals read-only and use fresh output paths. `convert` deletes its target before reading the input. With bootstrapping enabled, `quant` can delete both summary matrices when all means are zero. Check labels, counts and newly written files even after a successful exit.

## Installation

New to TAFFISH? [Install TAFFISH](https://github.com/taffish/taffish-docs/blob/main/en/quick-start.en.md#install-taffish) and prepare a supported container backend first.

Container platforms: `linux/amd64`, `linux/arm64`.

```sh
taf update
taf install alevin-fry 0.21.1-r1
```

## Data and Databases

<details>
<summary>Resources, Databases, And Platform</summary>

The package targets `linux/amd64` and `linux/arm64`. The official
x86_64 release asset is compiled by upstream for `x86-64-v3` with AVX2, so the
amd64 image requires an AVX2-capable CPU and can fail under emulators that do
not expose AVX2. Arm hosts should use the native arm64 image. Alevin-fry is
CPU-only; `--threads` controls parallel work. RNA permit generation, collation and quantification generally use at least
two threads. The new cell caller accepts one.
`generate-permit-list --memory-limit` bounds deferred sample-frequency
buffers (default 512 MiB), while `collate --memory-limit` bounds collation
buffers (default 2 GiB). Both budgets have a 256 MiB floor when used.
The deferred frequency path can warn about a smaller request. Collation
can apply the floor silently. Inspect the recorded budget in `collate.json`.
In permit-list generation, `-m` (`--min-reads`) applies only to `-u`
(`--unfiltered-pl`). Use a positive integer (default 10). Zero can exit 1
without a diagnostic. Check the status before using any files.
The permit generator's `--tmp-dir` selects the Snappy-compressed spill directory. Compressed
collation trades CPU for disk space.

No model or reference bundle is embedded. Resource handling is classified by
the smallest independently reusable item, not by the presence of a downloader:

| Resource | Classification and handling |
| --- | --- |
| Sample RAD, filtered `--valid-bc` list, custom sample names/barcodes | Project-produced inputs; supply explicit paths and preserve their study provenance. |
| Transcript-to-gene map and mapper reference | Analysis-paired inputs; prepare together, do not silently substitute a global reference. |
| Technology-wide `--unfiltered-pl` allowlist, including 10x v2/v3 | Reusable resource; identify the technology, exact source release/member and data SHA256 separately from the app version. |
| Custom/vendor probe or sample-barcode panel | Assess the selected panel's own source and terms; an experiment-generated file is not equivalent to a standardized vendor panel. |

Normal processing is offline. The core accepts explicit files without
downloading missing resources. The optional preparation tool below handles
one user-selected, uniform-length, uncompressed A/C/G/T/N barcode list at a
time; it does not manage whole chemistry families, probe tables or reference
indexes, and never guesses chemistry or rewrites upstream arguments.

#### Acquisition And Resource License

The alevin-fry BSD license does not license vendor barcode resources. The
official Cell Ranger [license at the audited source snapshot](https://github.com/10XGenomics/cellranger/blob/669395e208db7ce03354091e271d893074294d28/LICENSE)
limits use to the stated internal/10x-product conditions, requires notices and
disallows redistribution/sublicensing. This is not an assertion that all
automated downloads are prohibited. TAFFISH cannot establish a recipient's
product entitlement or expand a site's authorized-user scope, so it neither
bundles these vendor lists nor downloads them on the user's behalf.

Obtain an authorized copy through the [official Cell Ranger distribution](https://www.10xgenomics.com/support/software/cell-ranger/downloads)
or your site's licensed installation, select the technology-specific member,
and retain its applicable notice and exact source release/path. Do not infer
a resource license from a third-party mirror or from this app's Apache/BSD
licenses. If the member has separate terms, those terms must be reviewed too.
Record the selected file's approved SHA256; it is not the Cell Ranger release
number or the alevin-fry version. Decompress an authorized `.gz` copy with
`gzip -dc source.txt.gz > allowlist.txt` before import and record the hash of
the resulting plain text. No production vendor resource is included in smoke.

#### Prepare Once, Reuse Read-Only

The helper only imports a local file after explicit `--rights-reviewed`:
this records the operator's review, not a grant or proof of legal permission.
It checks SHA256/format/space, copies the notice, records ID/source/size/scope,
uses a per-ID lock and same-filesystem staging, verifies its inventory, and
atomically exposes the completed member. Repeating the same complete import
is a no-op; changed, corrupt, incomplete or symlinked members fail closed.
There is no `--force`: use a new immutable ID and retain the old receipt.
Remote retry/resume/cache/parallel-download options are N/A to this offline
import path, not to the reusable-resource classification.

Keep the resource root under administrator control throughout the import.
For prepare, use a local Linux filesystem or host bind that supports Linux
inotify and /proc/self/fd in the container. Both helpers watch the root
before creating the lock and staging directories. Each name must have one
directory creation event and no rename before its open handle is accepted.
The helpers check those handles before promotion and cleanup. If an event is
missing, the watch is lost or ownership is uncertain, preparation fails and
unconfirmed entries are left for inspection. Keep the root and its contents
stable, including on the host. Changes outside the container's Linux kernel
may arrive late or go unreported. This check cannot monitor remote writers.

Schedule one import at a time for each ID. If a second process completes an
import after the first starts watching but before it creates its lock, the
first process can see two lock creations. It then stops and may leave an
empty lock even when the installed copy is complete. After a forced kill,
or if a lock remains or a path has changed, ask the administrator to check
for active writers, inspect the lock and staging area, and verify the
installed ID before retrying.
Never remove a lock on the assumption that it is stale. Neither helper
breaks another writer's lock or clears old stages. Once the directory is
safe to use, retry the same arguments. A complete import will be verified
and skipped.

Recommended roots (resource ID is a technology/source revision, not 0.21.1):

- Personal: `~/.local/share/taffish/resources/alevin-fry/<ID>/`
- Site: `/usr/local/share/taffish/resources/alevin-fry/<ID>/`
- Alternative site: `/opt/taffish/resources/alevin-fry/<ID>/`

Create a private parent directory before import. For site use, an administrator
creates the parent owned by the administrator and an existing authorized-user
group, with directory mode `0750`; only that administrator prepares members.
Run the helper with `--group-readable` for site imports: member directories
become `0750`, files `0640`, with the parent directory's group. Personal imports
use `0700`/`0600`. Vendor data is never made world-readable by the helper.
Only users covered by the applicable terms may belong to the sharing group.
If that scope is unavailable, use a private copy; do not expose a general
all-users site directory. An authorized root/admin prepares once; ordinary
authorized users reuse the shared read-only resource without root or another download.

On VM bind mounts, group IDs visible in the container can differ from
those on the host. Check the actual owner, group and access on both sides
before sharing. Use a private copy if the mapping is uncertain.

Place `allowlist.txt` and its `LICENSE` in the current directory. Replace
`APPROVED_DATA_SHA256` and `SOURCE_RELEASE_AND_MEMBER` below with reviewed
values. Create the host parent first; bind paths must be absolute and free
of backend mount separators. For a personal root:

```sh
allowlist_root="$HOME/.local/share/taffish/resources/alevin-fry"
install -d -m 0700 "$allowlist_root"
export TAFFISH_CONTAINER_BACKEND=docker
export TAFFISH_DOCKER_RUN_ARGS="--user $(id -u):$(id -g) -v $allowlist_root:/resource-install"
taf-alevin-fry alevin-fry-allowlist prepare \
  --resource-root /resource-install --id technology-source-v1 \
  --file allowlist.txt --sha256 APPROVED_DATA_SHA256 --license-file LICENSE \
  --source urn:local:SOURCE_RELEASE_AND_MEMBER --rights-reviewed --dry-run
```

Remove `--dry-run` to prepare. For site imports the administrator substitutes
the site parent and adds `--group-readable`. The same helper arguments work
with these backend-specific setup choices:

```sh
export TAFFISH_CONTAINER_BACKEND=podman
export TAFFISH_PODMAN_RUN_ARGS="--userns keep-id --user $(id -u):$(id -g) -v $allowlist_root:/resource-install"
# Or on native Linux:
export TAFFISH_CONTAINER_BACKEND=apptainer
export TAFFISH_APPTAINER_RUN_ARGS="--bind $allowlist_root:/resource-install"
```

The writable `/resource-install` is used only with an actual explicit host
bind. The helper does not create or change image-root permissions. A member
contains `allowlist.txt`, `LICENSE`, `resource.tsv`, `SHA256SUMS` and `READY`.
Required extra space is one staged copy of data plus notice and at least
1 MiB reserve; exact byte/record counts are shown by `--dry-run` because no
production member is selected or downloaded by this app.

End the setup shell or unset the writable run arguments. For analysis, bind
the authorized prepared parent read-only and verify the selected member before use:

```sh
TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS="-v /host/alevin-fry:/resources:ro" \
  taf-alevin-fry alevin-fry-allowlist verify --resource-root /resources --id technology-source-v1
TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS="-v /host/alevin-fry:/resources:ro" \
  taf-alevin-fry alevin-fry-allowlist verify --resource-root /resources --id technology-source-v1
TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_APPTAINER_RUN_ARGS="--bind /host/alevin-fry:/resources:ro" \
  taf-alevin-fry alevin-fry-allowlist verify --resource-root /resources --id technology-source-v1
```

Use a real personal/site parent for `/host/alevin-fry`, restricted to the
operator's authorized resource scope. Keep the same read-only backend bind
and pass `--unfiltered-pl /resources/technology-source-v1/allowlist.txt` to
`alevin-fry generate-permit-list`. Optional `verify --sha256 HEX` also checks
against an independently recorded data digest; inventory verification alone
does not authenticate the supplier. The wrapper does not automatically
discover/mount vendor resources: explicit authorized-directory selection is
the deliberate access boundary. Override by changing the bind/path; disable
by removing it. Missing resources fail without a network fallback. Resolve
host symlinks to a backend-visible physical directory before binding.
External permissions such as Linux supplemental groups must be represented
by the engine's ordinary-user policy; being container root is not a grant
of permission to read or redistribute data.

| Capability | Docker | Podman | Apptainer | Boundary |
| --- | --- | --- | --- | --- |
| Ordinary working-directory I/O | `TAFFISH_CONTAINER_BACKEND=docker taf-alevin-fry ...` | `TAFFISH_CONTAINER_BACKEND=podman taf-alevin-fry ...` | `TAFFISH_CONTAINER_BACKEND=apptainer taf-alevin-fry ...` | The wrapper exposes the current working directory. |
| External read-only input | `TAFFISH_DOCKER_RUN_ARGS="-v /host/data:/data:ro"` | `TAFFISH_PODMAN_RUN_ARGS="-v /host/data:/data:ro"` | `TAFFISH_APPTAINER_RUN_ARGS="--bind /host/data:/data:ro"` | Site/run policy; change both paths to real absolute paths. |

The Rust executable has no GUI, GPU, plugin or service entry point.
[alevinQC](https://github.com/csoneson/alevinQC) remains a separate R/Shiny
application, primarily for Salmon alevin. The maintainer explicitly selected
the independent [QCatch 0.2.14](https://github.com/COMBINE-lab/QCatch/releases/tag/v0.2.14)
companion for this image instead. Simpleaf remains a separate workflow app.

#### QCatch Native And Offline Reports

```sh
taf-alevin-fry qcatch --input sample.h5ad --output qc-results \
  --gene_id2name_file genes.tsv --chemistry 10X_3p_v3 --export_summary_table
taf-alevin-fry qcatch-offline --input qc-results/QCatch_report.html \
  --output qc-results/QCatch_offline.html
```

Use your actual chemistry or `--n_partitions`. The wrapper never selects one.
For a complete quantification directory, replace `sample.h5ad` with its path.
Check the log even after exit zero. On a synthetic H5AD the chemistry
example produced HTML, CSV and H5AD alongside a Step2 empty-drop warning.
Those files alone do not establish that all selection steps succeeded.
For an explicitly supplied cell set, use the upstream `--valid_cell_list`.
`--skip_umap_tsne` omits embeddings for faster QC; `--remove_doublets` and
`--visualize_doublets` are upstream options. Keep full original AF output
including `featureDump.txt`, matrix/labels and metadata, or a compatible H5AD.
Failed analysis may leave partial results. If QCatch finds no valid barcodes
(for example, with all-zero counts), it can log `No valid barcodes found`
and exit zero without writing a new `QCatch_report.html` or annotated
`quants.h5ad`. It also skips `filtered_quants.h5ad` and `summary_table.csv`
even when requested with `--save_filtered_h5ad` and `--export_summary_table`.
All four old files can remain unchanged. Use a fresh output directory and
check the log and each requested file before interpreting results or using
`qcatch-offline`.

Automatic cell calling also needs an appropriate population of background
barcodes. The upstream 0.2.14 caller rejects a tiny, nearly uniform high-count
fixture with `Invalid selection of 0-count barcodes!`; this is an upstream
limitation. Use `--valid_cell_list` only
when you have independently selected that set. A compatible original H5AD is
accepted; do not assume QCatch's already-annotated output H5AD is a clean input
for another run with the same gene-map columns. Preserve the original input.

TAFFISH requires an explicit local two-column headerless gene-ID/name TSV and
a separate `--output`, even if an H5AD already contains symbols. Use UTF-8,
unique IDs and LF endings. Registry downloads are disabled. The entry checks
the effective options, including abbreviations and repeated arguments. It
rejects in-place writes, including through `alevin/` or `af_quant/alevin/`,
and checks possible writes to `quants.h5ad`, `QCatch_report.html`, optional
`filtered_quants.h5ad` and `summary_table.csv` against the inputs, gene map
and cell list. Linked or nonregular output members are refused. Other
existing regular outputs can be replaced. Choose a fresh, separate directory,
mount inputs read-only and keep paths stable throughout the run. The
preflight check does not lock files against concurrent changes. Per-invocation writable caches are private and removed on exit;
read-only OCI/SIF runs do not write installed Python packages. `qcatch --help`
prints this packaging policy before the upstream option text.

The original `QCatch_report.html` uses online Plotly/Bootstrap/D3/highlight
assets. `qcatch-offline` preserves that file and every embedded plot payload,
inlines a fixed browser dependency set, and writes a **new** standalone HTML.
It fails on unknown required assets, bad bundled checksums, or any existing
output (including a dangling symlink). Plotly comes from the installed 6.0.0
wheel, matching the generator, rather than the template's redundant older
2.20.0 loader. The template also references an absent `css/index.css`, which
is shipped by neither the 0.2.14 wheel/sdist nor the generated output; this
known dangling link is explicitly omitted and reported, not replaced by an
invented stylesheet. Other unknown dependencies still fail. The source HTML SHA256 is embedded as provenance. External
documentation links still need internet; no server, port, SSH tunnel or GPU is
needed to open the resulting report in a browser. The offline copy visibly
labels its presentation-only adaptation: fixed-size native plots scroll inside
their containers, and the sidebar/columns stack on narrow screens. Plot scales,
payloads and analysis results are unchanged; the original report is not rewritten.

All three backends use the same installed commands. Working-directory inputs
need no extra bind; for an external read-only project/reference directory use
the Docker/Podman/Apptainer bind table above. For spaces retain literal inner
quotes, e.g. `--input "'native quant'" --output "'QC results'"`.

#### QCatch Mapping Resources

A project-generated gene map is an explicit analysis input, not a database.
A reusable reference map may be prepared once and shared with authorized users.
The official QCatch-resources catalog currently lists CellRanger-derived
members at external Box URLs without payload hashes, sizes or member license
fields. Its repository BSD notice is not treated as a grant for those external
datasets. No such payload is bundled or automatically downloaded. Obtain an
authorized fixed copy and its applicable notice from your reference provider;
record the independently approved SHA256 and source revision.

For reusable mappings, use the same private/site setup and read-only bind
pattern as allowlists, but choose a separate parent such as
`~/.local/share/taffish/resources/alevin-fry/gene-maps` or the corresponding
`/usr/local/share` / `/opt/taffish` authorized site directory:

```sh
taf-alevin-fry qcatch-gene-map prepare --resource-root /resource-install \
  --id reference-revision --file genes.tsv --sha256 APPROVED_DATA_SHA256 \
  --license-file LICENSE --source urn:local:REFERENCE_REVISION --rights-reviewed --dry-run
taf-alevin-fry qcatch-gene-map verify --resource-root /resources --id reference-revision
```

Remove `--dry-run` for import; add `--group-readable` only for an authorized
site group. The same immutable inventory, complete validation, staged atomic
promotion, space check, fail-closed and recovery rules apply as for allowlists.
The prepared data file is `reference-revision/gene-map.tsv`; pass that exact
read-only path to `--gene_id2name_file`. No auto-discovery/auto-selection is
performed across references. Override/disable by changing/removing the explicit
bind. Input licenses may forbid broader sharing; preparation does not grant it.

#### QCatch Source And Licenses

QCatch tag `v0.2.14` resolves to `d6ce3eb9bf3b74b20dadc2b6a204d1d0c894f4c1`.
The unmodified PyPI wheel SHA256 is
`f09abd730edae019c62b6d5193c519ea30740d17e0065dd5d1ff0a9e0b943785`;
the complete source archive SHA256 is
`0dbb13452436bbcc69903da95206eebbfa272a516e0f83e002c96c519d031e38`.
It is preserved under `/opt/alevin-fry/share/sources/`. Its root BSD-3-Clause
notice explicitly assigns `find_retained_cells/` to Affero GPL v2, with MIT
attributions. That transitional license permits distribution under GNU AGPLv3;
the original notices, transition text and AGPLv3 text are retained under
`share/licenses/qcatch`; installed Python sources remain in `/opt/qcatch`, and the
full source archive remains under `share/sources`. This app's Apache license does
not relicense those components.
Frontend asset manifests and MIT/BSD notices remain under
`share/qcatch-assets`; Python wheel notices remain in their distributions.
See `share/doc/qcatch/packages.txt` and `requirements.lock` for the actual
runtime closure. The official sdist's old uv.lock was used only as dependency
constraints; the two wheel locks pin QCatch 0.2.14 and the resolved closure.

</details>

## Quick Start

Start with an RNA mapper output directory `af-map/` containing `map.rad` and use a fresh `af-permit/` path.

```sh
taf-alevin-fry-v0.21.1-r1 alevin-fry generate-permit-list -i af-map -d fw -o af-permit -k -t 8
```

Check `af-permit/generate_permit_list.json` for the correction policy and diagnostic counts.

## Usage

### Command Mode

The names `quant`, `collate`, `infer` and the other operations are alevin-fry
subcommands, not separate executables. Use the explicit packaged command form:

```sh
taf-alevin-fry alevin-fry quant ...
taf-alevin-fry alevin-fry atac sort ...
```

Without the second `alevin-fry`, TAFFISH automatic command mode may interpret
the subcommand as another executable. Wrapper and upstream help are distinct:

```sh
taf-alevin-fry --help
taf-alevin-fry --version
taf-alevin-fry -- --help
taf-alevin-fry alevin-fry --version
taf-alevin-fry alevin-fry quant --help
```

Command mode re-parses a shell command. Retain literal inner quotes around
paths with spaces, for example
`taf-alevin-fry alevin-fry view -r "'mapped reads/map.rad'" -H`.
For shell fragments with expansions, run a reviewed script file to avoid
expanding expressions on the host.
The current wrapper's read-only bind and spaced input/output paths are tested
with this syntax. Docker defaults may run as container root; choose an
ordinary-user policy when required: Docker `--user UID:GID`, Podman
`--userns keep-id --user UID:GID` in the corresponding `TAFFISH_*_RUN_ARGS`.
Apptainer runs under the calling user's site permissions.

### Before upgrading

Regenerate permit lists created with 0.20.x or earlier. RNA `collate`, ATAC
`collate` and ATAC `sort` check the generating major and minor version.
Start with fresh writable directories. A failed rerun can leave stale success
metadata. Keep mapping inputs and original matrices read-only.

**Protect the input to `call-cells`.** Using `--write-filtered-mtx` with the same
input and output directory, or a link that resolves both `alevin/` directories
to the same place, can overwrite the original matrix and row labels and still
exit zero. The unmodified binary truncates the output while reading the input.
Use separate, new physical destinations, reject links to the originals and
keep a read-only backup. Do not reuse an output directory. A late failure
can leave new calls beside old files. Check the exit status, JSON and all
matrix and label files before consuming the results.

<details>
<summary>RNA Workflow</summary>

A typical RNA path starts from a mapper-produced directory containing
`map.rad`:

```sh
taf-alevin-fry alevin-fry generate-permit-list \
  -i af-map -d fw -o af-permit -k -t 8

taf-alevin-fry alevin-fry collate \
  -i af-permit -r af-map -t 8 --compress

taf-alevin-fry alevin-fry quant \
  -i af-permit -m transcript-to-gene.tsv -o af-quant \
  -r cr-like-em -t 8 --use-mtx
```

`collate` has no output-directory option; it writes its collated RAD and
`collate.json` into the permit-list directory. Use `--memory-limit 2GiB` (or
another explicit byte size) to bound its buffer budget; `--max-records` is a
hidden compatibility option rather than the recommended resource control.

**Check the files visible to the container.** In a macOS Podman test,
we moved `correction_plan.bin` out of the permit directory on the host
and immediately ran `collate`. The container could still read the original
file under its old name, and the command exited zero without a fallback
warning. In a fresh directory without that file, `collate` reported loading
`permit_map.bin`. Both the native command and the wrapper showed this
behavior. After host changes, stage complete inputs in a fresh directory
and verify names and checksums inside the container before running.
Keep the generated plan with its matching files for normal use.

Since 0.18.3, `--compress` (or `--compress lz4`) produces per-chunk LZ4
compression inside `map.collated.rad`; omitting it produces uncompressed RAD.
Both forms can have an adjacent `map.collated.rad.chunkidx`. Keep the RAD
and its matching index together. For full input, `quant` and `quant-probe`
can use this index for parallel reading. They can use a single reader if
the index is missing, ends early while reading offsets, or has a detectable
mismatch such as an end offset that differs from the RAD file size.
Other damage can cause an abnormal exit and leave partial files.

If you doubt the index, regenerate the pair by running `collate` in a
fresh permit directory. With a verified RAD you can also bypass the index
by setting `AF_RAD_READERS=1` inside the container. Use a fresh output
directory, check the exit status and `quant.json`, and verify matrix
dimensions and counts by row and column label. Discard incomplete results.
The following command selects one reader on any backend.

```sh
taf-alevin-fry env AF_RAD_READERS=1 alevin-fry quant \
  -i af-permit -m transcript-to-gene.tsv -o af-quant-serial \
  -r cr-like-em -t 8 --use-mtx
```

Older whole-file Snappy `map.collated.rad.sz` remains readable, but is not
seekable by the new parallel reader. Use a fresh permit directory rather
than mixing new `.rad` output and a stale `.rad.sz`: the legacy file takes
precedence when both exist. `--compress zstd` requires upstream's optional
`zstd` build feature, which the official binaries packaged here do not enable;
use LZ4 or uncompressed output. This app does not alter upstream build features.

**Check each row of an equivalence-class export.** In 0.21.1, both `quant`
and `quant-probe` can count cells on the small-cell fast path yet omit their
contributions from `--dump-eqclasses`. By default this can affect eligible
cells below 100 records. A gene-level `quant` followed by `infer` can return
zero twice while some or all rows of the inferred matrix are zero. In a
four-row test, all four rows went from 24 counts to zero. Checking only
file size or total nonzero entries can miss a partial loss.

For complete gene-level export, run `quant` again in a new directory with
`--small-thresh 0` at export time. Keep both label files beside the data.
Check every barcode against the corresponding counts before and after
inference. The example uses unadjusted counts. Saturation correction can
change the gene matrix after counting, so inference from the original classes
cannot reproduce that adjustment. Probe IDs from `quant-probe` can be
incompatible with gene-level `infer`. Keep probe exports separate.

```sh
taf-alevin-fry alevin-fry quant -i af-permit -m transcript-to-gene.tsv \
  -o af-export -r cr-like-em -t 2 --dump-eqclasses --small-thresh 0
taf-alevin-fry alevin-fry infer \
  -c af-export/alevin/geqc_counts.mtx \
  -e af-export/alevin/gene_eqclass.txt.gz \
  -o af-infer -t 2 --use-mtx
```

The current version accepts the `real` Matrix Market file written by `quant` and
also retains compatibility with older or third-party `integer` matrices. Keep
the row and column label files beside `geqc_counts.mtx`.

The transcript-to-gene map uses two columns for ordinary gene quantification:

```text
transcript_id<TAB>gene_id
```

Check the map before running `quant`. A three-column spliced/unspliced map
selects USA mode and requires a compatible splici reference. USA mode rejects
`--resolution trivial` even without class export. It also rejects bootstraps
and `--umi-edit-dist 1` with `cr-like` or `cr-like-em`. Use a compatible
resolution such as `cr-like-em` with its default edit distance of zero.
Choose the orientation, permit-list strategy and resolution for your study.

Since 0.17.1, eligible cells with fewer than 100 records use a fast Cell Ranger-like
winner-take-all path by default, independent of the requested `--resolution`.
The selected cell count and indices are recorded in `quant.json`. Pass
`--small-thresh 0` when every cell must use the requested resolution strategy.
In USA mode the prefer-ambiguity splicing model always uses the general path.

#### Barcode and UMI correction

`generate-permit-list --cell-bc-correction molecule-lbf` uses evidence from
shared target and UMI pairs. This is an optional RNA policy for a single
barcode field with one of `-k`, `-e N` or `-f N`. It rejects an explicit
`-b` list, an unfiltered `-u` list or multiplexed input. The default remains
`unique`. With `molecule-lbf`, `--cell-bc-neighborhood` defaults to
`hamming-1`. You can explicitly select `hamming-1` or
`substitution-or-shift-1` (alias `edit-1`). Check the top-level
`resolved_cell_bc_neighborhood` and `lbf_deconvolution` in
`generate_permit_list.json` and retain the correction plan for collation.

Both `quant` and `quant-probe` accept `--umi-saturation-correction`. It defaults
to `off`. Mode `auto` considers UMI lengths up to eight bases and also
checks collision pressure for longer UMIs. Mode `on` requests calibration even
at lower pressure. With no UMI length in either the role or the file's
`ulen` tag, `on` fails and `auto` can skip the correction. Read
`umi_saturation_correction` in `quant.json` for the actual status, model,
number of entries adjusted and any clipping. A null value indicates no
calibration summary. Even with a known length, `auto` can report an inactive
model and zero adjusted entries when collision pressure is low.

With `quant-probe --probe-mtx`, active saturation correction adjusts the gene
matrix **after** summation. Probe values remain unadjusted and can sum to less
than the gene count. Use `off` for direct reconciliation. The Parquet output
records resolved molecules before count correction. Align independent runs
by the supplied barcode and feature labels because parallel row order can vary.

#### Call cells from unfiltered counts in 0.21.1

The RNA example above uses `-k` and already filters barcodes. Skip this step
for that example. For cell calling, start a separate run with an authorized
unfiltered list (`generate-permit-list -u FILE`) in place of `-k`. Collate that
permit list, then run `quant` into a new directory such as `unfiltered-quant`.
Keep the matching `generate_permit_list.json` from that permit directory with
the counts. A separate `quant` destination may lack the file. Check the source
and version before copying metadata. Keep the input read-only and choose a new,
physically separate destination.

```sh
taf-alevin-fry alevin-fry call-cells -i unfiltered-quant -o af-calls -t 2 --write-filtered-mtx
```

The default `--method joint` combines a depth check and a compositional
test. The default changed in 0.21.0. Choose
`--method zipf-bhatt` for the earlier algorithm or `--method emptydrops` for
the alternative caller. The command accepts exactly these lowercase names.
There is no random seed option. Compare results by barcode and feature
labels, even for runs of the same method.

**Check the counts before calling.** Prefer counts from
`quant --umi-saturation-correction off`. In 0.21.1, `call-cells` warns in
the log and `call_cells.json` when `quant.json` records active correction
and a positive integer `n_entries_adjusted`. It can still finish successfully.
The absence of a warning does not verify the input. Check the original
settings and counts, especially if metadata is missing or damaged.

**Check which settings took effect.** All three methods record the requested
flags in `call_cells.json`. With `joint` and `zipf-bhatt`, `--no-prune` and
`--no-rescue` disable separate stages. The default settings are `--fdr 0.01`,
`--min-rescue-umis 20` and `--min-rescue-h2 0.15`. Their use varies by
method. For example, `emptydrops` has no above-knee pruning stage and
does not use the H2 cutoff. Check the summary and per-row status even on
exit zero.

- **Filtered counts.** When present, the input's `generate_permit_list.json`
  can identify knee, expected, forced or explicit lists as filtered. The
  program reads `gpl_options.fmeth` first and falls back to `permit-list-type`.
  Missing, malformed or contradictory metadata can let filtered counts
  through. A separate statistical check can reject some inputs without
  a clear depth break. Neither check certifies unfiltered input. Verify the
  original generation options. Prefer a new unfiltered run or skip this
  step. Review the input before using `--force` to override a refusal.
  Check `input_filter_method`, `forced`, `prefiltered_input_detected` and
  `warnings`. An override cannot restore discarded rows.
- **Sample groups.** By default, the caller reads the `sample_name` column
  in `featureDump.txt` in row order. It can silently pool counts if the file,
  column or expected number of entries is missing. A reordered file with
  the right row count can assign counts to the wrong group. Check every row
  against its sample and barcode. Verify `summary.n_samples_called`, since
  `per_sample` reports the requested mode. Use `--no-per-sample` to pool
  deliberately.
- **USA diagnostics.** USA mode adds `SplicedUMIs`, `UnsplicedUMIs` and
  `NuclearFraction` to the TSV even without `--use-nuclear-fraction`.
  The TSV reports U / (S + U), or zero for a zero denominator. The optional
  check in `joint` uses smoothed fractions when its input and stage
  requirements are met. Use this flag only with valid USA counts and
  `joint`. It can be accepted without effect for ordinary counts and other
  methods. Across multiple groups even `summary.nuclear_fraction_used` can
  be true for a method that never uses the flag. Check method, USA metadata,
  group count and per-row diagnostics. If actual use matters, examine each
  group separately. Do not infer activation from exit status or the flag.

The result includes per-barcode diagnostics in `cell_calls.tsv`, selected barcodes in
`called_barcodes.txt` (possibly empty) and settings and counts in
`call_cells.json`. With `--write-filtered-mtx`, `af-calls/alevin/` also contains
`quants_mat.mtx`, `quants_mat_rows.txt` and `quants_mat_cols.txt`. USA
quantifications collapse the three feature blocks for calls while preserving
all original columns in the filtered matrix. This step runs independently of QCatch.

**Check the input first.** In this upstream version, a truncated MTX, too few
row labels or out-of-range coordinates can silently drop counts even with exit
zero. Missing or malformed `quant.json` can silently disable USA handling.
Require a valid `usa_mode` value, three matching column blocks in USA mode,
exact agreement between dimensions and label counts, the declared number of
entries, positive in-range coordinates and finite positive stored counts.
In 0.21.1, `call-cells` skips nonfinite and nonpositive entries in the
totals. Yet `--write-filtered-mtx` can copy NaN, infinity or negative counts
in selected rows into the new matrix and exit zero. Check both matrices
and reject damaged files before reuse.
Compare called rows against the TSV, original matrix and final JSON. The caller
rejects some dimension errors but does not perform all these checks.

#### Producing RAD Input

Current upstream tutorials recommend `piscem`, usually orchestrated through
`simpleaf`, to create compatible RAD input. Legacy Salmon alevin RAD can also
be consumed when its format is compatible. Neither mapper is bundled here,
because indexing, chemistry geometry, mapping and reference construction are
independent scientific stages.

Use `convert` with queryname-grouped SAM/BAM containing cell-barcode `CR`
and UMI `UR` tags. Use a mapper for FASTQ input. The example keeps only
the highest-scoring alignments per read, including ties. For
`--filter_best`, **every alignment considered must have an integer `AS`
tag**, including secondary alignments. Unmapped and supplementary records
are skipped. If scores are missing, obtain mappings with valid scores.
Omit the option only if you want all eligible alignments.

```sh
taf-alevin-fry alevin-fry convert \
  -b mappings.bam -o af-map/map.rad -t 8 --filter_best
```

**Back up the original and protect it read-only.** `convert` removes and
recreates the target before opening its input. Using the same path can
erase a SAM or BAM file even when the command fails. A missing CR or UR tag
or a directory as the target can cause an abnormal exit. Missing tags can
leave an empty file. Error logs can be incomplete or empty. Choose an
unused, physically separate filename in an existing directory.

With `--filter_best`, even one missing or non-integer `AS` can cause
`NO SCORE` and exit 1 after replacing an existing target with a nonempty
RAD header. `view -H` can then exit zero and print reference names with
no records. Check **the exit status of `convert` itself** and discard
failed output. After success, use `view -r af-map/map.rad -H` and verify
the actual alignments and their expected count, excluding header lines.

</details>

### Multi-Barcode And Multi-Sample Data

The 0.18 series unifies cell and sample barcode correction. Supply sample
barcodes and select the desired policies during permit-list generation:

```sh
taf-alevin-fry alevin-fry generate-permit-list \
  -i af-map -d fw -o af-permit -k -t 8 \
  --sample-bc-list sample-barcodes.txt \
  --sample-names sample-names.tsv \
  --sample-bc-correction frequency \
  --sample-bc-neighborhood hamming-1 \
  --sample-bc-confidence 0.975 \
  --cell-bc-correction frequency \
  --cell-bc-neighborhood hamming-1 \
  --cell-bc-confidence 0.975 \
  --memory-limit 1GiB --tmp-dir af-correction-tmp
```

The `unique` policy accepts only observations with one canonical target.
`frequency` uses frozen exact counts and an exact confidence comparison.
Sample correction also supports `exact`, which is the default. The legacy
`--sample-correction-mode` and `--collation-mode` spellings remain accepted
but are hidden from normal help. `quant --multi-sample-output` is deprecated, hidden and ignored: output is
always one combined matrix. Sample names from `--sample-names` are now applied.
Consult the exact upstream tutorial before choosing assay-specific policies.

#### Check subsets against the full run

**Avoid `--quant-subset` for sample-specific selection in `quant` and
`quant-probe`.** Both commands match cell barcodes. A sample prefix does
not reliably distinguish rows that share a barcode. Even with
`--small-thresh 0`, a run can exit zero with the expected row count and
the wrong sample or barcode. In a two-sample test, a request for one
existing row and one missing row returned the first barcode in both
samples. Requesting just the first row by its full name or bare barcode
failed and left two labels beside an incomplete one-row matrix.

Keep the full results read-only. For multiple samples, make a separate copy
and select by complete `<sample>_<barcode>` labels across all related files.
For a single sample, supply unique bare barcodes, each matching exactly one
row in the full results. A valid one-barcode list returned one row with both
commands. Adding an absent barcode produced a two-row header and just one
label on exit zero. Always check the complete set of labels, sample
assignments, row order against the data, dimensions and coordinates. Align
by label when comparing runs. Discard partial or mismatched results.

For **complete gene equivalence classes** with matching labels,
`infer --quant-subset` treats a full `<sample>_<barcode>` as an exact row
name. A bare barcode selects that barcode across samples. The same shared
barcode test returned one and two rows respectively. Verify each inferred
row against the unadjusted gene counts. Keep probe classes separate.

### scATAC-seq

The supported `atac` command path provides permit-list generation and
coordinate-sorted, deduplicated BED output from compatible scATAC RAD files:

```sh
taf-alevin-fry alevin-fry atac generate-permit-list --help
taf-alevin-fry alevin-fry atac sort --help
```

A compatible scATAC `map.rad`, normally created by the appropriate `piscem`
mapping mode, is required. This image does not bundle piscem or an ATAC index.
Upstream v0.17.0 fixes defects in the older `atac collate` and
`atac deduplicate` implementations, but also hides both commands as
provisional and explicitly identifies `generate-permit-list` followed by
`sort` as the supported pipeline. This app follows that public boundary.

### Other changes and compatibility

Version 0.20.0 updated EM in `quant` and `infer`, reused worker memory in
`infer` and changed large graph processing. Do not infer identical floating
point results or production resource requirements from a previous version.
In 0.21.1, multi-sample `collate` rejects missing
`sample_<name>/permit_freq.bin` unless `sample_info.json` records
`num_cells` as zero for that sample. It also rejects an entirely empty
set or a newer permit file format. Keep all files together and rerun
`generate-permit-list` into a fresh directory if validation fails.
The `molecule-lbf` scoring rule now accounts for collisions per target.
Selections can change. Compare the recorded correction statistics and
regenerate permits before comparing result sets across versions.
Quantification uses a new index for larger UMI groups.

The upstream release credits VERNIER by Alexander Tarashansky, OpenEvidence.
Its MIT notice is included in [THIRD_PARTY_LICENSES](THIRD_PARTY_LICENSES).
The following compatibility details apply when upgrading.

- RAD v2 (piscem 0.24+) and legacy RAD v1 are accepted. Tag roles can identify
  barcode/UMI fields independently of their names.
- Re-run `generate-permit-list` for 0.20.x or earlier results; collation/ATAC sorting
  reject a different major.minor version. Re-run provisional ATAC collate and
  deduplicate together: old whole-file Snappy ATAC collations are not compatible.
- `quant-probe` resolves molecules per probe and sums probes into gene counts.
  Use it only with a probe-set reference, not an ordinary transcriptome.
  `quant` remains the earlier gene-level path; results are intentionally not
  interchangeable. `--probe-mtx` adds the probe matrix; USA maps, gene-parsimony
  variants and bootstrapping are unavailable in this interface.
- `quant --dump-molecules` writes `alevin/molecules.parquet`. The input needs
  the `ulen` file tag, including when barcode/UMI roles are otherwise present.
  It adds compute/memory/output cost; no external Parquet writer is required.
- In both `quant` and `quant-probe`, `--umi-edit-dist 1` with `cr-like` or
  `cr-like-em` enables Hamming-1 correction and disables the tiny-cell
  shortcut. Check the collated RAD file for a file-level `ulen` tag of at
  most 32 bases. A UMI role alone cannot satisfy this check. The default
  of zero skips it. Parsimony uses a separate edit-distance rule. Molecule
  export independently requires the file tag. Saturation correction can
  read the UMI role first. USA or prefer-ambiguity rejects this cr-like
  correction.
- Resolution names accept mixed case; missing-subset inference and worker-error
  hangs are fixed. Invalid RAD/USA combinations fail with useful diagnostics.
- `--sample-names` is applied, while `--multi-sample-output` remains ignored
  and is now hidden. Pre-0.15 multi-sample collations must be regenerated.
- The official build retains no optional zstd feature. libradicl remains at 0.21.0.
  Arrow/Parquet 60.0.0 supplies LZ4-compressed molecule output.

Use a fresh output directory and keep the exit status and JSON provenance.
Upstream performance and biological evaluations are not packaging benchmarks
or scientific validations performed by this app.

Example for an already-collated, appropriate probe-set input:

```sh
taf-alevin-fry alevin-fry quant-probe -i probe-permit -m probes-to-genes.tsv \
  -o probe-counts -r cr-like-em -t 8 --probe-mtx --dump-molecules
```

### TAFFISH help

```sh
taf-alevin-fry-v0.21.1-r1 --help
```

See [this release on TAFFISH Hub](https://taffish.github.io/en/apps/alevin-fry/0.21.1-r1/) for the original help and, where available, structured guides, parameters and command previews.

## Inputs and Outputs

| Item | Meaning |
| --- | --- |
| `map.rad` | Mapper or `convert` output consumed by permit-list generation |
| Barcode list | Optional known/whitelist barcodes, one per line |
| Sample barcode files | Optional multi-barcode whitelist and barcode-to-name TSV |
| Transcript-to-gene map | Two-column ordinary map or upstream-defined three-column USA map |
| `permit_map.bin`, `permit_freq.bin` | Compatibility map and corrected aggregate frequencies |
| `correction_plan.bin` | Versioned internal GPL-to-collate/ATAC correction handoff |
| `generate_permit_list.json` | Resolved correction policy and diagnostic counts |
| `map.collated.rad` | Uncompressed or per-chunk LZ4 collated records; older whole-file `.rad.sz` remains accepted as input |
| `map.collated.rad.chunkidx` | Optional matching chunk-offset index for parallel quantification |
| `quants_mat.mtx` | Cell-by-feature Matrix Market count matrix |
| `quants_mat_rows.txt` | Cell barcode labels |
| `quants_mat_cols.txt` | Gene or feature labels |
| `quant.json`, `collate.json` | Command, version and processing metadata |
| ATAC BED output | Coordinate-sorted, deduplicated fragments from `atac sort` |

Keep the JSON metadata and label files with each matrix. Use a fresh, writable
output directory for every run. Since 0.18.2, quantification streams matrix entries and
finalizes their headers only after successful processing. An interrupted or
failed run may leave partial outputs; it does not write new success metadata,
but a pre-existing `quant.json` is not a valid success signal for a rerun.
Check the process exit code and do not consume incomplete output.

**Protect existing bootstrap files.** With positive `--num-bootstraps N`,
`quant` creates or truncates `alevin/bootstraps_mean.mtx` and
`alevin/bootstraps_var.mtx` under the output directory. If the mean has no
nonzero entries, the program deletes both files and can still exit zero.
This can happen when every cell takes the small-cell shortcut, which skips
bootstrap sampling. Back up old results read-only and use a new output
directory. Use `--small-thresh 0` to disable the shortcut. Even then, check
that both files exist, match the count matrix dimensions and row order,
and contain the expected contributions for each cell. Check for nonzero
means. A zero-variance matrix with a valid header and no entries can be
correct.

USA mode cannot use bootstraps. Full per-replicate MTX export is unavailable.
Without `--summary-stat`, upstream computes replicates and warns that it
exports only summary statistics when available. With `--summary-stat`, it
retains its summary-computation convention.

## Technical Details

Release: [v0.21.1-r1](https://github.com/taffish/alevin-fry/tree/v0.21.1-r1) · [Package manifest](https://github.com/taffish/alevin-fry/blob/v0.21.1-r1/taffish.toml) · Image: `ghcr.io/taffish/alevin-fry:0.21.1-r1`

<details>
<summary>Package overview</summary>

`alevin-fry` packages the official alevin-fry command-line program for
TAFFISH. Alevin-fry processes RAD mappings into barcode permit lists,
collated records and single-cell or single-nucleus count matrices. The same
binary also provides conversion, inspection, equivalence-class inference and
scATAC-seq RAD-processing interfaces. The image additionally includes the
independent upstream QCatch 0.2.14 QC/report application and an offline HTML packer.

</details>

<details>
<summary>Package Identity</summary>

- Name: `alevin-fry`
- Command: `taf-alevin-fry`
- Kind: `tool`
- TAFFISH version: `0.21.1-r1`
- Container image: `ghcr.io/taffish/alevin-fry:0.21.1-r1`
- Upstream release: [`v0.21.1`](https://github.com/COMBINE-lab/alevin-fry/releases/tag/v0.21.1)
- Upstream commit: `1b8b998af9dfcdd5fde561c3083ffe1efea9ba7b`
- Runtime version: `alevin-fry 0.21.1`
- Native platforms: `linux/amd64`, `linux/arm64`
- TAFFISH app license: `Apache-2.0`
- Upstream license: `BSD-3-Clause`

The image uses the official architecture-specific GitHub release binary. The
release archives are pinned by SHA256:

| Platform | Release asset SHA256 |
| --- | --- |
| `linux/amd64` | `0f1405f05d326f5a90ef253f476714608e2799a21316ce29768fb72e3b1bc36e` |
| `linux/arm64` | `f70667d663f6ecdde6ee72721ed365183eb7342e7fa9deb518584e685131234c` |

</details>

<details>
<summary>Installation notes and alternatives</summary>

```sh
taf update
taf install alevin-fry
```

For local validation, use `taf install --from .` in this app directory.

</details>

<details>
<summary>Scope</summary>

This app exposes the upstream `v0.21.1` command surface:

- `generate-permit-list` with knee, expected-cell, forced-cell, explicit and
  unfiltered barcode-list modes
- deterministic `unique` or abundance-weighted `frequency` cell-barcode
  correction across ordinary RNA filtering modes, multi-sample RNA and ATAC
- optional single-sample `molecule-lbf` cell-barcode correction without a list
- optional short-UMI saturation correction and post-quantification `call-cells`
- exact, unique or frequency sample-barcode correction for assays such as 10x
  Flex, with explicit neighbourhood and confidence controls
- a versioned `correction_plan.bin` handoff consumed by collation and ATAC
  sorting, with a compatibility fallback for a missing plan within a compatible version
- bounded, optionally compressed `collate` processing with `--memory-limit`
- per-chunk LZ4 collation, chunk-offset indexes and automatic parallel RAD reading
- `quant` with trivial, Cell Ranger-like, parsimony and EM resolutions
- explicit `--small-thresh` control and JSON provenance for the tiny-cell
  winner-take-all optimization
- standard gene-count and unspliced/spliced/ambiguous (USA) quantification
- bootstrap summary statistics, single-sample barcode subsets and
  equivalence-class dumps, with the output checks below
- one combined matrix for multi-sample RAD input, with `<sample>_<barcode>` rows
- RAD v1 and role-annotated RAD v2 input
- explicit `quant-probe` for probe-set references, optional probe matrix and
  `--dump-molecules` Parquet output
- `infer` directly from the real-valued equivalence-class matrix written by
  `quant --dump-eqclasses`, with integer-matrix backward compatibility
- `convert` from queryname-grouped SAM/BAM with `CR` and `UR` tags to RAD
- `view` for RAD headers and records
- supported `atac generate-permit-list` and `atac sort` processing

This app does not map FASTQ reads, build a transcriptome index, choose a
chemistry or create a splici reference. QCatch is a separate downstream analysis
stage, not an alevin-fry subcommand. Its native cell calling, optional doublet
detection and dimensionality reduction are unchanged; their scientific choices
remain the user's responsibility.

</details>

<details>
<summary>Container Contents</summary>

- `alevin-fry`: the official upstream Rust executable
- upstream README, changelog and BSD-3-Clause license
- release asset URL, checksum, commit and target-architecture provenance
- checksum-pinned Python 3.11 / Debian Bookworm runtime base
- QCatch 0.2.14 with architecture-specific hash-locked wheels; no host Python needed
- `qcatch`: local-input guard plus the unmodified QCatch console program
- `qcatch-offline`: explicit standalone copy of a native QCatch HTML report
- `qcatch-gene-map`: rights-reviewed, checksum-verified local mapping import
- deterministic offline smoke fixtures generated at runtime
- `alevin-fry-allowlist`: offline, checksum-verified preparation of user-acquired
  technology allowlists; no downloader or automatic license acceptance

The final image contains no compiler, Cargo cache, build tree, database,
reference, model or package-manager cache. QCatch's Python sources and complete
source archive are retained for its license obligations. The alevin-fry executable
has no helper process or runtime network dependency.

</details>

<details>
<summary>Testing</summary>

The independent offline smoke suite covers the following cases.

- exact release identity, commit provenance, architecture asset and dynamic
  library completeness
- top-level help plus all public RNA interfaces and the supported ATAC surface
- real SAM-to-RAD conversion and RAD record inspection
- permit-list generation, compressed collation and parsimony quantification
- uncompressed/LZ4 chunk offsets, 1/4-reader count equality, missing/truncated
  index fallback and the official disabled-zstd boundary
- frequency correction of a real one-mismatch barcode, exact correction
  diagnostics and the versioned correction-plan handoff
- Matrix Market labels, JSON metadata and non-empty equivalence-class dumps
- labeled counts through `quant --dump-eqclasses --small-thresh 0` and `infer`
- default and disabled tiny-cell resolution paths, including `quant.json`
  threshold, count and cell-index provenance
- positive `infer` processing from a deterministic integer matrix
- streamed sparse matrix dimensions, coordinate bounds, entry counts and labels
- deterministic one-gene bootstrap mean and zero-variance outputs, both with
  and without `--summary-stat`, and a USA matrix
- an invalid matrix destination causing nonzero exit and no new `quant.json`;
  an additional full-device late-write probe when `/dev/full` is exposed

The smoke confirms that provisional ATAC commands remain hidden from public
help. A full ATAC scientific run is not in the fast suite because it requires
mapper-specific ATAC RAD input; smoke fixtures validate packaging behavior,
not biological accuracy on production data.

When an upstream stage fails, the helper names its log-backed stage, preserves
the original exit status and prints only the final 200 log lines so Index
diagnostics remain useful and bounded.

The offline suite also checks role-only RAD v2 conversion/inspection,
permit generation, collation, probe/gene matrix dimensions, finalized Parquet
output, mixed-case correction and incompatible old permit/USA rejection.

The existing `release020` smoke mode covers LBF selection, collation,
saturation correction, default cell calling, filtered output, a pre-filtered
input refusal and the explicit legacy override. Separate candidate checks
use synthetic data for multi-sample, BAM, ATAC BED and
compressed BED output, matrix validation, resource recovery, upstream
error comparisons and QCatch report generation.

| Native environment | Offline commands and wrapper | Additional checks |
| --- | --- | --- |
| Linux x86_64 on xjp | Docker, Podman, Apptainer | Unprivileged read-only Docker and Podman runs, read-only SIF from the same image and authorized-group resource access |
| Apple silicon with Linux arm64 VMs | Docker, Podman | Unprivileged read-only runs and wrapper workflows on both engines, including rootless Podman with user ID mapping |

All five combinations ran each manifest check in a fresh offline environment.
The generated wrapper used real host directories for synthetic inputs and
outputs. Tests covered resource failures, signal handling and recovery.
On both arm64 engines, tests replaced lock and staging directories
before and after the first handle check. They also repeated imports in
one container and exercised concurrent writers. These checks used local mounts and
changes made inside the Linux VM. The multi-user group check ran on xjp.

The standalone HTML was checked in an offline browser at desktop and phone
widths, including navigation, interactive plots and PNG export. Docker
reported about 1.22 GB on amd64 and 1.25 GB on arm64. Most of the image
space goes to the Python environment required by QCatch.

Production vendor resources, site licensing decisions, full mapper pipelines,
multi-sample memory/performance scaling and biological accuracy are outside
packaging validation. No full production database/model is downloaded.

</details>

## License and Citation

TAFFISH packaging: `Apache-2.0`.

Upstream license information: BSD-3-Clause.

### Documentation, License, And Citation

- [Upstream repository](https://github.com/COMBINE-lab/alevin-fry)
- [Alevin-fry documentation](https://alevin-fry.readthedocs.io/en/latest/)
- [Official tutorials](https://combine-lab.github.io/alevin-fry-tutorials/)
- [Release `v0.21.1`](https://github.com/COMBINE-lab/alevin-fry/releases/tag/v0.21.1)

TAFFISH packaging code and documentation use Apache-2.0. The bundled upstream
binary and notices remain BSD-3-Clause. The bundled libradicl dependency's
original BSD notice is reproduced in the accompanying
[THIRD_PARTY_LICENSES](THIRD_PARTY_LICENSES), from its fixed source commit;
this does not grant rights to vendor barcode resources.

Please cite:

> He D, Zakeri M, Sarkar H, Soneson C, Srivastava A, Patro R. Alevin-fry
> unlocks rapid, accurate and memory-frugal quantification of single-cell
> RNA-seq data. Nature Methods. 2022;19:316-322.
> doi:10.1038/s41592-022-01408-3. PMID:35277707.

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
