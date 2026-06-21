#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
import io

# Redirect stdout to a file
with open('status_result.txt', 'w', encoding='utf-8') as f:
    sys.stdout = f
    print("Testing status.py...")
    exec(open('status.py', encoding='utf-8').read())

# Reset stdout
sys.stdout = sys.__stdout__
print("Done! Check status_result.txt")