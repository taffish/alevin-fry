#!/opt/qcatch/bin/python3
"""Run unmodified QCatch with explicit local inputs and private writable caches."""
import argparse
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import tempfile
import time


def options(argv):
    # Match QCatch 0.2.14 main.py, including ambiguous long prefixes and -vd.
    # Keep argv intact for the native parser. Its get_input reads every -i.
    probe = argparse.ArgumentParser(add_help=False)
    probe.add_argument('--input', '-i', action='append')
    probe.add_argument('--output', '-o')
    probe.add_argument('--chemistry', '-c')
    probe.add_argument('--gene_id2name_file', '-g', action='append')
    probe.add_argument('--valid_cell_list', '-l', action='append')
    probe.add_argument('--n_partitions', '-n')
    for name, short in (('save_filtered_h5ad', 's'), ('remove_doublets', 'd'),
                        ('skip_umap_tsne', 'u'), ('visualize_doublets', 'vd'),
                        ('export_summary_table', 'e'), ('verbose', 'b'),
                        ('version', 'v'), ('help', 'h')):
        probe.add_argument('--' + name, '-' + short, action='store_true')
    args, _ = probe.parse_known_args(argv)
    return args


def check_mapping(name):
    if not name:
        raise ValueError('TAFFISH requires --gene_id2name_file with a local authorized TSV; implicit registry downloads are disabled.')
    mapping = Path(name)
    if not mapping.is_file() or not mapping.stat().st_size:
        raise ValueError('local gene ID/name mapping is missing or empty')
    seen = set()
    with mapping.open(encoding='utf-8', newline='') as source:
        for row in source:
            fields = row.rstrip('\n').split('\t')
            if (len(fields) != 2 or not all(fields) or '\r' in row or '\x00' in row
                    or fields[0] in seen):
                raise ValueError('mapping must have unique gene IDs and two nonempty TSV columns, without header or CRLF')
            seen.add(fields[0])


def check_output(args):
    if not args.input or not args.input[-1] or not args.output:
        raise ValueError('TAFFISH requires explicit --input and --output; use a separate output directory to preserve input')
    output = Path(args.output)
    readers = [Path(f) for f in args.gene_id2name_file + (args.valid_cell_list or [])]
    directories = set()
    for name in args.input:
        source = Path(name)
        if source.is_file():
            # The upstream in-place branch compares the *supplied* parent,
            # even when the file itself is a symlink into another directory.
            directories.update((source.parent, source.resolve().parent))
            readers.append(source)
        else:
            root = source
            if (source / 'af_quant').exists() or (source / 'simpleaf_quant_log.json').exists():
                root = source / 'af_quant'
            matrix = root / 'alevin'
            directories.update((source, root, matrix))
            readers.extend(root / f for f in ('quant.json', 'meta_info.json',
                                               'generate_permit_list.json', 'featureDump.txt'))
            readers.extend(matrix / f for f in ('quants.h5ad', 'quants_mat.mtx',
                                                 'quants_mat_rows.txt', 'quants_mat_cols.txt'))

    # Check both paths and file identity (including aliases across bind mounts).
    conflict = 'output must differ from the input directory; in-place input modification is disabled'
    destination = output.resolve()
    if output.exists() and any(reader.exists() and output.samefile(reader) for reader in readers):
        raise ValueError(conflict)
    for folder in directories:
        if (destination == folder.resolve()
                or (output.exists() and folder.exists() and output.samefile(folder))):
            raise ValueError(conflict)
    members = ['quants.h5ad', 'QCatch_report.html']
    if args.save_filtered_h5ad:
        members.append('filtered_quants.h5ad')
    if args.export_summary_table:
        members.append('summary_table.csv')
    for name in members:
        target = destination / name
        try:
            info = target.lstat()
        except FileNotFoundError:
            continue
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError(f'{conflict}: unsafe output member {target}')
        if any(reader.exists() and target.samefile(reader) for reader in readers):
            raise ValueError(f'{conflict}: {target}')


def main():
    argv = sys.argv[1:]
    args = options(argv)
    if args.help:
        print('TAFFISH packaging: explicit local --gene_id2name_file and separate --output are required.\n'
              'No implicit downloads. qcatch-offline creates a separate standalone copy of the native report.', flush=True)
    elif not args.version:
        check_mapping(args.gene_id2name_file[-1] if args.gene_id2name_file else None)
        check_output(args)
    # A private per-invocation cache supports arbitrary UID and read-only SIF/OCI.
    child = None
    caught = 0
    stop_at = None
    previous = {}

    def forward(signum, _frame):
        nonlocal caught, stop_at
        caught = signum
        if stop_at is None:
            stop_at = time.monotonic() + 5
        if child is not None and child.poll() is None:
            try:
                os.killpg(child.pid, signum)
            except ProcessLookupError:
                pass

    # Defer signals even across creation/assignment of the private cache owner.
    # No untracked directory is left if termination arrives immediately after mkdir.
    for sig in (signal.SIGINT, signal.SIGTERM):
        previous[sig] = signal.signal(sig, forward)
    try:
        with tempfile.TemporaryDirectory(prefix='taffish-qcatch-') as cache:
            env = dict(os.environ, MPLCONFIGDIR=cache + '/mpl', NUMBA_CACHE_DIR=cache + '/numba',
                       XDG_CACHE_HOME=cache, PYTHONDONTWRITEBYTECODE='1')
            try:
                if caught:
                    return 128 + caught
                child = subprocess.Popen(['/opt/qcatch/bin/qcatch'] + argv, env=env, start_new_session=True)
                if caught:
                    forward(caught, None)
                while True:
                    try:
                        code = child.wait(timeout=0.2)
                        break
                    except subprocess.TimeoutExpired:
                        if stop_at is not None and time.monotonic() >= stop_at:
                            try:
                                os.killpg(child.pid, signal.SIGKILL)
                            except ProcessLookupError:
                                pass
                return 128 + caught if caught else (128 - code if code < 0 else code)
            finally:
                # Stop the owned process group before the cache context is removed.
                if child is not None:
                    try:
                        os.killpg(child.pid, signal.SIGTERM)
                        if child.poll() is None:
                            child.wait(timeout=5)
                    except (ProcessLookupError, subprocess.TimeoutExpired):
                        if child.poll() is None:
                            os.killpg(child.pid, signal.SIGKILL)
                            child.wait()
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, OSError) as error:
        print('qcatch: ' + str(error), file=sys.stderr)
        sys.exit(2)
