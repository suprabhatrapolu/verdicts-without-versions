#!/usr/bin/env bash
# Downloads the public data used in the paper into data/raw:
# AVeriTeC, LIAR and MultiFC from public copies on the Hugging Face Hub, and QuanTemp from its GitHub repository.
# ALFRED vintages are already in data/alfred, and the scripts refetch any missing file.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p data/raw/averitec data/raw/liar data/raw/multifc data/raw/quantemp
hf(){ curl -sSL -o "$1" "https://huggingface.co/datasets/$2/resolve/main/$3"; }
hf data/raw/averitec/train.parquet pminervini/averitec data/train-00000-of-00001.parquet
hf data/raw/averitec/dev.parquet   pminervini/averitec data/dev-00000-of-00001.parquet
for s in train test; do hf data/raw/liar/$s.jsonl UKPLab/liar $s.jsonl; done
for s in train dev test; do hf data/raw/multifc/$s.csv pszemraj/multi_fc $s.csv; done
tmp=$(mktemp -d)
git clone --depth 1 -q https://github.com/factiverse/QuanTemp "$tmp/QuanTemp"
cp "$tmp"/QuanTemp/data/raw_data/{train,val,test}_claims_quantemp.json data/raw/quantemp/
rm -rf "$tmp"
echo done
