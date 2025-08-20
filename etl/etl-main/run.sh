#!/bin/bash

# Check if a directory name is provided
if [ "$#" -ne 1 ]; then
  echo "Usage: $0 <directory_name>"
  exit 1
fi

DIRECTORY=$1
CURRENT_DATE=$(date "+%Y-%m-%d %H:%M:%S")
MAX_PARALLEL_JOBS=1 # Set the maximum number of parallel jobs
FAILED_JOBS_FILE=$(mktemp) # Create a temporary file to keep track of failed jobs

# Array to keep track of failed jobs
declare -a failed_jobs

# Function to run a job
run_job() {
  local file_path="$1"
  echo "Running job for file: $file_path, to date: $CURRENT_DATE"
  python run.py --to-date "$CURRENT_DATE" "$file_path"
  local status=$?
  if [ $status -ne 0 ]; then
    # If the job fails, add it to the failed_jobs array
    echo "Job $1 failed"
    echo "$file_path" >> "$FAILED_JOBS_FILE"
  fi
}

export -f run_job
export CURRENT_DATE
export FAILED_JOBS_FILE

# Find all YAML files in the specified directory and run them in parallel
# find "$DIRECTORY" -type f -name "*.yaml" | xargs -n 1 -P $MAX_PARALLEL_JOBS -I {} bash -c 'run_job "$@"' _ {}
find "$DIRECTORY" -type f -name "*.yaml" -print0 | xargs -0 -n 1 -P $MAX_PARALLEL_JOBS -I {} bash -c 'run_job "$@"' _ {}


# Check if there were any failed jobs
if [ -s "$FAILED_JOBS_FILE" ]; then
  echo "The following jobs have failed:"
  cat "$FAILED_JOBS_FILE"
  rm "$FAILED_JOBS_FILE" # Clean up the temporary file
  exit 1
else
  rm "$FAILED_JOBS_FILE" # Clean up the temporary file
fi
