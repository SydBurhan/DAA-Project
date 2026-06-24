import hashlib
import json
import math
import time
import copy
import random
import sys
import os
import gzip 

DATA_FILE_PATH = 'Electronics_5.json.gz' 
TARGET_RECORD_COUNT = 1000000 


print(f"Environment Configured for local run.")
print(f"Target Dataset: {DATA_FILE_PATH}")
