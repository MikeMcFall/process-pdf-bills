#!/bin/bash

# Validate Input
if [ -z "$1" ]; then
  echo "Usage: ./load_pdf_to_dhfs <Year ####> <Month ##> <which bill> <environment"
  exit 1
fi

YEAR=$1
MONTH=$2
TYPE=$3
ENV=$4

export PATH=$PATH:/opt/hadoop/bin
source /opt/github/process-pdf-bills/scripts/shell/env.sh $ENV

if [ $TYPE == "boa_unlimited" ]; then
    PDF_FILE="$PDF_LOCATION/$TYPE/eStmt_$YEAR-$MONTH-10.pdf"
elif [ $TYPE == "boa_customized" ]; then
    PDF_FILE="$PDF_LOCATION/$TYPE/eStmt_$YEAR-$MONTH-17.pdf"
else
    echo "$TYPE is not a recognized bill type"
    exit 99
fi
    
if [ -f $PDF_FILE ]; then
    hdfs dfs -put -f $PDF_FILE $HDFS_PDF_LOCATION
else
    echo "$PDF_FILE not avaialable yet"
    exit 99
fi

