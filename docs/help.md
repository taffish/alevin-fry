alevin-fry 0.21.1-r1 (with QCatch 0.2.14)
Usage: Wrapper options include --help, --version and --compile. For native help run
  taf-alevin-fry -- --help
  Prefix subcommands with alevin-fry. Spaced paths need inner quotes:
  taf-alevin-fry alevin-fry view -r "'mapped reads/map.rad'" -H
Core RNA workflow. collate writes into af-permit. Check status and discard partial output.
  taf-alevin-fry alevin-fry generate-permit-list -i af-map -d fw -o af-permit -k -t 8
  taf-alevin-fry alevin-fry collate -i af-permit -r af-map -t 8 --memory-limit 2GiB --compress
  taf-alevin-fry alevin-fry quant -i af-permit -m transcript-to-gene.tsv -o af-quant -r cr-like-em -t 8 --use-mtx
  In a macOS Podman test, collate still read correction_plan.bin just after a host rename.
  Use a fresh directory. Check names and hashes in the container before collation.
  Use quant-probe for probe sets only. --probe-mtx adds probe counts.
  --dump-molecules needs a file-level ulen and writes alevin/molecules.parquet.
  generate-permit-list --cell-bc-correction molecule-lbf needs single-sample -k, -e or -f.
  Its --cell-bc-neighborhood defaults to hamming-1. Check resolved_cell_bc_neighborhood
  in generate_permit_list.json if selecting substitution-or-shift-1 (alias edit-1).
  For quant and quant-probe, cr-like and cr-like-em with --umi-edit-dist 1 require
  a file-level ulen of at most 32 bases. Saturation can also read length from a UMI role.
  quant and quant-probe accept --umi-saturation-correction off (default), auto or on.
  Check quant.json. Gene counts alone are adjusted. Use off to match summed probe counts.
Call cells only on unfiltered counts. Skip after -k, -e, -f or -b. Run -u separately with an authorized list.
  taf-alevin-fry alevin-fry call-cells -i unfiltered-quant -o af-calls --write-filtered-mtx
  --method joint is the default. Alternatives are emptydrops and zipf-bhatt (legacy).
  emptydrops skips pruning and ignores --min-rescue-h2. Check the per-row results.
  Missing, bad or conflicting generate_permit_list.json can bypass the pre-filter check.
  Keep its matching copy with counts. Review inputs before --force and check JSON warnings.
  Check featureDump.txt sample_name and row order. Bad rows can silently pool or mix samples.
  Verify summary.n_samples_called in call_cells.json. --no-per-sample requests one pool.
  Use --use-nuclear-fraction with joint and USA input only. Exit zero and even a grouped
  nuclear_fraction_used=true can occur without applying it. Verify settings and USA totals.
  Read cell_calls.tsv, called_barcodes.txt (possibly empty), call_cells.json and any MTX.
  Prefer unadjusted counts (off). Check saturation warnings and quant.json.
  Validate dimensions, labels, coordinates, entry count and finite positive stored counts.
  Bad inputs can distort calls. Totals can skip NaN, Inf or negatives while filtered MTX
  retains them on exit zero. Check both files. In-place or linked output can erase input.
  Keep read-only backups and use new, physically separate destinations.

QCatch local QC and browser report:
  taf-alevin-fry qcatch --input sample.h5ad --output qc-results \
    --gene_id2name_file genes.tsv --chemistry 10X_3p_v3 --export_summary_table
  taf-alevin-fry qcatch-offline --input qc-results/QCatch_report.html --output qc-results/QCatch_offline.html
  Use local H5AD or complete quant files, a headerless gene ID/name TSV, matching chemistry
  or --n_partitions and a fresh output. No implicit mapping download. Avoid links or races.
  With no valid barcodes QCatch can exit zero without new QCatch_report.html, annotated
  quants.h5ad or requested filtered_quants.h5ad and summary_table.csv. All four old files
  can remain unchanged. Verify each file and check logs for Step2 warnings even with HTML.
  Flat high counts can fail QC. Supply only reviewed cell sets via --valid_cell_list.
  Native HTML uses online assets. Use a new offline copy to view locally in a browser.

Prepare authorized reusable inputs:
  Obtain local files, verified SHA256 and LICENSE. No vendor list or reference map included.
  Share only with permission. Use a private /host/resources and local input and notice.
  Export TAFFISH_CONTAINER_BACKEND=docker, podman or apptainer and use its matching line:
  export TAFFISH_DOCKER_RUN_ARGS="--user $(id -u):$(id -g) -v /host/resources:/resource-install"
  export TAFFISH_PODMAN_RUN_ARGS="--userns keep-id --user $(id -u):$(id -g) -v /host/resources:/resource-install"
  export TAFFISH_APPTAINER_RUN_ARGS="--bind /host/resources:/resource-install"
  taf-alevin-fry alevin-fry-allowlist prepare --resource-root /resource-install \
    --id technology-source-v1 --file allowlist.txt --sha256 APPROVED_DATA_SHA256 \
    --license-file LICENSE --source urn:local:SOURCE_REVISION --rights-reviewed --dry-run
  For a reusable gene map use qcatch-gene-map instead, --file genes.tsv and a reference ID.
  Omit --dry-run to install. Identical imports skip. Use a new ID for conflicts or corruption.
  Only authorized admins add --group-readable for site reuse.
Use the matching read-only bind before verifying and using shared inputs:
  export TAFFISH_DOCKER_RUN_ARGS="-v /host/resources:/resources:ro"
  export TAFFISH_PODMAN_RUN_ARGS="-v /host/resources:/resources:ro"
  export TAFFISH_APPTAINER_RUN_ARGS="--bind /host/resources:/resources:ro"
  taf-alevin-fry alevin-fry-allowlist verify --resource-root /resources --id technology-source-v1
  Replace -k with -u /resources/technology-source-v1/allowlist.txt [-m MIN_READS].
  Verify maps with qcatch-gene-map, then pass --gene_id2name_file /resources/reference-id/gene-map.tsv
  to qcatch. Paths are explicit. Unset run arguments to disable sharing.
CPU only. Use native arm64 on Arm. amd64 requires x86-64-v3/AVX2.
  convert deletes its target before reading grouped SAM/BAM. Keep originals read-only.
  Reusing the input path can erase it even on failure. Missing CR/UR tags or a directory
  target can cause abnormal exit. Use a new file. convert --filter_best needs integer AS on
  every eligible alignment, including secondary hits. Omit the flag only to keep all eligible hits.
  Missing or non-integer AS can cause failure and replace an old target with a nonempty header.
  view -H can exit zero with no records. Check convert status, discard failures and verify hits and counts.
  Three-column USA maps rule out trivial, bootstraps and cr-like(-em) one-edit in quant.
  Choose -k, -e N, -f N, -b FILE or -u FILE. Only -u uses -m (positive integer, default 10).
  Zero can exit 1 silently. collate can apply a 256 MiB minimum without warning.
  Regenerate pre-0.21 permits or incomplete sample directories. Keep sample_info.json.
  Use atac generate-permit-list then atac sort. Avoid old ATAC .rad.sz. RAD v1/v2 supported.
  --multi-sample-output is ignored. Samples stay combined. --compress uses chunk LZ4. No zstd.
  quant and quant-probe can use one reader for a missing, truncated or detectably mismatched
  .chunkidx. Other damage can abort the run and leave partial files. With verified RAD, insert
  env AF_RAD_READERS=1 after taf-alevin-fry. Check status, labels and counts in fresh output.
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
  https://github.com/taffish/alevin-fry#data-and-databases
