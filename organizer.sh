#!/bin/bash
#
# organizer.sh
# Archives grades.csv with a timestamped filename, resets the workspace
# with a fresh empty grades.csv, and logs the operation to organizer.log.

set -euo pipefail

ARCHIVE_DIR="archive"
SOURCE_FILE="grades.csv"
LOG_FILE="organizer.log"

# 1. Check if the archive directory exists; create it if it does not.
if [ ! -d "$ARCHIVE_DIR" ]; then
    mkdir -p "$ARCHIVE_DIR"
    echo "Created archive directory: $ARCHIVE_DIR"
fi

# 2. Make sure there is a grades.csv to archive.
if [ ! -f "$SOURCE_FILE" ]; then
    echo "Error: '$SOURCE_FILE' not found in the current directory. Nothing to archive."
    exit 1
fi

# 3. Generate a timestamp string.
TIMESTAMP=$(date +"%Y%m%d-%H%M%S")

# 4. Build the new, timestamped filename. If a file with this exact
#    timestamp already exists (e.g. the script is run twice within the
#    same second), append an incrementing counter so nothing is overwritten.
BASENAME="${SOURCE_FILE%.csv}"
NEW_FILENAME="${BASENAME}_${TIMESTAMP}.csv"
COUNTER=1
while [ -e "$ARCHIVE_DIR/$NEW_FILENAME" ]; do
    NEW_FILENAME="${BASENAME}_${TIMESTAMP}-${COUNTER}.csv"
    COUNTER=$((COUNTER + 1))
done

# 5. Move the original file into the archive directory with the new name.
mv "$SOURCE_FILE" "$ARCHIVE_DIR/$NEW_FILENAME"

# 6. Reset the workspace: create a fresh, empty grades.csv.
touch "$SOURCE_FILE"

# 7. Log the archiving details (accumulates across runs).
echo "$TIMESTAMP | original: $SOURCE_FILE | archived as: $ARCHIVE_DIR/$NEW_FILENAME" >> "$LOG_FILE"

echo "Archived '$SOURCE_FILE' as '$ARCHIVE_DIR/$NEW_FILENAME'."
echo "A fresh, empty '$SOURCE_FILE' has been created."
echo "Log entry appended to '$LOG_FILE'."
