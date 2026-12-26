#!/bin/sh
py main.py --help
py main.py -i data/input.json
py main.py -i data/input.json -m process --percent 10 --category одежда --rate 0.2 -v
py main.py -i data/input.json -m analyze --category одежда
