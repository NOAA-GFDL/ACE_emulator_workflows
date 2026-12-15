#!/bin/bash -l
#PBS -A S2S-AI
#PBS -q capacity
#PBS -l select=1
#PBS -l walltime=06:00:00
#PBS -l filesystems=home:flare
#PBS -N SamudrACE_trace
#PBS -m n
#PBS -o logs/
#PBS -j oe

set -e

cd "$PBS_O_WORKDIR"
JOB_CONFIG_DIR=`pwd`
echo $JOB_CONFIG_DIR

JOB_LABEL="SamudrACE_profile-trace-SPEAR-01-intel"

# Directory where all the output is at
# Shared pretrained checkpoints (Uriel’s Flare directory)
BASE_DIR="/flare/S2S-AI/Uriel.Ramirez/ACE_TRAINING_JOBS/Output"

# Your training output directory
WORKING_DIR_BASE="/flare/S2S-AI/chrismellorex1/ACE_TRAINING_JOBS/Output"
WORKING_DIR="${WORKING_DIR_BASE}/${JOB_LABEL}"

# Configuration variables + load the environment
################################
source "../../config/platforms/aurora.sh"

# Shorter profiling dataset; leave production dates unchanged.
TRAIN_START="1851-01-06"
TRAIN_END="1870-12-31"
VALIDATION_START="1990-01-01"
VALIDATION_END="1999-12-31"


mkdir -p "${WORKING_DIR}"
cd "${WORKING_DIR}"

# Create the configuration file to work from
"$JOB_CONFIG_DIR/create_yaml_config.sh" "$BASE_DIR" "$WORKING_DIR" "$DATA_DIR" "$STATS_DIR" "$TRAIN_START" "$TRAIN_END" "$VALIDATION_START" "$VALIDATION_END" "$JOB_LABEL" "$WAND_USERNAME" "$OCN_FILE" "$ATM_FILE"
echo "Finished creating the yaml_config to ${WORKING_DIR}"

for ((i=1; i<=NEPOCHS; i++)); do
    RANDOM_PORT=$(expr 10000 + $RANDOM % 20000)

    echo "=== Starting Epoch $i on $NUM_TILES tiles ==="
    export UNITRACE_OUTPUT_DIR="${WORKING_DIR}/unitrace_trace_rank0"
    python3 -m torch.distributed.run \
            --no-python \
            --nproc_per_node=$NUM_TILES \
            --master_port=$RANDOM_PORT \
            "$JOB_CONFIG_DIR/run-profile-trace-rank.sh" \
            -m fme.coupled.train config.yaml

    if [ "${WANDB_MODE:-}" != "offline" ] && [ -d "$WANDB_DATA_DIR" ]; then
        echo "Syncing WandB logs..."
        wandb sync "$WANDB_DATA_DIR"
    else
        echo "WandB is offline; logs remain in the experiment directory."
    fi

    echo "=== Finished Epoch $i ==="
done
