#!/bin/bash

ENV=$1
HDFS_PATH="hdfs://hdfs-namenode:9000"
PDF_LOCATION="/opt/github/process-pdf-bills/statements"

if [[ "$ENV" == "PROD" ]]; then
    HDFS_PDF_LOCATION="/prod/pdfs/"
else
    HDFS_PDF_LOCATION="/dev/pdfs/"
fi