#!/bin/bash
set -euo pipefail

PROFILE_DIR="${UNITRACE_OUTPUT_DIR:-${PWD}/unitrace_trace_rank0}"

if [[ "${LOCAL_RANK:-}" == "0" ]]; then
    mkdir -p "${PROFILE_DIR}"
    echo "Level Zero and SYCL tracing on rank 0 with Unitrace"

    exec unitrace \
        --host-timing \
        --chrome-call-logging \
        --chrome-sycl-logging \
        --output-dir-path "${PROFILE_DIR}" \
        --output "${PROFILE_DIR}/unitrace_trace_rank0.txt" \
        python3 "$@"
else
    exec python3 "$@"
fi
