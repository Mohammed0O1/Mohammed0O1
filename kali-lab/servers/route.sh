#!/bin/bash
# يضيف مسار الرجوع عبر الجدار الناري (Docker لا يوجّه بين الشبكات الداخلية)
[ -n "${GW_ROUTE:-}" ] && ip route replace ${GW_ROUTE} || true
