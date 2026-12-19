#!/bin/bash
/route.sh
exec smbd -F --no-process-group
