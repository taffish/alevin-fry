alevin-fry 0.20.0-r1 (with QCatch 0.2.14)

Usage:
  Wrapper options include --help (this text), --version and --compile (generated shell).
  taf-alevin-fry -- --help
  taf-alevin-fry alevin-fry --version
  Include "alevin-fry" before its subcommand. Spaced paths need literal inner quotes:
  taf-alevin-fry alevin-fry view -r "'mapped reads/map.rad'" -H

Core RNA workflow:
  taf-alevin-fry alevin-fry generate-permit-list -i af-map -d fw -o af-permit -k -t 8
  taf-alevin-fry alevin-fry collate -i af-permit -r af-map -t 8 --memory-limit 2GiB --compress
  taf-alevin-fry alevin-fry quant -i af-permit -m transcript-to-gene.tsv \
    -o af-quant -r cr-like-em -t 8 --use-mtx
  Use quant-probe for probe sets only. --probe-mtx adds probe counts.
  --dump-molecules writes alevin/molecules.parquet and requires a file-level ulen.
  generate-permit-list --cell-bc-correction molecule-lbf needs single-sample -k, -e or -f.
  Its --cell-bc-neighborhood defaults to hamming-1. Check resolved_cell_bc_neighborhood
  in generate_permit_list.json if selecting substitution-or-shift-1 (alias edit-1).
  For quant and quant-probe, cr-like and cr-like-em with --umi-edit-dist 1 require
  a file-level ulen of at most 32 bases. Saturation can also read length from a UMI role.
  quant and quant-probe accept --umi-saturation-correction off (default), auto or on.
  Check quant.json. Gene counts alone are adjusted. Use off to match summed probe counts.
  Keep quant.json, featureDump.txt, matrix/labels and metadata together.
  taf-alevin-fry alevin-fry call-cells -i af-quant -o af-calls --write-filtered-mtx
  Read cell_calls.tsv, called_barcodes.txt (may be empty), call_cells.json and optional MTX.
  In-place or linked call-cells filtering can erase input even on exit zero.
  Keep inputs read-only. Use fresh, separate physical output directories.
  Verify MTX dimensions, labels, entry count, coordinates and USA metadata before calling.
  Truncation, missing labels, bad coordinates or USA metadata can silently distort calls.
  collate writes into af-permit. Failures can leave partial output. Check exit status.

QCatch local QC and browser report:
  taf-alevin-fry qcatch --input sample.h5ad --output qc-results \
    --gene_id2name_file genes.tsv --chemistry 10X_3p_v3 --export_summary_table
  taf-alevin-fry qcatch-offline --input qc-results/QCatch_report.html \
    --output qc-results/QCatch_offline.html
  Use the real chemistry or --n_partitions. Flat high counts can fail automatic QC.
  Use an H5AD or complete quant directory, a local headerless gene-ID/name TSV and
  fresh separate output. No auto-download. Avoid linked files and concurrent writers.
  --valid_cell_list supplies your own cell set. --skip_umap_tsne omits embeddings.
  Native HTML uses online assets. Offline packing needs a new file. Open it in a browser.
  Check logs too. A Step2 warning can accompany an HTML report and exit zero.
  No cells can mean exit zero without HTML. Check files. Supply only a reviewed cell set.

Prepare authorized reusable inputs:
  No vendor allowlist or reference map is bundled. Obtain an authorized local copy,
  approved SHA256 and applicable LICENSE. Share only with permission.
  Create a private host parent /host/resources; keep the source file and notice in CWD.
  Choose TAFFISH_CONTAINER_BACKEND=docker, podman or apptainer, then its setup arguments:
  export TAFFISH_DOCKER_RUN_ARGS="--user $(id -u):$(id -g) -v /host/resources:/resource-install"
  export TAFFISH_PODMAN_RUN_ARGS="--userns keep-id --user $(id -u):$(id -g) -v /host/resources:/resource-install"
  export TAFFISH_APPTAINER_RUN_ARGS="--bind /host/resources:/resource-install"
  taf-alevin-fry alevin-fry-allowlist prepare --resource-root /resource-install \
    --id technology-source-v1 --file allowlist.txt --sha256 APPROVED_DATA_SHA256 \
    --license-file LICENSE --source urn:local:SOURCE_REVISION --rights-reviewed --dry-run
  For a reusable gene map use qcatch-gene-map instead, --file genes.tsv and a reference ID.
  Remove --dry-run to import. Only authorized admins add --group-readable for site reuse.
  Identical imports skip; incomplete/corrupt/conflicting IDs fail. Use a new ID, not overwrite.

Use shared inputs read-only:
  TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS="-v /host/resources:/resources:ro" \
    taf-alevin-fry alevin-fry-allowlist verify --resource-root /resources --id technology-source-v1
  TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS="-v /host/resources:/resources:ro" \
    taf-alevin-fry alevin-fry-allowlist verify --resource-root /resources --id technology-source-v1
  TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_APPTAINER_RUN_ARGS="--bind /host/resources:/resources:ro" \
    taf-alevin-fry alevin-fry-allowlist verify --resource-root /resources --id technology-source-v1
  For generate-permit-list, keep that bind and replace -k with
    -u /resources/technology-source-v1/allowlist.txt -m MIN_READS
  For a prepared gene map, verify with qcatch-gene-map and its reference ID, then use:
    qcatch --gene_id2name_file /resources/reference-id/gene-map.tsv ...
  Use explicit physical paths. No automatic discovery. Remove the bind to disable it.

Immediate notes:
  amd64 requires x86-64-v3/AVX2; Arm hosts should use native arm64. CPU-only; no model.
  Back up read-only originals. convert deletes its target before reading grouped SAM/BAM.
  Reusing the input path can erase it even on failure. Missing CR/UR tags or a directory
  target can cause abnormal exit. Use a new file, check RAD with view and discard failures.
  Use two columns for ordinary counts. Three-column USA maps in quant rule out trivial,
  bootstraps and cr-like or cr-like-em one-edit correction.
  Choose -k, -e N, -f N, -b FILE or -u FILE. Only -u uses -m (positive integer, default 10).
  Zero can exit 1 silently. collate can apply a 256 MiB minimum without warning.
  Regenerate pre-0.20 permit lists. Use fresh permit and quant directories.
  Use atac generate-permit-list then atac sort. Avoid legacy ATAC .rad.sz files.
  Multi-sample output stays combined. --multi-sample-output is ignored.
  RAD v1/v2 supported. --compress uses per-chunk LZ4. zstd is unavailable.
  In quant and quant-probe, the fast path (default below 100 records) can omit rows
  from --dump-eqclasses. quant then infer may exit zero with some or all rows zero.
  Export with --small-thresh 0. Check every row. Use complete gene classes with labels
  for infer. Avoid probe classes. Inference omits saturation adjustments.
  Avoid --quant-subset on multi-sample quant or quant-probe. Even full names can
  select the wrong sample on exit zero or cause failure with partial files. Use unique
  bare barcodes in one sample only. Each must match one row or dimensions may be wrong
  on exit zero. Preserve full results. Check all labels, samples, row order and dimensions.
  infer --quant-subset matches <sample>_<barcode> exactly and bare barcodes across samples.
  With positive --num-bootstraps, quant can truncate and delete alevin/bootstraps_mean.mtx
  and alevin/bootstraps_var.mtx on exit zero if the mean has no nonzero entries.
  Protect old files. Use a new directory and --small-thresh 0 to avoid skipped cells.
  Still check both files, dimensions, nonzero means and each row. Zero variance is valid.
  https://github.com/taffish/alevin-fry#resources-databases-and-platform
