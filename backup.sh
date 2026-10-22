#!/bin/bash
# Create a backups folder if it doesn't exist
mkdir -p ~/backups

# Create a timestamped copy of the database
DATE=$(date +"%Y-%m-%d_%H-%M-%S")
cp ~/database.db ~/backups/database_$DATE.db

echo "Backup created: database_$DATE.db"
