#!/usr/bin/with-contenv bashio

export MAX_HOURS=$(bashio::config 'max_hours')
export BILLING_DAY=$(bashio::config 'billing_day')
export COOKIE_STRING=$(bashio::config 'cookie_string')

python3 /app/app.py
