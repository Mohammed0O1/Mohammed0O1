#!/bin/bash
/route.sh
exec apache2ctl -D FOREGROUND
